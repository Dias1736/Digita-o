import json
import os
import sys
import time
from pathlib import Path
import tkinter as tk
import customtkinter as ctk

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

PASTA = Path(__file__).resolve().parent
if getattr(sys, "frozen", False):
    PASTA_DADOS = Path(os.environ.get("APPDATA", Path.home())) / "Digitando"
    PASTA_DADOS.mkdir(parents=True, exist_ok=True)
else:
    PASTA_DADOS = PASTA
ARQUIVO_PROGRESO = PASTA_DADOS / "progresso.json"

TECLAS_DE_CONTROLE = {
    "shift_l", "shift_r", "caps_lock", "control_l", "control_r",
    "alt_l", "alt_r", "iso_level3_shift",
    "dead_acute", "dead_grave", "dead_tilde", "dead_circumflex",
    "dead_diaeresis",
}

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
    "a":"mindinho_esq","s":"anelar_esq","d":"medio_esq","f":"indicador_esq","g":"indicador_esq",
    "h":"indicador_dir","j":"indicador_dir","k":"medio_dir","l":"anelar_dir","ç":"mindinho_dir",
    "q":"mindinho_esq","w":"anelar_esq","e":"medio_esq","r":"indicador_esq","t":"indicador_esq",
    "y":"indicador_dir","u":"indicador_dir","i":"medio_dir","o":"anelar_dir","p":"mindinho_dir",
    "z":"mindinho_esq","x":"anelar_esq","c":"medio_esq","v":"indicador_esq","b":"indicador_esq","n":"indicador_dir","m":"indicador_dir",
    "1":"mindinho_esq","2":"anelar_esq","3":"medio_esq","4":"indicador_esq","5":"indicador_esq","6":"indicador_dir","7":"indicador_dir","8":"medio_dir","9":"anelar_dir","0":"mindinho_dir",
    "á":"mindinho_dir","à":"mindinho_dir","ã":"mindinho_dir","â":"mindinho_dir","é":"medio_esq","ê":"medio_esq","í":"medio_dir","ó":"anelar_dir","ô":"anelar_dir","õ":"anelar_dir","ú":"mindinho_dir",
    ".":"mindinho_dir",",":"medio_dir",";":"anelar_dir",":":"anelar_dir","!":"mindinho_esq","?":"mindinho_esq",
    "'":"mindinho_dir", "\"":"mindinho_dir", "-":"mindinho_dir","_":"mindinho_dir","=":"mindinho_dir","+":"mindinho_dir",
    "[":"mindinho_dir","]":"mindinho_dir","{":"mindinho_dir","}":"mindinho_dir","/":"mindinho_dir","\\":"mindinho_dir","|":"mindinho_dir",
    "@":"anelar_esq","#":"medio_esq","$":"indicador_esq","%":"indicador_esq","&":"indicador_dir","*":"indicador_dir",
    "(":"anelar_dir",")":"mindinho_dir","<":"medio_dir",">":"medio_dir","^":"mindinho_dir","~":"mindinho_dir","¨":"mindinho_dir"," ":"polegar"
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
        self.aparencia = self.progresso.get("aparencia", "light")
        if self.aparencia not in ("light", "dark", "system"):
            self.aparencia = "light"
        ctk.set_appearance_mode(self.aparencia)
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
        if getattr(self, "_relogio_after", None) is not None:
            try:
                self.after_cancel(self._relogio_after)
            except tk.TclError:
                pass
        self.posicao = 0
        self.acertos = 0
        self.erros = 0
        self.erros_por_tecla = {}
        self.inicio = None
        self._relogio_after = None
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

    def iniciar_relogio(self):
        """Atualiza o cronômetro usando o início da tentativa atual."""
        self.atualizar_relogio()

    def atualizar_relogio(self):
        if self.inicio is not None and not self.finalizado:
            segundos = int(time.time() - self.inicio)
            self.label_tempo.configure(text=f"{segundos // 60:02d}:{segundos % 60:02d}")
            self._relogio_after = self.after(1000, self.atualizar_relogio)

    def registrar_resultado(self, precisao, ppm):
        """Armazena uma tentativa concluída e atualiza os melhores resultados."""
        historico = self.progresso.setdefault("historico", [])
        historico.append({
            "aula": self.aula_atual + 1,
            "ppm": ppm,
            "precisao": round(precisao, 1),
            "erros": self.erros,
        })
        self.progresso["melhor_ppm"] = max(self.progresso.get("melhor_ppm", 0), ppm)
        self.progresso["melhor_precisao"] = max(
            self.progresso.get("melhor_precisao", 0), round(precisao, 1)
        )
        salvar_progresso(self.progresso)
    def abrir_configuracoes(self):
        """Abre as preferências visuais do aplicativo."""
        janela = ctk.CTkToplevel(self)
        janela.title("Configurações")
        janela.geometry("360x190")
        janela.resizable(False, False)
        janela.transient(self)
        janela.grab_set()

        ctk.CTkLabel(
            janela, text="Aparência do aplicativo",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(anchor="w", padx=22, pady=(24, 8))
        ctk.CTkLabel(
            janela, text="Escolha o tema claro, escuro ou o tema do sistema."
        ).pack(anchor="w", padx=22, pady=(0, 12))

        opcoes = {"Claro": "light", "Escuro": "dark", "Sistema": "system"}
        valor_atual = next(
            (nome for nome, valor in opcoes.items() if valor == self.aparencia),
            "Claro"
        )
        seletor = ctk.CTkOptionMenu(
            janela,
            values=list(opcoes),
            command=lambda nome: self.alterar_aparencia(opcoes[nome]),
        )
        seletor.pack(anchor="w", padx=22, pady=(0, 18))
        seletor.set(valor_atual)

    def alterar_aparencia(self, aparencia):
        self.aparencia = aparencia
        ctk.set_appearance_mode(aparencia)
        self.progresso["aparencia"] = aparencia
        try:
            salvar_progresso(self.progresso)
        except OSError:
            self.mensagem.configure(
                text="Tema alterado, mas não foi possível salvar a preferência.",
                text_color="#DC2626"
            )

    def abrir_aulas(self):
        """Abre a lista de aulas e permite selecionar uma aula liberada."""
        janela = ctk.CTkToplevel(self)
        janela.title("Aulas de digitação")
        janela.geometry("440x560")
        janela.minsize(340, 400)
        janela.transient(self)
        janela.grab_set()

        topo = ctk.CTkFrame(janela, fg_color="transparent")
        topo.pack(fill="x", padx=16, pady=(16, 8))
        ctk.CTkLabel(topo, text="Suas aulas", font=ctk.CTkFont(size=22, weight="bold"),
                     text_color="#182230").pack(anchor="w")
        ctk.CTkLabel(topo, text="Conclua cada aula com pelo menos 90% de precisão.",
                     text_color="#7B8798").pack(anchor="w", pady=(3, 0))

        lista = ctk.CTkScrollableFrame(janela, fg_color="#F7F9FC", corner_radius=14)
        lista.pack(fill="both", expand=True, padx=14, pady=(4, 14))
        liberada = max(0, min(self.progresso.get("aula_liberada", 0), len(self.aulas) - 1))
        concluidas = set(self.progresso.get("aulas_concluidas", []))

        for indice, (titulo, _texto) in enumerate(self.aulas):
            bloqueada = indice > liberada
            if indice in concluidas:
                prefixo = "✓"
            elif bloqueada:
                prefixo = "🔒"
            else:
                prefixo = "▶"
            botao = ctk.CTkButton(
                lista, text=f"{prefixo}  Aula {indice + 1:02d} — {titulo}",
                anchor="w", height=42, corner_radius=10,
                fg_color="#E8EDF5" if bloqueada else "#FFFFFF",
                hover_color="#EAF1FF", text_color="#98A2B3" if bloqueada else "#263445",
                border_width=1, border_color="#E1E7EF",
                state="disabled" if bloqueada else "normal",
                command=lambda i=indice: self._selecionar_aula_da_lista(i, janela)
            )
            botao.pack(fill="x", padx=5, pady=4)

    def _selecionar_aula_da_lista(self, indice, janela=None):
        """Seleciona a aula, atualiza o conteúdo e inicia a prática."""
        if indice > self.progresso.get("aula_liberada", 0):
            return
        self.aula_atual = indice
        self.texto_atual = self.aulas[indice][1]
        self.progresso["aula_atual"] = indice
        salvar_progresso(self.progresso)
        if janela is not None and janela.winfo_exists():
            janela.destroy()
        self.label_aula.configure(
            text=f"AULA {indice + 1:02d} • {self.aulas[indice][0].upper()}"
        )
        self.iniciar_pratica()

    def mostrar_progresso(self):
        """Mostra um resumo simples do progresso salvo."""
        concluidas = len(set(self.progresso.get("aulas_concluidas", [])))
        total = len(self.aulas)
        melhor_ppm = self.progresso.get("melhor_ppm", 0)
        melhor_precisao = self.progresso.get("melhor_precisao", 0)
        resumo = (
            f"Aulas concluídas: {concluidas}/{total}\n"
            f"Melhor velocidade: {melhor_ppm} PPM\n"
            f"Melhor precisão: {melhor_precisao}%"
        )
        self.mensagem.configure(text=resumo, text_color="#2563EB")
        self.focus_force()
    def alternar_letras(self):
        """Alterna a exibição das letras no teclado virtual para treino de memória."""
        self.esconder_letras = not self.esconder_letras
        teclas_letras = set("abcdefghijklmnopqrstuvwxyzç")
        for linha in self.linhas_teclado:
            for chave, legenda, _peso in linha:
                if chave in teclas_letras and chave in self.botoes:
                    self.botoes[chave].configure(text="" if self.esconder_letras else legenda)
        self.botao_esconder.configure(
            text="Mostrar letras" if self.esconder_letras else "Ocultar letras"
        )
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
                command=(
                    self.iniciar_pratica if nome == "Início"
                    else self.abrir_aulas if nome == "Aulas"
                    else self.mostrar_progresso if nome == "Progresso"
                    else self.abrir_configuracoes
                )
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
        self._teclas_visuais = self.botoes
        self.linhas_teclado = [
            [("quote","\"",1),("1","1",1),("2","2",1),("3","3",1),("4","4",1),("5","5",1),("6","6",1),("7","7",1),("8","8",1),("9","9",1),("0","0",1),("-","-",1),("=","=",1),("backspace","⌫",2)],
            [("tab","Tab",1.5),("q","Q",1),("w","W",1),("e","E",1),("r","R",1),("t","T",1),("y","Y",1),("u","U",1),("i","I",1),("o","O",1),("p","P",1),("´","´",1),("[","[",1),("enter","Enter",1.8)],
            [("caps","Caps",1.8),("a","A",1),("s","S",1),("d","D",1),("f","F",1),("g","G",1),("h","H",1),("j","J",1),("k","K",1),("l","L",1),("ç","Ç",1),("~","~",1),("]","]",1)],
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
                chave_visual = " " if chave.isspace() else chave.strip()
                self._teclas_visuais[chave_visual] = botao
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

    def indicador(self, pai, titulo, valor, linha):
        """Cria um cartão de desempenho e devolve o rótulo do valor."""
        cartao = ctk.CTkFrame(
            pai, fg_color="#F8FAFD", corner_radius=14,
            border_width=1, border_color="#E6EAF0"
        )
        cartao.grid(row=linha, column=0, sticky="ew", padx=12, pady=5)
        cartao.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            cartao, text=titulo.upper(), text_color="#7B8798",
            font=ctk.CTkFont(size=10, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=13, pady=(9, 1))

        rotulo_valor = ctk.CTkLabel(
            cartao, text=valor, text_color="#182230",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        rotulo_valor.grid(row=1, column=0, sticky="w", padx=13, pady=(0, 9))
        return rotulo_valor

    def ajustar_teclado_virtual(self, evento=None):
        """Ajusta cada tecla pela largura disponível, sem depender da ordem dos widgets."""
        if not hasattr(self, "_teclas_visuais") or not hasattr(self, "linhas_teclado"):
            return
        largura = max(280, self.teclado_frame.winfo_width())
        unidade = max(20, min(43, int((largura - 24) / 15)))
        altura = max(24, min(34, int(unidade * 0.72)))
        fonte = max(8, min(11, int(unidade * 0.28)))
        for teclas in self.linhas_teclado:
            for chave, _legenda, peso in teclas:
                chave_visual = " " if chave.isspace() else chave.strip()
                botao = self._teclas_visuais.get(chave_visual)
                if botao is None:
                    continue
                botao.configure(
                    width=max(25, int(unidade * peso)),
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
        keysym = (evento.keysym or "").lower()
        if keysym in TECLAS_DE_CONTROLE:
            return "break"

        tecla_visual = self.identificar_tecla_visual(evento)

        if self.finalizado:
            if tecla_visual in self.botoes:
                self.mostrar_feedback_tecla(tecla_visual, False)
            return "break"

        if tecla_visual in ("backspace", "enter", "tab", "shift_l", "shift_r", "caps", "ctrl", "ctrl_r", "alt", "altgr"):
            return "break"
        tecla = evento.char or ""
        if not tecla and evento.keysym.lower() == "space":
            tecla = " "
        if not tecla:
            return "break"
        original = self.texto_atual[self.posicao]
        esperada = original if original.isupper() else original.lower()
        comparada = tecla if original.isupper() else (tecla.lower() if tecla.isalpha() else tecla)
        correta = comparada == esperada
        if self.inicio is None:
            self.inicio = time.time()
            self.iniciar_relogio()
        self.mostrar_feedback_tecla(tecla_visual or tecla, correta)

        if not correta:
            self.erros += 1
            self.erro_atual = tecla
            self.erros_por_tecla[esperada] = self.erros_por_tecla.get(esperada, 0) + 1
            self.mensagem.configure(text=f"Você digitou {tecla!r}; tente {esperada!r}.", text_color="#DC2626")
            self.atualizar_tela()
            self.atualizar_indicadores()
            return "break"

        self.acertos += 1
        self.erro_atual = None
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
        minutos = max((time.time() - self.inicio) / 60, 0.001) if self.inicio else 0.001
        ppm = int((self.acertos / 5) / minutos)
        try:
            self.registrar_resultado(precisao, ppm)
            erro_salvamento = False
        except OSError:
            erro_salvamento = True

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
                erro_salvamento = False
            except OSError:
                erro_salvamento = True
            if erro_salvamento:
                self.mensagem.configure(
                    text="Aula concluída, mas não foi possível salvar o progresso.",
                    text_color="#DC2626"
                )
            else:
                self.mensagem.configure(
                    text=f"Aula concluída com {precisao:.1f}%! Próxima aula liberada.",
                    text_color="#16A36A"
                )
            self.after(1200, self.avancar_aula)
        else:
            mensagem = f"Precisão: {precisao:.1f}%. É necessário atingir 90%. Tente novamente."
            if erro_salvamento:
                mensagem += " A tentativa não foi salva."
            self.mensagem.configure(text=mensagem, text_color="#DC2626")
            self.after(1400, self.iniciar_pratica)

    def avancar_aula(self):
        if self.aula_atual + 1 < len(self.aulas):
            self._selecionar_aula_da_lista(self.aula_atual + 1)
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
