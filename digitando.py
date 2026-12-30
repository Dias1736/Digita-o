import json
import time
from pathlib import Path
import tkinter as tk
import customtkinter as ctk

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

PASTA = Path(__file__).resolve().parent
ARQUIVO_PROGRESO = PASTA / "progresso.json"

AULAS = [
    ("F e J — posição inicial", "fff jjj fj fjf jfj"),
    ("D e K", "fff jjj ddd kkk fd jk df kj"),
    ("S e L", "asdfg hjklç sss lll as sl ds kl"),
    ("A e Ç", "asdfg hjklç aaa ççç asdf jklç"),
    ("G e H", "asdfg hjklç fghj gh ghf jhg"),
    ("Q, W e E", "asdfg hjklç qqq www eee qwe asd"),
    ("R, T e Y", "asdfg hjklç qwert yyy rrr ttt"),
    ("U, I e O", "asdfg hjklç qwerty uuu iii ooo"),
    ("P e revisão superior", "asdfg hjklç qwertyuiop"),
    ("Z, X e C", "asdfg hjklç qwertyuiop zzz xxx ccc"),
    ("V, B e N", "asdfg hjklç qwertyuiop zxcv bbb vvv nnn"),
    ("M e revisão inferior", "asdfg hjklç qwertyuiop zxcvbnm"),
    ("Revisão de todas as letras", "asdfghjklç qwertyuiop zxcvbnm"),
    ("Maiúsculas", "ASDFGHJKLÇ QWERTYUIOP ZXCVBNM"),
    ("Acentos e pontuação", "á é í ó ú à â ê ô ã õ ç . , ; : ! ?"),
    ("Números e símbolos", "1234567890 ! @ # $ % & * + ="),
    ("Palavras", "casa teclado escola programa computador digitação"),
    ("Frases", "Você consegue aprender. A prática leva à perfeição!"),
    ("Textos", "A digitação melhora com prática. Posicione os dedos e digite com atenção.")
]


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
        self.minsize(960, 680)
        self.configure(fg_color="#F4F6FA")

        self.progresso = carregar_progresso()
        self.aulas = AULAS
        self.aula_atual = min(self.progresso.get("aula_atual", 0), len(AULAS) - 1)
        self.texto_atual = AULAS[self.aula_atual][1]
        self.esconder_letras = False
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
        self._feedback_after = None
        self._tecla_feedback = None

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
        # Grade principal: menu, conteúdo central e painel de desempenho.
        self.grid_columnconfigure(0, minsize=72, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, minsize=205, weight=0)
        self.grid_rowconfigure(0, weight=1)

        menu = ctk.CTkFrame(self, width=72, corner_radius=0, fg_color="#FFFFFF")
        menu.grid(row=0, column=0, sticky="nsew")
        menu.grid_columnconfigure(0, weight=1)
        menu.grid_rowconfigure(6, weight=1)

        ctk.CTkLabel(
            menu, text="D", width=40, height=40, corner_radius=13,
            fg_color="#2563EB", text_color="white",
            font=ctk.CTkFont(size=22, weight="bold")
        ).grid(row=0, column=0, padx=16, pady=(22, 30))

        for linha, (simbolo, nome) in enumerate([
            ("⌂", "Início"), ("☷", "Aulas"),
            ("◷", "Progresso"), ("⚙", "Configurações")
        ], start=1):
            ctk.CTkButton(
                menu, text=simbolo, width=46, height=46,
                corner_radius=13, fg_color="transparent",
                hover_color="#EAF1FF", text_color="#526174",
                font=ctk.CTkFont(size=22),
                command=self.abrir_aulas if nome == "Aulas" else (self.mostrar_progresso if nome == "Progresso" else self.iniciar_pratica)
            ).grid(row=linha, column=0, padx=13, pady=5)

        ctk.CTkLabel(
            menu, text="ABNT2", text_color="#7B8798",
            font=ctk.CTkFont(size=10, weight="bold")
        ).grid(row=7, column=0, padx=5, pady=20, sticky="s")

        centro = ctk.CTkFrame(self, fg_color="transparent")
        centro.grid(row=0, column=1, sticky="nsew", padx=22, pady=20)
        centro.grid_columnconfigure(0, weight=1)
        centro.grid_rowconfigure(0, weight=0)
        centro.grid_rowconfigure(1, weight=1)

        topo = ctk.CTkFrame(centro, fg_color="transparent")
        topo.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        topo.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            topo, text="Digitando", text_color="#182230",
            font=ctk.CTkFont(size=28, weight="bold")
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            topo, text="Treine. Evolua. Digite melhor.",
            text_color="#7B8798", font=ctk.CTkFont(size=13)
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        painel = ctk.CTkFrame(
            centro, fg_color="#FFFFFF", corner_radius=24,
            border_width=1, border_color="#E6EAF0"
        )
        painel.grid(row=1, column=0, sticky="nsew")
        painel.grid_columnconfigure(0, weight=1)
        for linha in range(8):
            painel.grid_rowconfigure(linha, weight=1 if linha == 4 else 0)

        self.label_aula = ctk.CTkLabel(
            painel, text=f"AULA {self.aula_atual + 1:02d} • {self.aulas[self.aula_atual][0].upper()}",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#2563EB"
        )
        self.label_aula.grid(row=0, column=0, padx=18, pady=(24, 6))

        ctk.CTkLabel(
            painel, text="Pratique sua digitação com simplicidade",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#182230", justify="center", wraplength=760
        ).grid(row=1, column=0, padx=18, pady=5)

        ctk.CTkLabel(
            painel,
            text="Posicione os dedos na fileira central e acompanhe a próxima tecla.",
            font=ctk.CTkFont(size=13), text_color="#7B8798",
            justify="center", wraplength=760
        ).grid(row=2, column=0, padx=18, pady=(2, 14))

        caixa = ctk.CTkFrame(
            painel, fg_color="#F8FAFD", corner_radius=15,
            border_width=1, border_color="#E6EAF0"
        )
        caixa.grid(row=3, column=0, sticky="ew", padx=28, pady=8)
        caixa.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            caixa, text="TEXTO PARA DIGITAR",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#7B8798"
        ).grid(row=0, column=0, pady=(11, 2))

        self.area_texto = tk.Text(
            caixa, height=2, wrap="word",
            font=("Segoe UI", 32, "bold"),
            bg="#FFFFFF", fg="#111827",
            relief="flat", borderwidth=0,
            padx=14, pady=8, cursor="arrow", state="disabled",
            highlightthickness=0
        )
        self.area_texto.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 8))
        self.area_texto.tag_configure("correto", foreground="#16A36A")
        self.area_texto.tag_configure("erro", foreground="#E05252")
        self.area_texto.tag_configure("proxima", foreground="#FFFFFF", background="#2563EB")
        self.area_texto.tag_configure("normal", foreground="#8994A4")

        teclado_box = ctk.CTkFrame(painel, fg_color="transparent")
        teclado_box.grid(row=4, column=0, sticky="nsew", padx=12, pady=10)
        teclado_box.grid_columnconfigure(0, weight=1)
        teclado_box.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            teclado_box, text="TECLADO VIRTUAL • FILEIRA CENTRAL ABNT2",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#7B8798"
        ).grid(row=0, column=0, pady=(0, 10))

        teclado = ctk.CTkFrame(teclado_box, fg_color="transparent")
        teclado.grid(row=1, column=0, sticky="nsew")
        self.botoes = {}
        self.linhas_teclado = [
            [("esc","Esc",1),("1","1",1),("2","2",1),("3","3",1),("4","4",1),("5","5",1),("6","6",1),("7","7",1),("8","8",1),("9","9",1),("0","0",1),("-","-",1),("=","=",1),("backspace","⌫",2)],
            [("tab","Tab",1.5),("q","Q",1),("w","W",1),("e","E",1),("r","R",1),("t","T",1),("y","Y",1),("u","U",1),("i","I",1),("o","O",1),("p","P",1),("´","´",1),("[","[",1),("enter","Enter",1.8)],
            [("caps","Caps",1.8),("a","A",1),("s","S",1),("d","D",1),("f","F",1),("g","G",1),("h","H",1),("j","J",1),("k","K",1),("l","L",1),("ç","Ç",1),("~","~",1),("] ","]",1)],
            [("shift_l","Shift",2.2),("\\","\\",1),("z","Z",1),("x","X",1),("c","C",1),("v","V",1),("b","B",1),("n","N",1),("m","M",1),(",",",",1),(".", ".",1),(";",";",1),("/","/",1),("shift_r","Shift",2.2)],
            [("ctrl","Ctrl",1.5),("win","Win",1.3),("alt","Alt",1.3),(" ","ESPAÇO",6),("altgr","AltGr",1.5),("ctrl_r","Ctrl",1.5)]
        ]
        for linha, teclas in enumerate(self.linhas_teclado):
            faixa = ctk.CTkFrame(teclado, fg_color="transparent")
            faixa.grid(row=linha, column=0, sticky="ew")
            for coluna, (chave, legenda, peso) in enumerate(teclas):
                faixa.grid_columnconfigure(coluna, weight=max(1, int(peso * 2)))
                botao = ctk.CTkButton(
                    faixa, text=legenda, height=36, corner_radius=7,
                    fg_color="#FFFFFF", hover_color="#F1F5F9",
                    text_color="#172033", border_width=1,
                    border_color="#CBD5E1",
                    font=ctk.CTkFont(size=12, weight="bold"),
                    state="disabled"
                )
                botao.grid(row=0, column=coluna, sticky="ew", padx=2, pady=2)
                self.botoes[chave.strip()] = botao
        self.teclado_frame = teclado
        teclado.bind("<Configure>", self.ajustar_teclado_virtual)
        self.after(150, self.ajustar_teclado_virtual)

        self.botao_esconder = ctk.CTkButton(
            teclado_box, text="Ocultar letras", width=130, height=30,
            command=self.alternar_letras, fg_color="#EEF2FF",
            hover_color="#DBEAFE", text_color="#1D4ED8"
        )
        self.botao_esconder.grid(row=2, column=0, pady=(5, 0))
        self.botao_esconder.grid_remove()

        self.label_dedo = ctk.CTkLabel(
            painel, text="Próxima tecla: A  •  Dedo: mindinho esquerdo",
            text_color="#2563EB",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.label_dedo.grid(row=5, column=0, padx=12, pady=(8, 5))

        rodape = ctk.CTkFrame(painel, fg_color="transparent")
        rodape.grid(row=6, column=0, sticky="ew", padx=28, pady=(8, 22))
        rodape.grid_columnconfigure(0, weight=1)

        self.label_progresso = ctk.CTkLabel(
            rodape, text="Progresso: 0%", text_color="#7B8798",
            font=ctk.CTkFont(size=12)
        )
        self.label_progresso.grid(row=0, column=0, sticky="w", pady=(0, 5))

        self.barra = ctk.CTkProgressBar(
            rodape, height=8, progress_color="#2563EB",
            fg_color="#E9EEF5"
        )
        self.barra.grid(row=1, column=0, sticky="ew")
        self.barra.set(0)

        inferior = ctk.CTkFrame(rodape, fg_color="transparent")
        inferior.grid(row=2, column=0, sticky="ew", pady=(14, 0))
        inferior.grid_columnconfigure(0, weight=1)

        self.mensagem = ctk.CTkLabel(
            inferior, text="Clique em Iniciar prática para começar.",
            font=ctk.CTkFont(size=12), text_color="#7B8798",
            wraplength=420, justify="left"
        )
        self.mensagem.grid(row=0, column=0, sticky="w", padx=(0, 10))

        ctk.CTkButton(
            inferior, text="Iniciar prática", width=165, height=43,
            corner_radius=22, command=self.iniciar_pratica,
            fg_color="#2563EB", hover_color="#1D4ED8"
        ).grid(row=0, column=1, sticky="e")

        lateral = ctk.CTkFrame(
            self, width=205, corner_radius=20, fg_color="#FFFFFF",
            border_width=1, border_color="#E6EAF0"
        )
        lateral.grid(row=0, column=2, sticky="nsew", padx=(0, 18), pady=20)
        lateral.grid_columnconfigure(0, weight=1)
        lateral.grid_rowconfigure(5, weight=1)

        ctk.CTkLabel(
            lateral, text="SEU DESEMPENHO", text_color="#7B8798",
            font=ctk.CTkFont(size=10, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=17, pady=(25, 20))

        self.label_ppm = self.indicador(lateral, "PPM", "0", 1)
        self.label_precisao = self.indicador(lateral, "Precisão", "100%", 2)
        self.label_erros = self.indicador(lateral, "Erros", "0", 3)
        self.label_tempo = self.indicador(lateral, "Tempo", "00:00", 4)

        ctk.CTkLabel(
            lateral, text="Seu progresso é salvo automaticamente.",
            text_color="#9AA4B2", wraplength=155, justify="left",
            font=ctk.CTkFont(size=10)
        ).grid(row=6, column=0, sticky="sw", padx=15, pady=(18, 20))

    def ajustar_teclado_virtual(self, evento=None):
        if not hasattr(self, "teclado_frame"):
            return
        largura = max(300, self.teclado_frame.winfo_width())
        altura = max(27, min(39, int((self.winfo_height() - 500) / 5)))
        fonte = max(9, min(13, largura // 100))
        for botao in self.botoes.values():
            botao.configure(height=altura, font=ctk.CTkFont(size=fonte, weight="bold"))

    def abrir_aulas(self):
        janela = ctk.CTkToplevel(self)
        janela.title("Aulas de digitação")
        janela.geometry("430x540")
        lista = ctk.CTkScrollableFrame(janela, label_text="CURSO DE DIGITAÇÃO")
        lista.pack(fill="both", expand=True, padx=12, pady=12)
        liberada = self.progresso.get("aula_liberada", 0)
        feitas = self.progresso.get("aulas_concluidas", [])
        for i, (titulo, texto) in enumerate(self.aulas):
            bloqueada = i > liberada
            rotulo = ("✓ " if i in feitas else ("🔒 " if bloqueada else "▶ ")) + f"{i+1:02d}. {titulo}"
            ctk.CTkButton(
                lista, text=rotulo, anchor="w",
                state="disabled" if bloqueada else "normal",
                fg_color="#E5E7EB" if bloqueada else "#2563EB",
                command=lambda indice=i, win=janela: (win.destroy(), self.selecionar_aula(indice))
            ).pack(fill="x", pady=3)

    def selecionar_aula(self, indice):
        if indice > self.progresso.get("aula_liberada", 0):
            return
        self.aula_atual = indice
        self.texto_atual = self.aulas[indice][1]
        self.iniciar_pratica()
        self.atualizar_tela()

    def mostrar_progresso(self):
        feitas = len(self.progresso.get("aulas_concluidas", []))
        self.mensagem.configure(text=f"Aulas concluídas: {feitas} de {len(self.aulas)}.", text_color="#2563EB")

    def alternar_letras(self):
        if self.aula_atual < 13:
            self.mensagem.configure(text="Ocultar letras fica disponível nas aulas avançadas.", text_color="#2563EB")
            return
        self.esconder_letras = not self.esconder_letras
        self.botao_esconder.configure(text="Mostrar letras" if self.esconder_letras else "Ocultar letras")
        for chave, botao in self.botoes.items():
            if len(chave) == 1 and chave.isalpha():
                botao.configure(text=" " if self.esconder_letras else chave.upper())

    def indicador(self, pai, titulo, valor, linha):
        quadro = ctk.CTkFrame(pai, fg_color="#292D38", corner_radius=10)
        quadro.grid(row=linha, column=0, sticky="ew", padx=12, pady=6)
        quadro.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            quadro, text=titulo, text_color="#8B93A3",
            font=ctk.CTkFont(size=10, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(9, 1))

        label = ctk.CTkLabel(
            quadro, text=valor, text_color="#F9FAFB",
            font=ctk.CTkFont(size=21, weight="bold")
        )
        label.grid(row=1, column=0, sticky="w", padx=12, pady=(0, 9))
        return label

    def ajustar_teclado_virtual(self, evento=None):
        """Dimensiona as teclas para caberem na largura disponível."""
        if not hasattr(self, "botoes"):
            return
        largura = self.botoes["a"].master.winfo_width()
        if largura < 100:
            return
        espacamento = 4 * len(self._teclas_visuais)
        largura_tecla = max(30, min(76, (largura - espacamento) // 13))
        altura = max(30, min(48, int(largura_tecla * 0.78)))
        fonte = max(9, min(15, int(largura_tecla * 0.23)))
        for chave, botao in self.botoes.items():
            fator = 1.7 if chave == " " else (1.35 if chave == "backspace" else 1.0)
            botao.configure(
                width=int(largura_tecla * fator),
                height=altura,
                font=ctk.CTkFont(size=fonte, weight="bold")
            )

    def identificar_tecla_visual(self, evento):
        """Identifica letras, espaço, acentos e teclas especiais."""
        char = (evento.char or "").lower()
        if char in self.botoes:
            return char
        keysym = (evento.keysym or "").lower()
        if keysym == "backspace":
            return "backspace"
        if keysym == "space":
            return " "
        if keysym == "ccedilla":
            return "ç"
        if keysym in ("dead_acute", "acute"):
            return "´"
        if keysym in ("dead_grave", "grave"):
            return "grave"
        if keysym in ("dead_tilde", "asciitilde"):
            return "~"
        if keysym in ("dead_circumflex", "asciicircum"):
            return "^"
        if keysym == "dead_diaeresis":
            return "¨"
        return char or keysym

    def mostrar_feedback_tecla(self, tecla, correta):
        """Destaca a tecla pressionada durante 200 milissegundos."""
        if self._feedback_after is not None:
            try:
                self.after_cancel(self._feedback_after)
            except tk.TclError:
                pass
        self._tecla_feedback = tecla
        botao = self.botoes.get(tecla)
        if botao:
            cor = "#2563EB" if correta else "#DC2626"
            botao.configure(
                fg_color=cor, hover_color=cor,
                text_color="#FFFFFF", border_color=cor
            )
        self._feedback_after = self.after(200, self.limpar_feedback_tecla)

    def limpar_feedback_tecla(self):
        self._feedback_after = None
        self._tecla_feedback = None
        self.atualizar_tela()

    def tecla_pressionada(self, evento):
        tecla_visual = self.identificar_tecla_visual(evento)

        if self.finalizado:
            if tecla_visual in self.botoes:
                self.mostrar_feedback_tecla(tecla_visual, False)
            return "break"

        if tecla_visual == "backspace":
            self.mostrar_feedback_tecla("backspace", False)
            return "break"

        tecla = (evento.char or "").lower()
        if not tecla and evento.keysym.lower() == "space":
            tecla = " "
        if tecla not in DEDOS:
            if tecla_visual:
                self.mostrar_feedback_tecla(tecla_visual, False)
            return "break"

        if self.inicio is None:
            self.inicio = time.time()

        esperada = self.texto_atual[self.posicao].lower()
        correta = tecla == esperada
        self.mostrar_feedback_tecla(tecla_visual or tecla, correta)

        if not correta:
            self.erros += 1
            self.mensagem.configure(
                text=f"Ops! A próxima tecla é {esperada.upper()}. Tente novamente.",
                text_color="#F87171"
            )
            self.atualizar_indicadores()
            return "break"

        self.acertos += 1
        self.posicao += 1
        if self.posicao == len(self.texto_atual):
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
        for indice, caractere in enumerate(self.texto_atual):
            if indice < self.posicao:
                tag = "correto"
            elif indice == self.posicao:
                tag = "proxima"
            else:
                tag = "normal"
            self.area_texto.insert("end", caractere, tag)
        self.area_texto.configure(state="disabled")

        proxima = self.texto_atual[self.posicao].lower() if self.posicao < len(self.texto_atual) else None
        self.label_aula.configure(text=f"AULA {self.aula_atual + 1:02d} • {self.aulas[self.aula_atual][0].upper()}")
        if self.aula_atual >= 13:
            self.botao_esconder.grid()
        else:
            self.botao_esconder.grid_remove()
        for tecla, botao in self.botoes.items():
            if tecla == self._tecla_feedback:
                continue
            if tecla == proxima:
                botao.configure(
                    fg_color="#2563EB", hover_color="#2563EB",
                    text_color="#FFFFFF", border_width=2,
                    border_color="#2563EB"
                )
            else:
                botao.configure(
                    fg_color="#F8FAFC", hover_color="#EAF1FF",
                    text_color="#334155", border_width=1,
                    border_color="#D9E0E8"
                )
        if proxima is not None:
            dedo = DEDOS.get(proxima, "teclado").replace("_", " ")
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
        percentual = self.posicao / len(self.texto_atual)
        self.barra.set(percentual)
        self.label_progresso.configure(
            text=f"Progresso: {int(percentual * 100)}%"
        )

    def concluir_licao(self):
        self.finalizado = True
        total = self.acertos + self.erros
        precisao = self.acertos / total * 100 if total else 100
        if precisao >= 90:
            feitas = set(self.progresso.get("aulas_concluidas", []))
            feitas.add(self.aula_atual)
            self.progresso["aulas_concluidas"] = sorted(feitas)
            self.progresso["aula_liberada"] = max(
                self.progresso.get("aula_liberada", 0),
                min(self.aula_atual + 1, len(self.aulas) - 1)
            )
            self.progresso["aula_atual"] = min(self.aula_atual + 1, len(self.aulas) - 1)
            self.progresso["licoes_concluidas"] = len(feitas)
            try:
                salvar_progresso(self.progresso)
                self.mensagem.configure(text=f"Aula concluída com {precisao:.1f}%! Próxima aula liberada.", text_color="#16A36A")
            except OSError:
                self.mensagem.configure(text="Aula concluída, mas não foi possível salvar o progresso.", text_color="#DC2626")
            self.after(1200, self.avancar_aula)
        else:
            self.mensagem.configure(text=f"Precisão: {precisao:.1f}%. É necessário atingir 90%. Tente novamente.", text_color="#DC2626")
            self.after(1400, self.iniciar_pratica)

    def avancar_aula(self):
        if self.aula_atual + 1 < len(self.aulas):
            self.selecionar_aula(self.aula_atual + 1)
        else:
            self.mensagem.configure(text="Você concluiu todo o curso!", text_color="#16A36A")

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
