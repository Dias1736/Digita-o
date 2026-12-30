# -*- coding: utf-8 -*-
"""Persistência segura do progresso e histórico de resultados."""
import datetime
import json
import os
import tempfile

# Mantém compatibilidade com o arquivo usado pela versão original.
ARQUIVO_PROGRESSO = os.path.join(os.path.expanduser("~"), ".digitando_progresso.json")

def agora():
    return datetime.datetime.now().strftime("%d/%m/%Y %H:%M")

def extra_padrao():
    return {"sessoes": 0, "melhor_precisao": 0.0, "melhor_wpm": 0.0, "ultimo": None}

def aula_padrao():
    return {"iniciada": False, "concluida": False, "tentativas": 0,
            "melhor_precisao": 0.0, "melhor_wpm": 0.0, "menos_erros": None, "ultimo": None}

class Progresso:
    """Lê e grava o progresso sem sobrescrever o arquivo parcialmente."""
    def __init__(self):
        self.dados = self._carregar()

    @staticmethod
    def _padrao():
        return {"aulas": {}, "ultima_aula": None, "treino_livre": extra_padrao(),
                "teste_velocidade": extra_padrao(), "historico": [], "configuracoes": {"fonte": 12, "tema": "claro"}}

    def _carregar(self):
        dados = self._padrao()
        try:
            with open(ARQUIVO_PROGRESSO, "r", encoding="utf-8") as arquivo:
                lido = json.load(arquivo)
            if isinstance(lido, dict):
                for chave, valor in lido.items():
                    if chave in dados:
                        dados[chave] = valor
        except (OSError, ValueError, TypeError):
            pass
        # Migração suave de versões antigas sem histórico/configurações.
        dados.setdefault("historico", [])
        dados.setdefault("configuracoes", {"fonte": 12, "tema": "claro"})
        return dados

    def salvar(self):
        pasta = os.path.dirname(ARQUIVO_PROGRESSO) or "."
        temporario = None
        try:
            os.makedirs(pasta, exist_ok=True)
            fd, temporario = tempfile.mkstemp(prefix="digitando_", suffix=".tmp", dir=pasta)
            with os.fdopen(fd, "w", encoding="utf-8") as arquivo:
                json.dump(self.dados, arquivo, ensure_ascii=False, indent=2)
                arquivo.flush()
                os.fsync(arquivo.fileno())
            os.replace(temporario, ARQUIVO_PROGRESSO)
        except (OSError, TypeError) as erro:
            # Não encerra o programa por uma falha de gravação; informa no console.
            print(f"Aviso: não foi possível salvar o progresso: {erro}")
            if temporario and os.path.exists(temporario):
                try: os.remove(temporario)
                except OSError: pass

    def aula(self, n):
        chave = str(n)
        if chave not in self.dados["aulas"]:
            self.dados["aulas"][chave] = aula_padrao()
        return self.dados["aulas"][chave]

    def aula_existente(self, n):
        return self.dados["aulas"].get(str(n))

    def marcar_iniciada(self, n):
        self.aula(n)["iniciada"] = True
        self.dados["ultima_aula"] = n
        self.salvar()

    @staticmethod
    def _arredondar(res):
        return {"precisao": round(res["precisao"], 1), "wpm": round(res["wpm"], 1),
                "erros": int(res["erros"]), "teclas": int(res["teclas"]),
                "tempo": round(res["tempo"], 1), "data": agora()}

    def _guardar_historico(self, tipo, nome, r, aprovado=None):
        item = {"tipo": tipo, "nome": nome, **r}
        if aprovado is not None: item["aprovado"] = bool(aprovado)
        self.dados.setdefault("historico", []).append(item)
        # Limita o arquivo a 500 registros recentes para não crescer indefinidamente.
        self.dados["historico"] = self.dados["historico"][-500:]

    def registrar_aula(self, n, res, aprovado):
        a = self.aula(n); r = self._arredondar(res); recordes = []
        primeira = a["tentativas"] == 0
        a["tentativas"] += 1; a["iniciada"] = True
        if not primeira:
            if r["precisao"] > a["melhor_precisao"]: recordes.append("Nova melhor precisão!")
            if r["wpm"] > a["melhor_wpm"]: recordes.append("Nova melhor velocidade!")
        a["melhor_precisao"] = max(a["melhor_precisao"], r["precisao"])
        a["melhor_wpm"] = max(a["melhor_wpm"], r["wpm"])
        if a["menos_erros"] is None or r["erros"] < a["menos_erros"]: a["menos_erros"] = r["erros"]
        a["ultimo"] = r
        if aprovado: a["concluida"] = True
        self.dados["ultima_aula"] = n
        self._guardar_historico("Aula", f"Aula {n}", r, aprovado)
        self.salvar(); return recordes

    def registrar_extra(self, chave, res):
        d = self.dados[chave]; r = self._arredondar(res); recordes = []
        if d["sessoes"] > 0:
            if r["precisao"] > d["melhor_precisao"]: recordes.append("Nova melhor precisão!")
            if r["wpm"] > d["melhor_wpm"]: recordes.append("Nova melhor velocidade!")
        d["sessoes"] += 1
        d["melhor_precisao"] = max(d["melhor_precisao"], r["precisao"])
        d["melhor_wpm"] = max(d["melhor_wpm"], r["wpm"])
        d["ultimo"] = r
        nome = "Treino livre" if chave == "treino_livre" else "Teste de velocidade"
        self._guardar_historico(nome, nome, r)
        self.salvar(); return recordes

    def zerar(self):
        self.dados = self._padrao(); self.salvar()
