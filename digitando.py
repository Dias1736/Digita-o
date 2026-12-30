import json
import time
from pathlib import Path
import tkinter as tk
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

PASTA = Path(__file__).resolve().parent
ARQUIVO_PROGRESO = PASTA / "progresso.json"

TEXTO = "asdfg hjklç asdfg hjklç"

CORES = {
    "mindinho_esq": "#8B5CF6",
    "anelar_esq": "#3B82F6",
    "medio_esq": "#06B6D4",
    "indicador_esq": "#10B981",
    "indicador_dir": "#F59E0B",
    "medio_dir": "#EF4444",
    "anelar_dir": "#EC4899",
    "mindinho_dir": "#A855F7",
    "polegar": "#64748B",
}

DEDOS = {
    "a": "mindinho_esq", "s": "anelar_esq", "d": "medio_esq",
    "f": "indicador_esq", "g": "indicador_esq",
    "h": "indicador_dir", "j": "indicador_dir",
    "k": "medio_dir", "l": "anelar_dir", "ç": "mindinho_dir",
    " ": "polegar",
}


def carregar_progresso():
    if ARQUIVO_PROGRESO.exists():
        try:
            return json.loads(ARQUIVO_PROGRESO.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass
    return {"licoes_concluidas": 0, "melhor_ppm": 0}


def salvar_progresso(dados):
    ARQUIVO_PROGRESO.write_text(
        json.dumps(dados, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )


class DigitandoApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Digitando | Curso de Digitação")
        self.geometry("1050x720")
        self.minsize(850, 620)
        self.configure(fg_color="#17191F")

        self.progresso = carregar_progresso()
        self.reiniciar_estado()
        self.criar_interface()
        self.atualizar_tela()

        self.bind("<KeyPress>", self.tecla_pressionada)
        self.bind("<Escape>", lambda event: self.reiniciar_licao())
        self.after(200, self.focus_force)

    def reiniciar_estado(self):
        self.posicao = 0
        self.acertos = 0
        self.erros = 0
        self.inicio = None
        self.finalizado = False

    def criar_interface(self):
        cabecalho = ctk.CTkFrame(self, fg_color="transparent")
        cabecalho.pack(fill="x", padx=32, pady=(22, 10))
        ctk.CTkLabel(
            cabecalho, text="Digitando",
            font=ctk.CTkFont(size=30, weight="bold"),
            text_color="#F3F4F6"
        ).pack(side="left")
        ctk.CTkLabel(
            cabecalho, text="Aprenda a digitar do jeito certo",
            font=ctk.CTkFont(size=14), text_color="#9CA3AF"
        ).pack(side="left", padx=16, pady=(10, 0))

        painel = ctk.CTkFrame(self, fg_color="#20232B", corner_radius=18)
        painel.pack(fill="both", expand=True, padx=32, pady=10)

        ctk.CTkLabel(
            painel, text="NÍVEL 1  •  TECLAS CENTRAIS",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#60A5FA"
        ).pack(anchor="w", padx=26, pady=(22, 4))
        ctk.CTkLabel(
            painel, text="Posicione os dedos na fileira central",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#F9FAFB"
        ).pack(anchor="w", padx=26)

        indicadores = ctk.CTkFrame(painel, fg_color="transparent")
        indicadores.pack(fill="x", padx=22, pady=16)
        self.label_ppm = self.indicador(indicadores, "VELOCIDADE", "0 PPM")
        self.label_precisao = self.indicador(indicadores, "PRECISÃO", "100%")
        self.label_erros = self.indicador(indicadores, "ERROS", "0")

        caixa = ctk.CTkFrame(painel, fg_color="#171A21", corner_radius=14)
        caixa.pack(fill="x", padx=26, pady=8)
        ctk.CTkLabel(
            caixa, text="DIGITE O TEXTO ABAIXO",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#8B93A3"
        ).pack(anchor="w", padx=18, pady=(13, 4))

        self.area_texto = tk.Text(
            caixa, height=3, wrap="word",
            font=("Consolas", 27, "bold"),
            bg="#171A21", fg="#AAB1BD",
            relief="flat", borderwidth=0,
            padx=16, pady=10, cursor="arrow",
            state="disabled"
        )
        self.area_texto.pack(fill="x", padx=8, pady=(0, 10))
        self.area_texto.tag_configure("correto", foreground="#34D399")
        self.area_texto.tag_configure("erro", foreground="#F87171")
        self.area_texto.tag_configure(
            "proxima", foreground="#17191F",
            background="#FBBF24", underline=True
        )
        self.area_texto.tag_configure("normal", foreground="#AAB1BD")

        teclado_box = ctk.CTkFrame(painel, fg_color="#171A21", corner_radius=14)
        teclado_box.pack(fill="x", padx=26, pady=10)
        ctk.CTkLabel(
            teclado_box, text="TECLADO VIRTUAL • FILEIRA CENTRAL ABNT2",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#8B93A3"
        ).pack(anchor="w", padx=16, pady=(12, 8))

        teclado = ctk.CTkFrame(teclado_box, fg_color="transparent")
        teclado.pack(pady=(0, 8))
        self.botoes = {}
        for coluna, tecla in enumerate(DEDOS):
            cor = CORES[DEDOS[tecla]]
            botao = ctk.CTkButton(
                teclado, text="ESPAÇO" if tecla == " " else tecla.upper(),
                width=150 if tecla == " " else 65, height=52,
                corner_radius=9, fg_color=cor, hover_color=cor,
                font=ctk.CTkFont(size=19, weight="bold"),
                state="disabled"
            )
            botao.grid(row=0, column=coluna, padx=4, pady=4)
            self.botoes[tecla] = botao

        legenda = ctk.CTkFrame(teclado_box, fg_color="transparent")
        legenda.pack(pady=(0, 12))
        nomes = [
            ("Mindinho E", "mindinho_esq"), ("Anelar E", "anelar_esq"),
            ("Médio E", "medio_esq"), ("Indicador E", "indicador_esq"),
            ("Indicador D", "indicador_dir"), ("Médio D", "medio_dir"),
            ("Anelar D", "anelar_dir"), ("Mindinho D", "mindinho_dir")
        ]
        for nome, dedo in nomes:
            ctk.CTkLabel(
                legenda, text="●", text_color=CORES[dedo],
                font=ctk.CTkFont(size=14)
            ).pack(side="left", padx=(5, 1))
            ctk.CTkLabel(
                legenda, text=nome, text_color="#AAB1BD",
                font=ctk.CTkFont(size=10)
            ).pack(side="left", padx=(0, 5))

        rodape = ctk.CTkFrame(painel, fg_color="transparent")
        rodape.pack(fill="x", padx=26, pady=(12, 5))
        self.label_progresso = ctk.CTkLabel(
            rodape, text="Progresso: 0%",
            text_color="#AAB1BD", font=ctk.CTkFont(size=12)
        )
        self.label_progresso.pack(anchor="w", pady=(0, 6))
        self.barra = ctk.CTkProgressBar(
            rodape, height=10, progress_color="#3B82F6",
            fg_color="#343945"
        )
        self.barra.pack(fill="x")
        self.barra.set(0)

        inferior = ctk.CTkFrame(painel, fg_color="transparent")
        inferior.pack(fill="x", padx=26, pady=16)
        self.mensagem = ctk.CTkLabel(
            inferior,
            text="Use os dedos corretos e tente não olhar para o teclado.",
            font=ctk.CTkFont(size=13), text_color="#9CA3AF"
        )
        self.mensagem.pack(side="left")
        ctk.CTkButton(
            inferior, text="Reiniciar lição", width=145,
            command=self.reiniciar_licao, fg_color="#374151",
            hover_color="#4B5563"
        ).pack(side="right")

        ctk.CTkLabel(
            self,
            text="Dica: mantenha os dedos sobre A S D F e J K L Ç. Pressione ESC para reiniciar.",
            text_color="#737B89", font=ctk.CTkFont(size=11)
        ).pack(pady=(0, 10))

    def indicador(self, pai, titulo, valor):
        quadro = ctk.CTkFrame(pai, fg_color="#292D38", corner_radius=10)
        quadro.pack(side="left", fill="x", expand=True, padx=5)
        ctk.CTkLabel(
            quadro, text=titulo, text_color="#8B93A3",
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(anchor="w", padx=12, pady=(9, 1))
        label = ctk.CTkLabel(
            quadro, text=valor, text_color="#F9FAFB",
            font=ctk.CTkFont(size=21, weight="bold")
        )
        label.pack(anchor="w", padx=12, pady=(0, 9))
        return label

    def tecla_pressionada(self, evento):
        if self.finalizado:
            return "break"
        tecla = evento.char.lower()
        if tecla not in DEDOS:
            return "break"
        if self.inicio is None:
            self.inicio = time.time()

        esperada = TEXTO[self.posicao]
        if tecla != esperada:
            self.erros += 1
            self.mensagem.configure(
                text=f"Ops! A próxima tecla é {esperada.upper()}. Tente novamente.",
                text_color="#F87171"
            )
            self.atualizar_indicadores()
            return "break"

        self.acertos += 1
        self.posicao += 1
        if self.posicao == len(TEXTO):
            self.concluir_licao()
        else:
            self.mensagem.configure(
                text="Muito bem! Continue mantendo os dedos na posição.",
                text_color="#34D399"
            )
            self.atualizar_tela()
        return "break"

    def atualizar_tela(self):
        self.area_texto.configure(state="normal")
        self.area_texto.delete("1.0", "end")
        for indice, caractere in enumerate(TEXTO):
            if indice < self.posicao:
                tag = "correto"
            elif indice == self.posicao:
                tag = "proxima"
            else:
                tag = "normal"
            self.area_texto.insert("end", caractere, tag)
        self.area_texto.configure(state="disabled")

        proxima = TEXTO[self.posicao] if self.posicao < len(TEXTO) else None
        for tecla, botao in self.botoes.items():
            cor = CORES[DEDOS[tecla]]
            if tecla == proxima:
                botao.configure(
                    fg_color="#FBBF24", text_color="#17191F",
                    border_width=3, border_color="#FFFFFF"
                )
            else:
                botao.configure(
                    fg_color=cor, text_color="#FFFFFF", border_width=0
                )
        self.atualizar_indicadores()

    def atualizar_indicadores(self):
        total = self.acertos + self.erros
        precisao = self.acertos / total * 100 if total else 100
        ppm = 0
        if self.inicio is not None:
            minutos = max((time.time() - self.inicio) / 60, 0.001)
            ppm = int((self.acertos / 5) / minutos)
        self.label_ppm.configure(text=f"{ppm} PPM")
        self.label_precisao.configure(text=f"{precisao:.0f}%")
        self.label_erros.configure(text=str(self.erros))
        percentual = self.posicao / len(TEXTO)
        self.barra.set(percentual)
        self.label_progresso.configure(
            text=f"Progresso: {int(percentual * 100)}%"
        )

    def concluir_licao(self):
        self.finalizado = True
        self.atualizar_tela()
        minutos = max((time.time() - self.inicio) / 60, 0.001)
        ppm = int((self.acertos / 5) / minutos)
        self.progresso["licoes_concluidas"] = (
            self.progresso.get("licoes_concluidas", 0) + 1
        )
        self.progresso["melhor_ppm"] = max(
            self.progresso.get("melhor_ppm", 0), ppm
        )
        try:
            salvar_progresso(self.progresso)
            mensagem = "Parabéns! Você concluiu a lição. Continue praticando!"
        except OSError:
            mensagem = "Lição concluída! Não foi possível salvar o progresso."
        self.mensagem.configure(text=mensagem, text_color="#34D399")

    def reiniciar_licao(self):
        self.reiniciar_estado()
        self.mensagem.configure(
            text="Lição reiniciada. Vá com calma e use os dedos corretos.",
            text_color="#9CA3AF"
        )
        self.atualizar_tela()
        self.focus_force()


if __name__ == "__main__":
    app = DigitandoApp()
    app.mainloop()
