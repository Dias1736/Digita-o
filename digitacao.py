# -*- coding: utf-8 -*-
"""Tela de digitação, métricas e teclado virtual ABNT2."""
import time
import tkinter as tk
import tkinter.font as tkfont
from tkinter import messagebox, ttk

COR_OK = "#07856F"
COR_ERRO_FUNDO = "#DC3545"
COR_ATUAL = "#DBEAFE"
COR_PEND = "#8290A5"


class TelaDigitacao(ttk.Frame):
    """Exibe uma sequência de exercícios e mede precisão, erros e velocidade."""

    def __init__(self, app, titulo, exercicios, ao_terminar, ao_sair):
        super().__init__(app.container, padding=16)
        self.app = app
        self.exs = [e for _, e in exercicios]
        self.niveis = [n for n, _ in exercicios]
        self.i = 0
        self.total_teclas = 0
        self.acertos = 0
        self.erros = 0
        self.tempo = 0.0
        self.inicio = None
        self.ao_terminar = ao_terminar
        self.ao_sair = ao_sair
        self._antigo = ""
        self._ignorar = False
        self._job = None
        self._finalizado = False

        ttk.Label(self, text=titulo, style="Titulo2.TLabel").pack(anchor="w")
        self.lbl_nivel = ttk.Label(self, text="", style="Nivel.TLabel")
        self.lbl_nivel.pack(anchor="w", pady=(2, 0))
        self.lbl_dica = ttk.Label(self, text="", style="Dica.TLabel", wraplength=900, justify="left")
        self.lbl_dica.pack(anchor="w", pady=(2, 10))

        self.barra = ttk.Progressbar(self, maximum=len(self.exs))
        self.barra.pack(fill="x", pady=(0, 10))

        fonte = tkfont.Font(font="TkFixedFont")
        fonte.configure(size=22)
        self.texto = tk.Text(self, height=7, wrap="word", font=fonte, padx=18, pady=14,
                             relief="flat", borderwidth=0, cursor="arrow", takefocus=0,
                             background="#FFFFFF", foreground="#172033",
                             spacing1=4, spacing3=4)
        self.texto.pack(fill="both", expand=True)
        self.texto.tag_configure("pend", foreground=COR_PEND)
        self.texto.tag_configure("ok", foreground=COR_OK)
        self.texto.tag_configure("erro", foreground="#ffffff", background=COR_ERRO_FUNDO)
        self.texto.tag_configure("atual", background=COR_ATUAL, foreground="#000000", underline=True)
        self.texto.bind("<Button-1>", lambda e: (self.focar(), "break")[1])

        # Teclado virtual: a tecla esperada recebe destaque e cada dedo tem cor própria.
        self.teclado_frame = ttk.LabelFrame(self, text="  TECLADO VIRTUAL ABNT2  ", padding=12)
        self.teclado_frame.pack(fill="x", pady=(8, 2))
        self.teclas_visuais = {}
        self.cores_teclas = {}
        linhas_teclado = ["1234567890", "qwertyuiop", "asdfghjklç", "zxcvbnm"]
        mapa_dedos = {
            "1":"Mindinho E", "2":"Anelar E", "3":"Médio E", "4":"Indicador E", "5":"Indicador E",
            "6":"Indicador D", "7":"Indicador D", "8":"Médio D", "9":"Anelar D", "0":"Mindinho D",
            "q":"Mindinho E", "a":"Mindinho E", "z":"Mindinho E", "w":"Anelar E", "s":"Anelar E", "x":"Anelar E",
            "e":"Médio E", "d":"Médio E", "c":"Médio E", "r":"Indicador E", "f":"Indicador E", "v":"Indicador E", "t":"Indicador E", "g":"Indicador E", "b":"Indicador E",
            "y":"Indicador D", "h":"Indicador D", "n":"Indicador D", "u":"Indicador D", "j":"Indicador D", "m":"Indicador D",
            "i":"Médio D", "k":"Médio D", "o":"Anelar D", "l":"Anelar D", "p":"Mindinho D", "ç":"Mindinho D"
        }
        self.mapa_dedos = mapa_dedos
        cores_dedos = {"Mindinho E":"#fce7f3", "Anelar E":"#ffedd5", "Médio E":"#fef3c7", "Indicador E":"#dbeafe", "Indicador D":"#dcfce7", "Médio D":"#fef9c3", "Anelar D":"#ffedd5", "Mindinho D":"#fce7f3"}
        for ri, linha in enumerate(linhas_teclado):
            faixa = ttk.Frame(self.teclado_frame)
            faixa.pack(pady=1)
            for ch in linha:
                dedo = mapa_dedos.get(ch, "")
                tecla = tk.Label(faixa, text=ch.upper(), width=3, padx=2, pady=3,
                                 relief="raised", bd=1, bg=cores_dedos.get(dedo, "#f3f4f6"),
                                 font=("TkDefaultFont", 10, "bold"), cursor="hand2")
                tecla.pack(side="left", padx=2)
                self.teclas_visuais[ch] = tecla
                self.cores_teclas[ch] = cores_dedos.get(dedo, "#f3f4f6")
        legenda = ttk.Label(self.teclado_frame, text="Cores indicam o dedo recomendado; a tecla esperada fica destacada.", style="Dica.TLabel")
        legenda.pack(anchor="center", pady=(3, 0))

        self.lbl_stats = ttk.Label(self, text="", style="Stats.TLabel")
        self.lbl_stats.pack(pady=10)

        ttk.Label(self, text="Digite o texto acima. Clique na área do texto se perder o foco.  "
                             "Esc = sair da aula.", style="Dica.TLabel").pack()

        rodape = ttk.Frame(self)
        rodape.pack(pady=8)
        ttk.Button(rodape, text="Reiniciar exercício", command=self._carregar).pack(side="left", padx=6)
        ttk.Button(rodape, text="Sair", command=self._pedir_saida).pack(side="left", padx=6)

        # Campo de entrada invisível (fora da área visível) que recebe o teclado.
        # Usar um Entry garante o funcionamento correto de acentos (teclas mortas).
        self.var = tk.StringVar()
        self.entry = tk.Entry(self, textvariable=self.var)
        self.entry.place(x=-600, y=-600)
        self.var.trace_add("write", self._mudou)
        self.entry.bind("<Return>", lambda e: self._tecla_fim("enter"))
        self.entry.bind("<KP_Enter>", lambda e: self._tecla_fim("enter"))
        self.entry.bind("<Tab>", lambda e: self._tecla_fim("tab"))
        self.entry.bind("<Escape>", lambda e: self._pedir_saida())
        self.entry.bind("<<Paste>>", lambda e: "break")

        self._carregar()
        self._tick()

    # --- utilidades --------------------------------------------------------
    def focar(self):
        self.entry.focus_set()

    def destroy(self):
        if self._job is not None:
            try:
                self.after_cancel(self._job)
            except tk.TclError:
                pass
            self._job = None
        super().destroy()

    @staticmethod
    def _marcador(fim):
        return {"enter": "↵", "tab": "⇥"}.get(fim, "")

    def _set_var(self, valor):
        self._ignorar = True
        self.var.set(valor)
        self._ignorar = False
        self._antigo = valor
        self.entry.icursor("end")

    # --- ciclo dos exercícios ---------------------------------------------
    def _carregar(self):
        exercicio = self.exs[self.i]
        self.inicio = None
        self._set_var("")
        self.texto.config(state="normal")
        self.texto.delete("1.0", "end")
        self.texto.insert("1.0", exercicio["text"] + self._marcador(exercicio["end"]))
        self.texto.config(state="disabled")
        self.lbl_nivel.config(text=f"Nível: {self.niveis[self.i]}   |   Exercício {self.i + 1} de {len(self.exs)}")
        self.lbl_dica.config(text=exercicio["hint"])
        self.barra["value"] = self.i
        self._pintar()
        self._atualizar_teclado()
        self.focar()

    def _atualizar_teclado(self):
        """Destaca a próxima tecla do exercício, sem depender de letras já digitadas."""
        alvo = self.exs[self.i]["text"]
        digitado = self.var.get()
        esperado = alvo[len(digitado):len(digitado) + 1].lower()
        for chave, widget in self.teclas_visuais.items():
            widget.config(relief="raised", bd=1, bg=self.cores_teclas[chave], highlightthickness=0)
        if esperado in self.teclas_visuais:
            widget = self.teclas_visuais[esperado]
            widget.config(relief="solid", bd=3, bg="#86efac", highlightthickness=1, highlightbackground="#166534")
            dedo = self.mapa_dedos.get(esperado, "")
            self.lbl_dica.config(text=f"{self.exs[self.i]['hint']}   |   Próxima tecla: {esperado.upper()} — {dedo}".strip(" |"))

    def _pintar(self):
        exercicio = self.exs[self.i]
        disp = exercicio["text"] + self._marcador(exercicio["end"])
        digitado = self.var.get()
        t = self.texto
        for tag in ("pend", "ok", "erro", "atual"):
            t.tag_remove(tag, "1.0", "end")
        for j, ch in enumerate(disp):
            if j < len(digitado):
                tag = "ok" if digitado[j] == ch else "erro"
            elif j == len(digitado):
                tag = "atual"
            else:
                tag = "pend"
            t.tag_add(tag, f"1.0+{j}c", f"1.0+{j + 1}c")

    def _mudou(self, *_):
        if self._ignorar or self._finalizado:
            return
        novo = self.var.get()
        antigo = self._antigo
        if novo == antigo:
            return
        alvo = self.exs[self.i]["text"]

        if len(novo) > len(antigo) and novo.startswith(antigo):
            if self.inicio is None:
                self.inicio = time.time()
            for k in range(len(antigo), len(novo)):
                self.total_teclas += 1
                if k >= len(alvo) or novo[k] != alvo[k]:
                    self.erros += 1
                else:
                    self.acertos += 1
            if len(novo) > len(alvo):
                novo = novo[:len(alvo)]
                self._set_var(novo)
        elif len(novo) < len(antigo) and antigo.startswith(novo):
            pass  # Backspace
        else:
            self._set_var(antigo)  # edição inesperada (ex.: colar, selecionar tudo)
            return

        self._antigo = novo
        self._pintar()
        self._atualizar_teclado()
        if self.exs[self.i]["end"] == "auto" and novo == alvo:
            self._concluir_exercicio()

    def _tecla_fim(self, tipo):
        exercicio = self.exs[self.i]
        if exercicio["end"] != "auto":
            if exercicio["end"] == tipo and self.var.get() == exercicio["text"]:
                self.total_teclas += 1
                self.acertos += 1
                self._concluir_exercicio()
            else:
                if self.inicio is None:
                    self.inicio = time.time()
                self.total_teclas += 1
                self.erros += 1
        return "break"

    def _concluir_exercicio(self):
        if self.inicio is not None:
            self.tempo += time.time() - self.inicio
            self.inicio = None
        self.i += 1
        if self.i >= len(self.exs):
            self._finalizado = True
            self.barra["value"] = len(self.exs)
            self.ao_terminar(self._resultado())
        else:
            self._carregar()

    # --- estatísticas -------------------------------------------------------
    def _tempo_atual(self):
        t = self.tempo
        if self.inicio is not None:
            t += time.time() - self.inicio
        return t

    def _resultado(self):
        total = self.total_teclas
        precisao = self.acertos / total * 100 if total else 0.0
        t = self.tempo
        wpm = (self.acertos / 5) / (t / 60) if t > 0 else 0.0
        return {"precisao": max(min(precisao, 100.0), 0.0), "wpm": max(wpm, 0.0), "erros": self.erros,
                "teclas": total, "tempo": t}

    def _tick(self):
        if self._finalizado:
            return
        t = self._tempo_atual()
        total = self.total_teclas
        prec = self.acertos / total * 100 if total else 100.0
        wpm = (self.acertos / 5) / (t / 60) if t > 3 else 0.0
        self.lbl_stats.config(text=f"Precisão: {prec:.0f}%     Erros: {self.erros}     "
                                   f"Velocidade: {wpm:.0f} ppm     Tempo: {int(t // 60):02d}:{int(t % 60):02d}")
        self._job = self.after(300, self._tick)

    def _pedir_saida(self):
        if messagebox.askyesno("Sair", "Deseja sair deste treino?\n"
                                       "O resultado desta tentativa não será salvo.", parent=self):
            self._finalizado = True
            self.ao_sair()
        else:
            self.focar()


