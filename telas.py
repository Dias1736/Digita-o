# -*- coding: utf-8 -*-
"""Interface principal do Digitando: navegação, aulas, treino e relatórios."""
import tkinter as tk
import tkinter.font as tkfont
from tkinter import messagebox, ttk
from aulas import (LESSONS, PAL_ASCII, PAL_ACENTUADAS, PAL_CURTAS, PAL_MEDIAS, PAL_LONGAS,
                   FRASES_CURTAS, FRASES_MEDIAS, FRASES_LONGAS, TEXTOS, TESTES_VELOCIDADE,
                   amostra, ex, linha_palavras, grupos_aleatorios)
from progresso import Progresso
from digitacao import TelaDigitacao, COR_OK

CATEGORIAS = [
    ("Fundamentos", range(1, 3), "Posição dos dedos e fileira do meio"),
    ("Conhecendo o teclado", range(3, 10), "Fileiras, Shift, acentos, números e teclas especiais"),
    ("Digitação na prática", range(10, 13), "Palavras, frases e textos completos"),
    ("Aperfeiçoamento", range(13, 15), "Precisão e velocidade"),
    ("Avaliação", range(15, 16), "Teste final de digitação"),
]

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Digitando — aprenda a digitar no seu ritmo")
        self.geometry("1180x780")
        self.minsize(850, 600)
        self.prog = Progresso()
        self.atual = None
        self._estilos()
        configuracoes = self.prog.dados.get("configuracoes", {})
        try:
            tkfont.nametofont("TkDefaultFont").configure(size=int(configuracoes.get("fonte", 12)))
        except (tk.TclError, TypeError, ValueError):
            pass
        if configuracoes.get("tema") == "escuro":
            self.configure(background="#111827")
            ttk.Style(self).configure("TFrame", background="#111827")
            ttk.Style(self).configure("TLabel", background="#111827", foreground="#f9fafb")
        self.layout = ttk.Frame(self)
        self.layout.pack(fill="both", expand=True)
        self.sidebar = ttk.Frame(self.layout, padding=(16, 22), width=228, style="Sidebar.TFrame")
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        ttk.Label(self.sidebar, text="⌨ Digitando", style="SideTitle.TLabel").pack(anchor="w", pady=(0, 3))
        ttk.Label(self.sidebar, text="Aprenda no seu ritmo", style="Dica.TLabel").pack(anchor="w", pady=(0, 20))
        for texto, comando in [
            ("⌂  Início", self.tela_inicial), ("▦  Aulas", self.tela_menu_aulas),
            ("⌨  Treino livre", self.tela_treino_livre), ("◷  Velocidade", self.tela_teste_velocidade),
            ("▤  Meu progresso", self.tela_progresso), ("⚙  Configurações", self.tela_configuracoes),
            ("▥  Histórico", self.tela_historico)]:
            ttk.Button(self.sidebar, text=texto, command=comando, style="Side.TButton").pack(fill="x", pady=4)
        ttk.Label(self.sidebar, text="15 aulas • ABNT2", style="Dica.TLabel").pack(side="bottom", anchor="w", pady=6)
        self.container = ttk.Frame(self.layout, padding=(18, 14))
        self.container.pack(side="left", fill="both", expand=True)
        self.tela_inicial()

    def _estilos(self):
        """Tema visual moderno, com contraste suave e componentes consistentes."""
        s = ttk.Style(self)
        try:
            s.theme_use("clam")
        except tk.TclError:
            pass

        # Paleta: azul-marinho, superfícies claras e destaque em turquesa.
        self.C_BG = "#F3F6FB"
        self.C_SURFACE = "#FFFFFF"
        self.C_TEXT = "#172033"
        self.C_MUTED = "#68758A"
        self.C_PRIMARY = "#2563EB"
        self.C_ACCENT = "#0F9D8A"
        self.configure(background=self.C_BG)

        base = tkfont.nametofont("TkDefaultFont").actual("family")
        s.configure(".", font=(base, 11), background=self.C_BG, foreground=self.C_TEXT)
        s.configure("TFrame", background=self.C_BG)
        s.configure("TLabel", background=self.C_BG, foreground=self.C_TEXT)
        s.configure("Titulo.TLabel", font=(base, 29, "bold"), foreground="#14213D")
        s.configure("Titulo2.TLabel", font=(base, 21, "bold"), foreground="#14213D")
        s.configure("Sub.TLabel", font=(base, 12), foreground=self.C_MUTED)
        s.configure("Dica.TLabel", font=(base, 10), foreground=self.C_MUTED)
        s.configure("Nivel.TLabel", font=(base, 11, "bold"), foreground=self.C_PRIMARY)
        s.configure("Stats.TLabel", font=(base, 13, "bold"), foreground="#14213D")
        s.configure("Num.TLabel", font=(base, 27, "bold"), foreground=self.C_PRIMARY)
        s.configure("Rotulo.TLabel", font=(base, 10), foreground=self.C_MUTED)
        s.configure("Ok.TLabel", font=(base, 15, "bold"), foreground="#07856F")
        s.configure("Aviso.TLabel", font=(base, 12, "bold"), foreground="#A16207")

        s.configure("Sidebar.TFrame", background="#14213D")
        s.configure("SideTitle.TLabel", font=(base, 20, "bold"),
                    background="#14213D", foreground="#FFFFFF")
        s.configure("Side.TButton", font=(base, 10, "bold"), padding=(12, 11),
                    anchor="w", background="#1D3156", foreground="#EAF1FF",
                    borderwidth=0, focusthickness=0)
        s.map("Side.TButton",
              background=[("active", "#294675"), ("pressed", self.C_PRIMARY)],
              foreground=[("active", "#FFFFFF"), ("pressed", "#FFFFFF")])

        s.configure("TButton", font=(base, 10, "bold"), padding=(12, 9),
                    background="#E8EEF8", foreground="#20304D",
                    borderwidth=0, focusthickness=0)
        s.map("TButton", background=[("active", "#D8E4F5"), ("pressed", "#C8D8F0")])
        s.configure("Medio.TButton", font=(base, 10, "bold"), padding=(14, 10),
                    background=self.C_PRIMARY, foreground="#FFFFFF")
        s.map("Medio.TButton",
              background=[("active", "#1D4ED8"), ("pressed", "#1E40AF")],
              foreground=[("active", "#FFFFFF"), ("pressed", "#FFFFFF")])
        s.configure("Grande.TButton", font=(base, 12, "bold"), padding=(16, 14),
                    background=self.C_ACCENT, foreground="#FFFFFF")
        s.map("Grande.TButton",
              background=[("active", "#0B806F"), ("pressed", "#08695D")],
              foreground=[("active", "#FFFFFF"), ("pressed", "#FFFFFF")])

        s.configure("TLabelframe", background=self.C_SURFACE,
                    bordercolor="#E1E8F2", relief="solid", borderwidth=1)
        s.configure("TLabelframe.Label", background=self.C_SURFACE,
                    foreground="#33445F", font=(base, 10, "bold"))
        s.configure("Treeview", font=(base, 10), rowheight=30,
                    background="#FFFFFF", fieldbackground="#FFFFFF",
                    foreground=self.C_TEXT, bordercolor="#E1E8F2")
        s.configure("Treeview.Heading", font=(base, 10, "bold"),
                    background="#EAF0F8", foreground="#33445F", padding=8)
        s.map("Treeview", background=[("selected", "#DCEAFE")],
              foreground=[("selected", "#14213D")])
        s.configure("TCombobox", padding=7)
        s.configure("TProgressbar", troughcolor="#E4EAF3",
                    background=self.C_ACCENT, thickness=10)

    def mostrar(self, frame):
        if self.atual is not None:
            self.atual.destroy()
        self.atual = frame
        frame.pack(fill="both", expand=True)

    # ------------------------------------------------------------------ início
    def tela_inicial(self):
        f = ttk.Frame(self.container, padding=24)
        ttk.Label(f, text="Bem-vindo ao Digitando", style="Titulo.TLabel").pack(anchor="w", pady=(8, 2))
        ttk.Label(f, text="Aprenda a digitar no seu ritmo • Teclado ABNT2", style="Sub.TLabel").pack(anchor="w")
        aulas = self.prog.dados["aulas"]
        concl = sum(1 for a in aulas.values() if a.get("concluida"))
        ini = sum(1 for a in aulas.values() if a.get("iniciada"))
        resumo = ttk.LabelFrame(f, text="  SEU APRENDIZADO  ", padding=20)
        resumo.pack(fill="x", pady=18)
        linha = ttk.Frame(resumo); linha.pack(fill="x")
        ttk.Label(linha, text="15 aulas", style="Num.TLabel").pack(side="left", padx=(0, 30))
        ttk.Label(linha, text=f"{concl} concluídas  •  {ini} iniciadas", style="Sub.TLabel").pack(side="left")
        ttk.Label(resumo, text="Todas as aulas estão disponíveis: escolha qualquer uma, sem bloqueios.", style="Dica.TLabel").pack(anchor="w", pady=(8, 0))
        ttk.Label(f, text="O que você quer praticar?", style="Titulo2.TLabel").pack(anchor="w", pady=(6, 8))
        cards = ttk.Frame(f); cards.pack(fill="both", expand=True)
        opcoes = [
            ("Aulas", "15 aulas organizadas em cinco categorias.", self.tela_menu_aulas),
            ("Treino livre", "Pratique letras, palavras, frases e textos.", self.tela_treino_livre),
            ("Velocidade", "Meça palavras por minuto e precisão.", self.tela_teste_velocidade),
            ("Meu progresso", "Compare recordes e veja aulas concluídas.", self.tela_progresso),
        ]
        for i, (titulo, desc, comando) in enumerate(opcoes):
            card = ttk.LabelFrame(cards, text=f"  {titulo}  ", padding=18)
            card.grid(row=i // 2, column=i % 2, sticky="nsew", padx=7, pady=7)
            ttk.Label(card, text=desc, wraplength=260, justify="left").pack(anchor="w", pady=(2, 14))
            ttk.Button(card, text="Acessar  →", command=comando, style="Medio.TButton").pack(anchor="w")
        cards.columnconfigure(0, weight=1); cards.columnconfigure(1, weight=1)
        cards.rowconfigure(0, weight=1); cards.rowconfigure(1, weight=1)
        ult = self.prog.dados.get("ultima_aula")
        if ult:
            ttk.Button(f, text=f"Continuar: Aula {ult} — {LESSONS[ult - 1]['titulo']}",
                       command=self.continuar_ultima, style="Medio.TButton").pack(anchor="w", pady=(10, 0))
        self.mostrar(f)

    def continuar_ultima(self):
        ult = self.prog.dados.get("ultima_aula")
        if not ult:
            messagebox.showinfo("Continuar última aula",
                                "Você ainda não praticou nenhuma aula.\n"
                                "Escolha uma aula no menu para começar — qualquer uma!")
            self.tela_menu_aulas()
            return
        self.tela_intro(ult)

    def tela_comecar(self):
        f = ttk.Frame(self.container, padding=30)
        ttk.Label(f, text="Começar a digitar", style="Titulo2.TLabel").pack(pady=(10, 4))
        ttk.Label(f, text="O que você quer fazer agora?", style="Sub.TLabel").pack(pady=(0, 20))
        itens = [("Começar pela Aula 1 (recomendado para iniciantes)", lambda: self.tela_intro(1)),
                 ("Escolher uma aula", self.tela_menu_aulas),
                 ("Continuar a última aula", self.continuar_ultima),
                 ("Treino livre", self.tela_treino_livre),
                 ("Teste de velocidade", self.tela_teste_velocidade)]
        for txt, cmd in itens:
            ttk.Button(f, text=txt, command=cmd, style="Medio.TButton", width=52).pack(pady=7)
        ttk.Button(f, text="← Voltar", command=self.tela_inicial).pack(pady=20)
        self.mostrar(f)

    # ------------------------------------------------------------ menu de aulas
    def _simbolo(self, n):
        a = self.prog.aula_existente(n)
        if not a or not a.get("iniciada"):
            return "○"
        return "✓" if a.get("concluida") else "●"

    def tela_menu_aulas(self, selecionada=None):
        f = ttk.Frame(self.container, padding=20)
        ttk.Label(f, text="Aulas", style="Titulo2.TLabel").pack(anchor="w")
        ttk.Label(f, text="Escolha qualquer aula. Use o filtro para encontrar aulas novas ou concluídas.", style="Dica.TLabel").pack(anchor="w", pady=(3, 10))
        topo = ttk.Frame(f); topo.pack(fill="x", pady=(0, 8))
        filtro = tk.StringVar(value="Todas")
        ttk.Label(topo, text="Mostrar:").pack(side="left", padx=(0, 8))
        combo = ttk.Combobox(topo, textvariable=filtro, values=("Todas", "Não iniciadas", "Iniciadas", "Concluídas"), state="readonly", width=18)
        combo.pack(side="left")
        canvas = tk.Canvas(f, highlightthickness=0)
        sb = ttk.Scrollbar(f, orient="vertical", command=canvas.yview)
        corpo = ttk.Frame(canvas)
        corpo.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=corpo, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")

        def preencher(*_):
            for child in corpo.winfo_children(): child.destroy()
            estado = filtro.get()
            for nome, numeros, descricao in CATEGORIAS:
                visiveis = []
                for n in numeros:
                    a = self.prog.aula_existente(n) or {}
                    iniciada, concluida = a.get("iniciada", False), a.get("concluida", False)
                    if estado == "Não iniciadas" and iniciada: continue
                    if estado == "Iniciadas" and (not iniciada or concluida): continue
                    if estado == "Concluídas" and not concluida: continue
                    visiveis.append(LESSONS[n - 1])
                if not visiveis: continue
                grupo = ttk.LabelFrame(corpo, text=nome, padding=10)
                grupo.pack(fill="x", pady=6)
                ttk.Label(grupo, text=descricao, style="Dica.TLabel").pack(anchor="w", pady=(0, 6))
                for aula in visiveis:
                    n = aula["n"]; dados = self.prog.aula_existente(n) or {}
                    status = "✓ Concluída" if dados.get("concluida") else ("● Iniciada" if dados.get("iniciada") else "○ Nova")
                    linha = ttk.Frame(grupo); linha.pack(fill="x", pady=3)
                    ttk.Label(linha, text=f"Aula {n:02d}  |  {aula['titulo']}", wraplength=560).pack(side="left", fill="x", expand=True, anchor="w")
                    ttk.Label(linha, text=status, width=13).pack(side="left", padx=8)
                    ttk.Button(linha, text="Abrir aula", command=lambda num=n: self.tela_intro(num)).pack(side="right")
        combo.bind("<<ComboboxSelected>>", preencher)
        preencher()
        self.mostrar(f)

    # --------------------------------------------------------- introdução da aula
    def tela_intro(self, n):
        aula = LESSONS[n - 1]
        f = ttk.Frame(self.container, padding=28)
        ttk.Label(f, text=f"Aula {n}: {aula['titulo']}", style="Titulo2.TLabel", wraplength=920,
                  justify="left").pack(anchor="w")
        ttk.Label(f, text=aula["explicacao"], style="Sub.TLabel", wraplength=920,
                  justify="left").pack(anchor="w", pady=(14, 10))
        ttk.Label(f, text="Exemplos:", style="Nivel.TLabel").pack(anchor="w")
        fonte = tkfont.Font(font="TkFixedFont")
        fonte.configure(size=15)
        tk.Label(f, text=aula["exemplos"], font=fonte, justify="left", anchor="w", bg="#f6f8fa",
                 padx=12, pady=10, wraplength=900).pack(fill="x", pady=(2, 10))
        ttk.Label(f, text="Os exercícios começam fáceis e ficam gradualmente mais difíceis "
                          "(Fácil → Médio → Difícil).", style="Dica.TLabel").pack(anchor="w")
        a = self.prog.aula_existente(n)
        if a and a.get("tentativas"):
            u = a["ultimo"]
            ttk.Label(f, text=f"Seu histórico: melhor precisão {a['melhor_precisao']:.0f}%  •  "
                              f"melhor velocidade {a['melhor_wpm']:.0f} ppm  •  "
                              f"último: {u['precisao']:.0f}% / {u['wpm']:.0f} ppm / {u['erros']} erros",
                      style="Aviso.TLabel").pack(anchor="w", pady=10)
        else:
            ttk.Label(f, text="Você ainda não fez esta aula.", style="Dica.TLabel").pack(anchor="w", pady=10)
        ttk.Label(f, text=f"Para marcar como concluída: precisão mínima de {aula['min']}%.",
                  style="Dica.TLabel").pack(anchor="w")
        botoes = ttk.Frame(f)
        botoes.pack(pady=20)
        ttk.Button(botoes, text="Começar exercícios", style="Medio.TButton",
                   command=lambda: self.iniciar_aula(n)).pack(side="left", padx=8)
        ttk.Button(botoes, text="← Menu de aulas", style="Medio.TButton",
                   command=lambda: self.tela_menu_aulas(n)).pack(side="left", padx=8)
        ttk.Button(botoes, text="Menu principal", style="Medio.TButton",
                   command=self.tela_inicial).pack(side="left", padx=8)
        self.mostrar(f)

    def iniciar_aula(self, n):
        aula = LESSONS[n - 1]
        self.prog.marcar_iniciada(n)
        tela = TelaDigitacao(self, f"Aula {n}: {aula['titulo']}", aula["build"](),
                             ao_terminar=lambda r: self.fim_aula(n, r),
                             ao_sair=lambda: self.tela_intro(n))
        self.mostrar(tela)
        self.after(80, tela.focar)

    def fim_aula(self, n, res):
        aula = LESSONS[n - 1]
        aprovado = res["precisao"] >= aula["min"]
        recordes = self.prog.registrar_aula(n, res, aprovado)
        botoes = [("Repetir aula", lambda: self.iniciar_aula(n)),
                  ("Menu de aulas", lambda: self.tela_menu_aulas(n)),
                  ("Meu progresso", self.tela_progresso)]
        if n < len(LESSONS):
            botoes.insert(1, (f"Ir para a Aula {n + 1}", lambda: self.tela_intro(n + 1)))
        botoes.append(("Menu principal", self.tela_inicial))
        if aprovado:
            msg = f"✓ Aula {n} concluída! (precisão mínima: {aula['min']}%)"
            estilo = "Ok.TLabel"
        else:
            msg = (f"Precisão de {res['precisao']:.0f}% — para concluir a aula é preciso "
                   f"{aula['min']}% ou mais. Repita quando quiser!")
            estilo = "Aviso.TLabel"
        self.tela_resultado(f"Resultado — Aula {n}", res, msg, estilo, recordes, botoes)

    # ---------------------------------------------------------------- resultados
    def tela_resultado(self, titulo, res, msg, estilo, recordes, botoes):
        f = ttk.Frame(self.container, padding=30)
        ttk.Label(f, text=titulo, style="Titulo2.TLabel").pack(pady=(10, 8))
        ttk.Label(f, text=msg, style=estilo, wraplength=860, justify="center").pack(pady=6)
        grade = ttk.Frame(f)
        grade.pack(pady=22)
        itens = [("Precisão", f"{res['precisao']:.0f}%"), ("Velocidade", f"{res['wpm']:.0f} ppm"),
                 ("Erros", str(res["erros"])), ("Tempo", f"{int(res['tempo'] // 60):02d}:{int(res['tempo'] % 60):02d}")]
        for k, (rot, val) in enumerate(itens):
            q = ttk.Frame(grade, padding=18)
            q.grid(row=0, column=k, padx=14)
            ttk.Label(q, text=val, style="Num.TLabel").pack()
            ttk.Label(q, text=rot, style="Rotulo.TLabel").pack()
        for r in recordes:
            ttk.Label(f, text="★ " + r, style="Ok.TLabel").pack()
        caixa = ttk.Frame(f)
        caixa.pack(pady=24)
        for txt, cmd in botoes:
            ttk.Button(caixa, text=txt, command=cmd, style="Medio.TButton").pack(side="left", padx=6)
        self.mostrar(f)

    # --------------------------------------------------------------- treino livre
    def tela_treino_livre(self):
        f = ttk.Frame(self.container, padding=30)
        ttk.Label(f, text="Treino livre", style="Titulo2.TLabel").pack(anchor="w")
        ttk.Label(f, text="Pratique sem estar ligado a uma aula. Escolha o tipo de conteúdo:",
                  style="Sub.TLabel").pack(anchor="w", pady=(4, 16))
        modo = tk.StringVar(value="palavras")
        opcoes = [("Palavras", "palavras"), ("Palavras com acentos", "acentos"), ("Frases", "frases"),
                  ("Textos", "textos"), ("Números e símbolos", "numeros"), ("Teclas que eu escolher:", "teclas")]
        for txt, val in opcoes:
            ttk.Radiobutton(f, text=txt, value=val, variable=modo).pack(anchor="w", pady=3)
        teclas = tk.StringVar(value="asdfjklç")
        ttk.Entry(f, textvariable=teclas, width=30).pack(anchor="w", padx=24, pady=(0, 10))
        linha = ttk.Frame(f)
        linha.pack(anchor="w", pady=8)
        ttk.Label(linha, text="Quantidade de exercícios:").pack(side="left")
        qtd = tk.IntVar(value=6)
        ttk.Spinbox(linha, from_=3, to=15, textvariable=qtd, width=5).pack(side="left", padx=8)
        d = self.prog.dados["treino_livre"]
        if d["ultimo"]:
            u = d["ultimo"]
            ttk.Label(f, text=f"Último treino livre: {u['precisao']:.0f}% • {u['wpm']:.0f} ppm • "
                              f"{u['erros']} erros ({u['data']})", style="Dica.TLabel").pack(anchor="w", pady=6)

        def iniciar():
            try:
                n = max(3, min(15, int(qtd.get())))
            except (tk.TclError, ValueError):
                n = 6
            exs = self._gerar_livre(modo.get(), teclas.get(), n)
            if not exs:
                messagebox.showwarning("Treino livre", "Digite ao menos uma tecla para treinar.")
                return
            tela = TelaDigitacao(self, "Treino livre", exs, ao_terminar=self.fim_livre,
                                 ao_sair=self.tela_treino_livre)
            self.mostrar(tela)
            self.after(80, tela.focar)

        botoes = ttk.Frame(f)
        botoes.pack(anchor="w", pady=14)
        ttk.Button(botoes, text="Iniciar treino", command=iniciar, style="Medio.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(botoes, text="← Voltar", command=self.tela_inicial, style="Medio.TButton").pack(side="left")
        self.mostrar(f)

    @staticmethod
    def _gerar_livre(modo, teclas, n):
        h = "Treino livre — pratique no seu ritmo."
        if modo == "palavras":
            return [("Livre", ex(linha_palavras(PAL_ASCII, 5), hint=h)) for _ in range(n)]
        if modo == "acentos":
            return [("Livre", ex(linha_palavras(PAL_ACENTUADAS, 4), hint=h)) for _ in range(n)]
        if modo == "frases":
            return [("Livre", ex(f, hint=h)) for f in amostra(FRASES_CURTAS + FRASES_MEDIAS + FRASES_LONGAS, n)]
        if modo == "textos":
            return [("Livre", ex(t, hint=h)) for t in amostra(TEXTOS, min(n, len(TEXTOS)))]
        if modo == "numeros":
            simb = "0123456789!@#$%&*()-_=+;:,./?"
            return [("Livre", ex(grupos_aleatorios(simb, 4, 5), hint=h)) for _ in range(n)]
        letras = "".join(c for c in dict.fromkeys(teclas) if not c.isspace())
        if not letras:
            return []
        return [("Livre", ex(grupos_aleatorios(letras, 4, 5), hint=h)) for _ in range(n)]

    def fim_livre(self, res):
        recordes = self.prog.registrar_extra("treino_livre", res)
        self.tela_resultado("Resultado — Treino livre", res, "Treino concluído. Bom trabalho!", "Ok.TLabel",
                            recordes, [("Treinar de novo", self.tela_treino_livre),
                                       ("Meu progresso", self.tela_progresso),
                                       ("Menu principal", self.tela_inicial)])

    # -------------------------------------------------------- teste de velocidade
    def tela_teste_velocidade(self):
        f = ttk.Frame(self.container, padding=30)
        ttk.Label(f, text="Teste de velocidade", style="Titulo2.TLabel").pack(anchor="w")
        ttk.Label(f, text="Mede sua velocidade (palavras por minuto) e sua precisão. O cronômetro "
                          "começa na primeira tecla digitada.", style="Sub.TLabel", wraplength=900,
                  justify="left").pack(anchor="w", pady=(4, 16))
        tam = tk.StringVar(value="Curto")
        for nome, texto in TESTES_VELOCIDADE.items():
            palavras = len(texto.split())
            ttk.Radiobutton(f, text=f"{nome} (≈ {palavras} palavras)", value=nome, variable=tam).pack(anchor="w", pady=3)
        d = self.prog.dados["teste_velocidade"]
        if d["ultimo"]:
            u = d["ultimo"]
            ttk.Label(f, text=f"Melhor: {d['melhor_wpm']:.0f} ppm • {d['melhor_precisao']:.0f}% de precisão.   "
                              f"Último: {u['wpm']:.0f} ppm • {u['precisao']:.0f}% • {u['erros']} erros ({u['data']})",
                      style="Aviso.TLabel", wraplength=900, justify="left").pack(anchor="w", pady=14)

        def iniciar():
            texto = TESTES_VELOCIDADE[tam.get()]
            tela = TelaDigitacao(self, f"Teste de velocidade — {tam.get()}",
                                 [("Teste", ex(texto, hint="Digite o mais rápido que conseguir, com o máximo de precisão."))],
                                 ao_terminar=self.fim_teste, ao_sair=self.tela_teste_velocidade)
            self.mostrar(tela)
            self.after(80, tela.focar)

        botoes = ttk.Frame(f)
        botoes.pack(anchor="w", pady=14)
        ttk.Button(botoes, text="Iniciar teste", command=iniciar, style="Medio.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(botoes, text="← Voltar", command=self.tela_inicial, style="Medio.TButton").pack(side="left")
        self.mostrar(f)

    @staticmethod
    def _nivel_velocidade(wpm):
        if wpm < 20:
            return "iniciante"
        if wpm < 35:
            return "básico"
        if wpm < 50:
            return "intermediário"
        if wpm < 70:
            return "bom"
        return "avançado"

    def fim_teste(self, res):
        recordes = self.prog.registrar_extra("teste_velocidade", res)
        msg = f"Seu nível de velocidade: {self._nivel_velocidade(res['wpm'])}."
        self.tela_resultado("Resultado — Teste de velocidade", res, msg, "Ok.TLabel", recordes,
                            [("Refazer teste", self.tela_teste_velocidade),
                             ("Meu progresso", self.tela_progresso),
                             ("Menu principal", self.tela_inicial)])

    # ------------------------------------------------------------ meu progresso
    def tela_progresso(self):
        f = ttk.Frame(self.container, padding=24)
        ttk.Label(f, text="Meu progresso", style="Titulo2.TLabel").pack(anchor="w")
        ttk.Label(f, text="Dê dois cliques em uma aula para abri-la e continuar praticando. "
                          "ppm = palavras por minuto.", style="Dica.TLabel").pack(anchor="w", pady=(2, 10))
        cols = ("aula", "situacao", "precisao", "velocidade", "erros", "ultimo")
        tv = ttk.Treeview(f, columns=cols, show="headings", height=18)
        cab = {"aula": ("Aula", 330), "situacao": ("Situação", 90), "precisao": ("Melhor precisão", 105),
               "velocidade": ("Melhor velocidade", 120), "erros": ("Erros (último)", 95),
               "ultimo": ("Último resultado", 230)}
        for c in cols:
            tv.heading(c, text=cab[c][0])
            tv.column(c, width=cab[c][1], anchor="w" if c in ("aula", "ultimo") else "center")
        for l in LESSONS:
            a = self.prog.aula_existente(l["n"])
            titulo = f"Aula {l['n']}: {l['titulo']}"
            if not a or not a.get("iniciada"):
                tv.insert("", "end", iid=str(l["n"]), values=(titulo, "Não iniciada", "—", "—", "—", "—"))
                continue
            situ = "Concluída ✓" if a["concluida"] else "Iniciada"
            if a["ultimo"]:
                u = a["ultimo"]
                tv.insert("", "end", iid=str(l["n"]), values=(
                    titulo, situ, f"{a['melhor_precisao']:.0f}%", f"{a['melhor_wpm']:.0f} ppm",
                    u["erros"], f"{u['precisao']:.0f}% • {u['wpm']:.0f} ppm • {u['data']}"))
            else:
                tv.insert("", "end", iid=str(l["n"]), values=(titulo, situ, "—", "—", "—", "—"))
        for nome, chave in (("Treino livre", "treino_livre"), ("Teste de velocidade", "teste_velocidade")):
            d = self.prog.dados[chave]
            if d["ultimo"]:
                u = d["ultimo"]
                tv.insert("", "end", iid=chave, values=(
                    nome, f"{d['sessoes']} sessões", f"{d['melhor_precisao']:.0f}%", f"{d['melhor_wpm']:.0f} ppm",
                    u["erros"], f"{u['precisao']:.0f}% • {u['wpm']:.0f} ppm • {u['data']}"))
            else:
                tv.insert("", "end", iid=chave, values=(nome, "Sem registros", "—", "—", "—", "—"))
        tv.pack(fill="both", expand=True)

        def abrir(_=None):
            sel = tv.selection()
            if not sel:
                return
            if sel[0].isdigit():
                self.tela_intro(int(sel[0]))
            elif sel[0] == "treino_livre":
                self.tela_treino_livre()
            else:
                self.tela_teste_velocidade()

        tv.bind("<Double-Button-1>", abrir)
        tv.bind("<Return>", abrir)

        def zerar():
            if messagebox.askyesno("Zerar progresso", "Apagar todo o seu progresso? Esta ação não pode ser desfeita."):
                self.prog.zerar()
                self.tela_progresso()

        botoes = ttk.Frame(f)
        botoes.pack(pady=12)
        ttk.Button(botoes, text="Praticar selecionada", command=abrir, style="Medio.TButton").pack(side="left", padx=6)
        ttk.Button(botoes, text="Escolher aula", command=self.tela_menu_aulas, style="Medio.TButton").pack(side="left", padx=6)
        ttk.Button(botoes, text="Zerar progresso", command=zerar, style="Medio.TButton").pack(side="left", padx=6)
        ttk.Button(botoes, text="← Voltar", command=self.tela_inicial, style="Medio.TButton").pack(side="left", padx=6)
        self.mostrar(f)


    # -------------------------------------------------------------- configurações
    def tela_configuracoes(self):
        f = ttk.Frame(self.container, padding=28)
        ttk.Label(f, text="Configurações", style="Titulo2.TLabel").pack(anchor="w")
        cfg = self.prog.dados.setdefault("configuracoes", {"fonte": 12, "tema": "claro"})
        ttk.Label(f, text="Tamanho da fonte da interface:", style="Sub.TLabel").pack(anchor="w", pady=(18, 5))
        fonte = tk.IntVar(value=int(cfg.get("fonte", 12)))
        ttk.Combobox(f, textvariable=fonte, values=(10, 11, 12, 13, 14, 16, 18), state="readonly", width=8).pack(anchor="w")
        ttk.Label(f, text="Tema:", style="Sub.TLabel").pack(anchor="w", pady=(18, 5))
        tema = tk.StringVar(value=cfg.get("tema", "claro"))
        ttk.Radiobutton(f, text="Claro", variable=tema, value="claro").pack(anchor="w")
        ttk.Radiobutton(f, text="Escuro", variable=tema, value="escuro").pack(anchor="w")
        ttk.Label(f, text="As configurações são salvas no mesmo arquivo de progresso.", style="Dica.TLabel").pack(anchor="w", pady=12)
        def salvar():
            self.prog.dados["configuracoes"] = {"fonte": int(fonte.get()), "tema": tema.get()}
            self.prog.salvar()
            base = tkfont.nametofont("TkDefaultFont")
            base.configure(size=int(fonte.get()))
            for nome in ("TkTextFont", "TkMenuFont", "TkHeadingFont", "TkCaptionFont"):
                try: tkfont.nametofont(nome).configure(size=int(fonte.get()))
                except tk.TclError: pass
            if tema.get() == "escuro":
                self.configure(background="#111827")
                ttk.Style(self).configure("TFrame", background="#111827")
                ttk.Style(self).configure("TLabel", background="#111827", foreground="#f9fafb")
            else:
                self.configure(background="#f3f4f6")
                ttk.Style(self).configure("TFrame", background="#f3f4f6")
                ttk.Style(self).configure("TLabel", background="#f3f4f6", foreground="#111827")
            messagebox.showinfo("Configurações", "Preferências salvas. Algumas cores podem variar conforme o tema do Windows.")
            self.tela_inicial()
        ttk.Button(f, text="Salvar configurações", command=salvar, style="Medio.TButton").pack(anchor="w", pady=18)
        self.mostrar(f)

    # ---------------------------------------------------------------- histórico
    def tela_historico(self):
        f = ttk.Frame(self.container, padding=20)
        ttk.Label(f, text="Histórico de resultados", style="Titulo2.TLabel").pack(anchor="w")
        ttk.Label(f, text="Registros recentes de aulas, treino livre e testes de velocidade.", style="Dica.TLabel").pack(anchor="w", pady=(3, 10))
        cols = ("data", "tipo", "precisao", "velocidade", "erros", "tempo", "resultado")
        tv = ttk.Treeview(f, columns=cols, show="headings")
        cab = {"data":"Data", "tipo":"Atividade", "precisao":"Precisão", "velocidade":"Velocidade", "erros":"Erros", "tempo":"Tempo", "resultado":"Situação"}
        for c in cols:
            tv.heading(c, text=cab[c]); tv.column(c, width=120 if c != "tipo" else 210, anchor="center")
        for item in reversed(self.prog.dados.get("historico", [])):
            tempo = item.get("tempo", 0)
            situacao = ("Aprovada" if item.get("aprovado") else "Repetir") if item.get("tipo") == "Aula" else "Concluído"
            tv.insert("", "end", values=(item.get("data", "—"), item.get("nome", item.get("tipo", "—")),
                f"{item.get('precisao', 0):.1f}%", f"{item.get('wpm', 0):.1f} ppm", item.get("erros", 0),
                f"{int(tempo // 60):02d}:{int(tempo % 60):02d}", situacao))
        tv.pack(fill="both", expand=True)
        if not self.prog.dados.get("historico"):
            ttk.Label(f, text="Ainda não há resultados registrados. Faça uma aula ou teste para começar.", style="Dica.TLabel").pack(anchor="w", pady=8)
        ttk.Button(f, text="Voltar ao início", command=self.tela_inicial, style="Medio.TButton").pack(anchor="w", pady=12)
        self.mostrar(f)

