import json
import time
from pathlib import Path
import tkinter as tk
import customtkinter as ctk

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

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
        self.geometry("1280x800")
        self.minsize(1050, 700)
        self.configure(fg_color="#F4F6FA")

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

    def iniciar_pratica(self):
        """Inicia uma nova tentativa da lição e prepara o teclado."""
        self.reiniciar_estado()
        self.mensagem.configure(
            text="Prática iniciada! Digite a sequência exibida.",
            text_color="#2563EB"
        )
        self.atualizar_tela()
        self.focus_force()

    def criar_interface(self):
        # Layout principal: menu lateral, área de treino e métricas.
        self.grid_columnconfigure(0, minsize=72)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, minsize=210)
        self.grid_rowconfigure(0, weight=1)

        menu = ctk.CTkFrame(self, width=72, corner_radius=0, fg_color="#FFFFFF")
        menu.grid(row=0, column=0, sticky="nsew")
        menu.grid_propagate(False)
        ctk.CTkLabel(menu, text="D", width=40, height=40, corner_radius=13,
                     fg_color="#2563EB", text_color="white",
                     font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(22, 30))
        for simbolo, nome in [("⌂", "Início"), ("▤", "Lições"),
                              ("◷", "Progresso"), ("⚙", "Configurações")]:
            ctk.CTkButton(menu, text=simbolo, width=46, height=46,
                          corner_radius=13, fg_color="transparent",
                          hover_color="#EAF1FF", text_color="#526174",
                          font=ctk.CTkFont(size=22),
                          command=lambda n=nome: self.mensagem.configure(
                              text=f"{n}: seção disponível nesta versão inicial.",
                              text_color="#2563EB")).pack(pady=5)
        ctk.CTkLabel(menu, text="ABNT2", text_color="#7B8798",
                     font=ctk.CTkFont(size=10, weight="bold")).pack(side="bottom", pady=20)

        centro = ctk.CTkFrame(self, fg_color="transparent")
        centro.grid(row=0, column=1, sticky="nsew", padx=24, pady=22)
        centro.grid_columnconfigure(0, weight=1)
        centro.grid_rowconfigure(1, weight=1)
        topo = ctk.CTkFrame(centro, fg_color="transparent")
        topo.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        ctk.CTkLabel(topo, text="Digitando", text_color="#182230",
                     font=ctk.CTkFont(size=28, weight="bold")).pack(side="left")
        ctk.CTkLabel(topo, text="Treine. Evolua. Digite melhor.",
                     text_color="#7B8798", font=ctk.CTkFont(size=13)).pack(side="left", padx=15, pady=(10, 0))

        painel = ctk.CTkFrame(centro, fg_color="#FFFFFF", corner_radius=24,
                              border_width=1, border_color="#E6EAF0")
        painel.grid(row=1, column=0, sticky="nsew")
        ctk.CTkLabel(painel, text="LIÇÃO 1  •  FILEIRA CENTRAL",
                     font=ctk.CTkFont(size=11, weight="bold"),
                     text_color="#2563EB").pack(pady=(28, 7))
        ctk.CTkLabel(painel, text="Pratique sua digitação com simplicidade",
                     font=ctk.CTkFont(size=24, weight="bold"),
                     text_color="#182230").pack(padx=15)
        ctk.CTkLabel(painel, text="Posicione os dedos na fileira central e acompanhe a próxima tecla.",
                     font=ctk.CTkFont(size=13), text_color="#7B8798").pack(pady=(7, 17))

        caixa = ctk.CTkFrame(painel, fg_color="#F8FAFD", corner_radius=15,
                             border_width=1, border_color="#E6EAF0")
        caixa.pack(fill="x", padx=28, pady=8)
        ctk.CTkLabel(caixa, text="TEXTO PARA DIGITAR",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color="#7B8798").pack(anchor="w", padx=15, pady=(11, 2))
        self.area_texto = tk.Text(caixa, height=2, wrap="word",
                                  font=("Segoe UI", 24, "bold"),
                                  bg="#F8FAFD", fg="#8994A4",
                                  relief="flat", borderwidth=0,
                                  padx=14, pady=8, cursor="arrow", state="disabled")
        self.area_texto.pack(fill="x", padx=7, pady=(0, 8))
        self.area_texto.tag_configure("correto", foreground="#16A36A")
        self.area_texto.tag_configure("erro", foreground="#E05252")
        self.area_texto.tag_configure("proxima", foreground="#FFFFFF", background="#2563EB")
        self.area_texto.tag_configure("normal", foreground="#8994A4")

        teclado_box = ctk.CTkFrame(painel, fg_color="transparent")
        teclado_box.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(teclado_box, text="TECLADO VIRTUAL • FILEIRA CENTRAL ABNT2",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color="#7B8798").pack(anchor="w", padx=8, pady=(0, 8))
        teclado = ctk.CTkFrame(teclado_box, fg_color="transparent")
        teclado.pack()
        self.botoes = {}
        for coluna, tecla in enumerate(DEDOS):
            botao = ctk.CTkButton(teclado, text="ESPAÇO" if tecla == " " else tecla.upper(),
                                  width=145 if tecla == " " else 58, height=45,
                                  corner_radius=9, fg_color="#F8FAFC",
                                  hover_color="#EAF1FF", text_color="#334155",
                                  border_width=1, border_color="#D9E0E8",
                                  font=ctk.CTkFont(size=15, weight="bold"), state="disabled")
            botao.grid(row=0, column=coluna, padx=3, pady=3)
            self.botoes[tecla] = botao

        self.label_dedo = ctk.CTkLabel(painel, text="Próxima tecla: A  •  Dedo: mindinho esquerdo",
                                       text_color="#2563EB",
                                       font=ctk.CTkFont(size=12, weight="bold"))
        self.label_dedo.pack(pady=(8, 4))
        rodape = ctk.CTkFrame(painel, fg_color="transparent")
        rodape.pack(fill="x", padx=28, pady=(8, 22))
        self.label_progresso = ctk.CTkLabel(rodape, text="Progresso: 0%",
                                             text_color="#7B8798", font=ctk.CTkFont(size=12))
        self.label_progresso.pack(anchor="w", pady=(0, 5))
        self.barra = ctk.CTkProgressBar(rodape, height=8, progress_color="#2563EB",
                                        fg_color="#E9EEF5")
        self.barra.pack(fill="x")
        self.barra.set(0)
        inferior = ctk.CTkFrame(rodape, fg_color="transparent")
        inferior.pack(fill="x", pady=(13, 0))
        self.mensagem = ctk.CTkLabel(inferior, text="Clique em Iniciar prática para começar.",
                                     font=ctk.CTkFont(size=12), text_color="#7B8798")
        self.mensagem.pack(side="left")
        ctk.CTkButton(inferior, text="Iniciar prática", width=165, height=43,
                      corner_radius=22, command=self.iniciar_pratica,
                      fg_color="#2563EB", hover_color="#1D4ED8").pack(side="right")

        lateral = ctk.CTkFrame(self, width=190, corner_radius=20, fg_color="#FFFFFF",
                               border_width=1, border_color="#E6EAF0")
        lateral.grid(row=0, column=2, sticky="nsew", padx=(0, 20), pady=22)
        lateral.grid_propagate(False)
        ctk.CTkLabel(lateral, text="SEU DESEMPENHO", text_color="#7B8798",
                     font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=17, pady=(25, 20))
        self.label_ppm = self.indicador(lateral, "PPM", "0")
        self.label_precisao = self.indicador(lateral, "Precisão", "100%")
        self.label_erros = self.indicador(lateral, "Erros", "0")
        self.label_tempo = self.indicador(lateral, "Tempo", "00:00")
        ctk.CTkLabel(lateral, text="Seu progresso é salvo automaticamente.",
                     text_color="#9AA4B2", wraplength=150,
                     font=ctk.CTkFont(size=10)).pack(padx=15, pady=(18, 0))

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
            if tecla == proxima:
                botao.configure(fg_color="#2563EB", text_color="#FFFFFF",
                                border_width=2, border_color="#2563EB")
            else:
                botao.configure(fg_color="#F8FAFC", text_color="#334155",
                                border_width=1, border_color="#D9E0E8")
        if proxima is not None:
            dedo = DEDOS[proxima].replace("_", " ")
            dedo = "Polegar" if proxima == " " else dedo.title()
            nome_tecla = "ESPAÇO" if proxima == " " else proxima.upper()
            self.label_dedo.configure(text=f"Próxima tecla: {nome_tecla}  •  Dedo: {dedo}")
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
        if hasattr(self, "label_tempo"):
            segundos = int(time.time() - self.inicio) if self.inicio else 0
            self.label_tempo.configure(text=f"{segundos // 60:02d}:{segundos % 60:02d}")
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
