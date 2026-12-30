# -*- coding: utf-8 -*-
"""Conteúdo didático: banco de textos, geradores e as 15 aulas do Digitando."""
import random

# BANCO DE TEXTOS
# ----------------------------------------------------------------------------

PAL_CURTAS = ("casa mesa bola gato rato pato lua sol mar rio vida tudo fogo bolo faca "
              "copo mala rede vaso doce uva ovo").split()
PAL_MEDIAS = ("livro janela amigo escola cidade tempo viagem banco porta carro cavalo "
              "queijo zebra mundo noite vento fruta xadrez verde teclado caderno pessoa "
              "jardim").split()
PAL_LONGAS = ("trabalho computador bicicleta professor caminhada aventura brincadeira "
              "chocolate telefone geladeira aeroporto restaurante universidade transporte "
              "felicidade tecnologia dificuldade").split()
PAL_ASCII = PAL_CURTAS + PAL_MEDIAS + PAL_LONGAS

PAL_ACENTUADAS = ("café avó você pé açúcar coração maçã irmã pássaro lâmpada vovô órgão "
                  "país região música tática ânimo inglês médico história lição feijão "
                  "caminhão amanhã também até está são ação").split()

PAL_FILEIRA_MEIO = ("asa assa sala fala gala fada dada falsa salsa alça faça laça "
                    "salas falas fadas dadas").split()
PAL_FILEIRA_CIMA = ("tipo quero outro porto preto perto porque terror euro tropeiro "
                    "requer pote rio ou tire peru").split()

PAL_DIFICEIS = ("exceção excesso pêssego paralelepípedo pneumonia obstáculo assessor "
                "exceto desenvolvimento irresponsável subsídio beneficência cooperação "
                "hesitação intransigente exuberante").split()

PAL_COMUNS = ("de a o que e do da em um para com não uma os no se na por mais as dos como "
              "mas foi ao ele das tem seu sua ou ser quando muito já eu também só pelo "
              "pela até isso ela entre depois sem mesmo aos").split()

FRASES_CURTAS = [
    "O sol nasce cedo.", "Eu gosto de café.", "A casa é azul.", "Ele sabe nadar.",
    "Vamos ao parque.", "Hoje é um bom dia.", "Maria leu o livro.", "A chuva parou agora.",
]
FRASES_MEDIAS = [
    "O gato dormiu no sofá da sala durante a tarde.",
    "Meu irmão estuda programação todas as noites.",
    "A professora explicou a lição com muita paciência.",
    "No fim de semana vamos visitar a casa da vovó.",
    "Aprender a digitar exige treino e atenção diária.",
]
FRASES_LONGAS = [
    "Quando a chuva finalmente passou, as crianças correram para o quintal e brincaram até o sol se pôr.",
    "A digitação correta, sem olhar para o teclado, economiza tempo e evita cansaço nas mãos e nos olhos.",
    "Todo mundo começa devagar; com prática constante, os dedos aprendem sozinhos onde estão as letras.",
]

TEXTOS = [
    "O teclado é uma das principais formas de conversar com o computador. "
    "Cada tecla tem seu lugar, e os dedos aprendem esse mapa com a prática.",

    "Digitar sem olhar para as teclas é uma habilidade que se constrói aos poucos. "
    "No começo, o ritmo é lento, mas a cada treino os movimentos ficam mais naturais e precisos.",

    "A postura também faz diferença. Mantenha as costas retas, os pés apoiados no chão e "
    "os punhos relaxados na frente do teclado. Assim você digita por mais tempo sem sentir cansaço.",

    "São Paulo é a maior cidade do Brasil, com milhões de pessoas circulando todos os dias. "
    "Entre prédios, parques e avenidas, há lugares para trabalhar, estudar, passear e descobrir novas histórias.",

    "Quem pratica um pouco todos os dias aprende mais rápido do que quem treina muito de vez em quando. "
    "Por isso, prefira sessões curtas e frequentes: quinze minutos por dia já trazem resultados visíveis "
    "em poucas semanas, principalmente se você prestar atenção na precisão antes de buscar velocidade.",
]

TESTES_VELOCIDADE = {
    "Curto": "A prática leva à perfeição. Digite com calma, mantenha o ritmo e confira cada "
             "palavra antes de seguir adiante no texto.",
    "Médio": TEXTOS[1] + " " + TEXTOS[2],
    "Longo": TEXTOS[2] + " " + TEXTOS[3] + " " + TEXTOS[4],
}

# ----------------------------------------------------------------------------
# GERADORES DE EXERCÍCIOS
# Cada exercício: {"text": str, "end": "auto"|"enter"|"tab", "hint": str}
# A aula devolve uma lista de tuplas (nível, exercício), em ordem crescente
# de dificuldade.
# ----------------------------------------------------------------------------


def ex(text, end="auto", hint=""):
    return {"text": text, "end": end, "hint": hint}


def pares(nivel, linhas, hint="", end="auto"):
    return [(nivel, ex(t, end, hint)) for t in linhas]


def amostra(lista, n):
    if len(lista) >= n:
        return random.sample(lista, n)
    return [random.choice(lista) for _ in range(n)]


def linha_palavras(lista, n):
    return " ".join(amostra(lista, n))


def grupos_aleatorios(letras, tam, n_grupos):
    return " ".join("".join(random.choice(letras) for _ in range(tam)) for _ in range(n_grupos))


def construir_fileira(letras, palavras, dica, extras_dificeis=()):
    e = []
    # Fácil: uma letra por vez
    for c in letras:
        e += pares("Fácil", [f"{c*3} {c*3} {c*3}"], f"{dica}  Letra em foco: {c.upper()}")
    # Médio: grupos aleatórios curtos
    e += pares("Médio", [grupos_aleatorios(letras, 2, 6) for _ in range(3)], dica)
    e += pares("Médio", [grupos_aleatorios(letras, 3, 5) for _ in range(3)], dica)
    # Difícil: palavras reais (quando existem) e grupos longos
    if palavras:
        e += pares("Difícil", [linha_palavras(palavras, 4) for _ in range(4)], dica)
    e += pares("Difícil", list(extras_dificeis), dica)
    e += pares("Difícil", [grupos_aleatorios(letras, 5, 4) for _ in range(2)], dica)
    return e


def build_1():
    h = "Dedos sobre A S D F (mão esquerda) e J K L Ç (mão direita). Polegares na barra de espaço."
    e = []
    e += pares("Fácil", ["ff jj ff jj ff jj", "dd kk dd kk dd kk", "ss ll ss ll ss ll",
                         "aa çç aa çç aa çç"], h)
    e += pares("Médio", ["fj fj dk dk sl sl aç aç", "fdsa jklç fdsa jklç",
                         "asdf jklç asdf jklç", "fg jh fg jh fg jh"], h)
    e += pares("Difícil", [grupos_aleatorios("asdfjklç", 3, 6) for _ in range(3)]
               + ["fala sala gala fada alça"], h)
    return e


def build_2():
    return construir_fileira("asdfghjklç", PAL_FILEIRA_MEIO,
                             "Fileira do meio: não tire os indicadores de F e J.",
                             ["asdfg hjklç", "ç lkjh gfdsa", "alça salsa falsa gala"])


def build_3():
    return construir_fileira("qwertyuiop", PAL_FILEIRA_CIMA,
                             "Fileira de cima: estique o dedo e volte à posição inicial.",
                             ["qwert yuiop", "poiuy trewq", "porque quero outro"])


def build_4():
    return construir_fileira("zxcvbnm", [],
                             "Fileira de baixo: dobre os dedos e volte à posição inicial.",
                             ["zxcv bnm", "mnbv cxz", "zxcvbnm mnbvcxz"])


def build_5():
    h = "Use todas as fileiras e volte sempre à posição inicial."
    e = []
    curtas = [w for w in PAL_ASCII if len(w) <= 4]
    medias = [w for w in PAL_ASCII if 5 <= len(w) <= 7]
    longas = [w for w in PAL_ASCII if len(w) >= 8]
    e += pares("Fácil", [linha_palavras(curtas, 4) for _ in range(4)], h)
    e += pares("Médio", [linha_palavras(medias, 3) for _ in range(4)], h)
    e += pares("Difícil", [linha_palavras(longas, 3) for _ in range(3)], h)
    e += pares("Difícil", [grupos_aleatorios("abcdefghijklmnopqrstuvwxyzç", 4, 5) for _ in range(2)], h)
    return e


def build_6():
    h = "Shift: use o mindinho da mão oposta à da letra. Solte o Shift logo após a letra."
    e = []
    e += pares("Fácil", ["Aa Ss Dd Ff Gg Hh Jj Kk Ll Çç", "Qq Ww Ee Rr Tt Yy Uu Ii Oo Pp",
                         "Zz Xx Cc Vv Bb Nn Mm", "FF JJ FF JJ DD KK SS LL"], h)
    e += pares("Médio", ["SOL LUA MAR RIO", "TECLADO MOUSE TELA",
                         " ".join(w.capitalize() for w in amostra(PAL_ASCII, 4)),
                         " ".join(w.capitalize() for w in amostra(PAL_ASCII, 4)),
                         " ".join(w.capitalize() for w in amostra(PAL_ASCII, 4))], h)
    e += pares("Difícil", amostra([
        "Ana e Bruno moram em Curitiba.", "Carlos trabalha no Banco Central.",
        "Paulo e Luiza viajaram para Salvador.", "Fernando comprou um livro de Machado de Assis.",
        "Rafael joga futebol com Gustavo e Daniel.", "Teresa visitou Recife e Porto Alegre.",
    ], 4), h)
    return e


def build_7():
    h = "Para acentuar, aperte primeiro a tecla do acento e depois a letra (ex.: ´ e depois a = á)."
    e = []
    e += pares("Fácil", ["á á é é í í ó ó ú ú", "â â ê ê ô ô", "ã ã õ õ ã õ", "à à à ç ç ç",
                         "á é í ó ú â ê ô ã õ ç"], h)
    e += pares("Médio", [linha_palavras(PAL_ACENTUADAS, 3) for _ in range(5)], h)
    e += pares("Difícil", [
        "Você já tomou café com açúcar hoje?", "A avó comprou maçã, feijão e pão.",
        "Meu irmão comeu feijão e maçã no almoço.", "A lição de história é amanhã às nove horas.",
        "O médico leu a história com atenção.",
    ], h)
    return e


def build_8():
    h = "Símbolos como ! @ # $ % & * ( ) exigem Shift. Use o dedo mais próximo de cada tecla."
    e = []
    e += pares("Fácil", ["1 2 3 4 5 6 7 8 9 0", "123 456 789 012", "10 20 30 40 50 60",
                         "2026 1500 3047 9981"], h)
    e += pares("Médio", ["! @ # $ % & * ( )", "- _ = +", "[ ] { }", "; : , . < >",
                         "/ ? \\ |", "' \" ! ?"], h)
    e += pares("Difícil", ["R$ 1.250,90", "ana.silva@email.com.br", "(11) 98765-4321",
                           "123.456.789-09", "5 + 3 = 8", "10 * (4 - 2) / 5",
                           "50% de desconto!", "#codigo_123 & teste"], h)
    return e


def build_9():
    bs = "Errou? Use Backspace (⌫) para apagar e corrija antes de seguir."
    e = []
    e += pares("Fácil", ["a a a a a a a a", "casa mesa casa mesa", "eu vou ao mar hoje",
                         "um dia de cada vez"], "Espaço: use o polegar. " + bs)
    for p in ("casa", "mesa", "livro", "teclado"):
        e += pares("Médio", [p], "Digite a palavra e pressione Enter (↵) no final.", "enter")
    for p in ("nome", "idade", "cidade", "telefone"):
        e += pares("Médio", [p], "Digite a palavra e pressione Tab (⇥) no final.", "tab")
    e += pares("Difícil", ["Olá, tudo bem?", "Hoje eu vou treinar digitação.",
                           "Enter muda de linha e confirma."], bs + " Termine com Enter (↵).", "enter")
    e += pares("Difícil", ["Nome Sobrenome", "Rua das Flores"], bs + " Termine com Tab (⇥).", "tab")
    return e


def build_10():
    h = "Palavras inteiras: leia a palavra toda antes de digitar."
    e = []
    e += pares("Fácil", [linha_palavras(PAL_CURTAS, 5) for _ in range(4)], h)
    e += pares("Médio", [linha_palavras(PAL_MEDIAS, 4) for _ in range(4)], h)
    e += pares("Difícil", [linha_palavras(PAL_LONGAS, 3) for _ in range(3)], h)
    e += pares("Difícil", [linha_palavras(PAL_ACENTUADAS, 4) for _ in range(3)], h)
    return e


def build_11():
    h = "Frases: atenção às maiúsculas, vírgulas e ao ponto final."
    e = []
    e += pares("Fácil", amostra(FRASES_CURTAS, 5), h)
    e += pares("Médio", amostra(FRASES_MEDIAS, 5), h)
    e += pares("Difícil", FRASES_LONGAS, h)
    return e


def build_12():
    h = "Textos: mantenha um ritmo constante e olhe para o texto, não para o teclado."
    e = []
    e += pares("Fácil", TEXTOS[0:2], h)
    e += pares("Médio", TEXTOS[2:4], h)
    e += pares("Difícil", TEXTOS[4:], h)
    return e


def build_13():
    h = "Foco total na precisão: vá devagar. Meta: 95% ou mais."
    e = []
    e += pares("Fácil", amostra(FRASES_CURTAS, 4), h)
    e += pares("Médio", [linha_palavras(PAL_DIFICEIS, 3) for _ in range(5)], h)
    e += pares("Difícil", amostra(FRASES_MEDIAS, 3) + FRASES_LONGAS[:2], h)
    return e


def build_14():
    h = "Velocidade: mantenha o ritmo sem olhar para o teclado. Não pare para corrigir cada detalhe."
    e = []
    e += pares("Fácil", [linha_palavras(PAL_COMUNS, 8) for _ in range(4)], h)
    e += pares("Médio", amostra(FRASES_MEDIAS, 3) + amostra(FRASES_CURTAS, 3), h)
    e += pares("Difícil", [TEXTOS[0], TEXTOS[1], TEXTOS[2]], h)
    return e


def build_15():
    h = "Teste final: use tudo o que aprendeu. Meta: 90% de precisão ou mais."
    e = []
    e += pares("Aquecimento", [linha_palavras(PAL_LONGAS, 4), linha_palavras(PAL_ACENTUADAS, 4)], h)
    e += pares("Frases", amostra(FRASES_LONGAS + FRASES_MEDIAS, 4), h)
    e += pares("Texto", [TEXTOS[1], TEXTOS[3], TEXTOS[4]], h)
    return e


# ----------------------------------------------------------------------------
# DEFINIÇÃO DAS AULAS
# ----------------------------------------------------------------------------

LESSONS = [
    {"n": 1, "titulo": "Posição inicial dos dedos", "min": 85, "build": build_1,
     "explicacao": "Antes de tudo, aprenda a posição de descanso dos dedos. Mão esquerda: mindinho em A, "
                   "anelar em S, médio em D e indicador em F. Mão direita: indicador em J, médio em K, "
                   "anelar em L e mindinho em Ç. Os polegares ficam sobre a barra de espaço. As teclas F e J "
                   "têm uma pequena marca em relevo para você encontrá-las sem olhar. Depois de cada letra, "
                   "o dedo sempre volta para essa posição.",
     "exemplos": "ff jj ff jj    dd kk dd kk    ss ll ss ll    aa çç aa çç"},
    {"n": 2, "titulo": "Fileira do meio — A, S, D, F, G, H, J, K, L, Ç", "min": 85, "build": build_2,
     "explicacao": "A fileira do meio é a sua base. Além das teclas de descanso, os indicadores também "
                   "alcançam G (esquerda) e H (direita), movendo-se para o lado. Treine cada letra com o dedo "
                   "correto e volte sempre ao F e ao J.",
     "exemplos": "asa  sala  fala  gala  fada  salsa  alça  faça"},
    {"n": 3, "titulo": "Fileira de cima — Q, W, E, R, T, Y, U, I, O, P", "min": 85, "build": build_3,
     "explicacao": "Para a fileira de cima, estique o dedo para cima sem tirar a mão do lugar e volte à "
                   "posição inicial. Q/A pertencem ao mindinho esquerdo, W ao anelar, E ao médio, R e T ao "
                   "indicador esquerdo; Y e U ao indicador direito, I ao médio, O ao anelar e P ao mindinho direito.",
     "exemplos": "tipo  quero  outro  porto  preto  perto  porque  tropeiro"},
    {"n": 4, "titulo": "Fileira de baixo — Z, X, C, V, B, N, M", "min": 85, "build": build_4,
     "explicacao": "Na fileira de baixo, dobre os dedos para baixo e volte à posição inicial. Z fica com o "
                   "mindinho esquerdo, X com o anelar, C com o médio, V e B com o indicador esquerdo; N e M "
                   "com o indicador direito. Esta fileira não tem vogais, então os exercícios usam sequências "
                   "de letras em vez de palavras.",
     "exemplos": "zxc vbn m    mnb vcx z    zxcv bnm"},
    {"n": 5, "titulo": "Misturando as três fileiras", "min": 85, "build": build_5,
     "explicacao": "Agora você combina tudo: fileira de cima, do meio e de baixo em palavras reais. O segredo é "
                   "manter a posição inicial como referência e usar sempre o dedo certo para cada tecla.",
     "exemplos": "casa  janela  teclado  trabalho  computador"},
    {"n": 6, "titulo": "Letras maiúsculas e tecla Shift", "min": 85, "build": build_6,
     "explicacao": "Para escrever letras maiúsculas, segure Shift com o mindinho da mão oposta à da letra: "
                   "se a letra é da mão direita, use o Shift esquerdo, e vice-versa. Solte o Shift assim que "
                   "digitar a letra. Evite o Caps Lock para letras isoladas.",
     "exemplos": "Aa Ss Dd    Maria    Salvador    SOL LUA MAR"},
    {"n": 7, "titulo": "Acentos e caracteres do português", "min": 85, "build": build_7,
     "explicacao": "No teclado ABNT2, os acentos são teclas 'mortas': aperte primeiro o acento e depois a "
                   "vogal. Acento agudo (´) = tecla ao lado do P; crase (`) = Shift + ´; til (~) = tecla ao "
                   "lado do Ç; circunflexo (^) = Shift + ~. O Ç tem tecla própria.",
     "exemplos": "á é í ó ú    â ê ô    ã õ    à    ç    café  avó  coração  maçã"},
    {"n": 8, "titulo": "Números e símbolos do teclado ABNT2", "min": 85, "build": build_8,
     "explicacao": "A fileira de números fica acima das letras. Os símbolos (! @ # $ % & * ( )) ficam nas "
                   "mesmas teclas, com Shift. Há ainda - _ = + [ ] { } ; : , . < > / ? \\ | ' \". "
                   "Treine com calma: números e símbolos exigem os dedos mais esticados.",
     "exemplos": "1234567890    ! @ # $ % & * ( )    R$ 1.250,90    (11) 98765-4321"},
    {"n": 9, "titulo": "Barra de espaço, Enter, Backspace, Tab e outras teclas especiais", "min": 85,
     "build": build_9,
     "explicacao": "Barra de espaço: sempre com o polegar. Enter (↵): muda de linha ou confirma; use o mindinho "
                   "direito. Backspace (⌫): apaga o último caractere; use-o assim que perceber o erro. "
                   "Tab (⇥): pula para o próximo campo ou recua o texto; use o mindinho esquerdo. "
                   "Nesta aula, alguns exercícios terminam com Enter ou Tab (aparecem como ↵ e ⇥ no fim da linha). "
                   "Outras teclas úteis: Caps Lock (fixa maiúsculas), Esc (cancela), Ctrl e Alt (atalhos).",
     "exemplos": "casa ↵    nome ⇥    um dia de cada vez"},
    {"n": 10, "titulo": "Digitação de palavras", "min": 85, "build": build_10,
     "explicacao": "Treine palavras completas, de curtas a longas e, no final, com acentos. Procure ler a "
                   "palavra inteira e digitá-la como um bloco, em vez de letra por letra.",
     "exemplos": "casa  livro  computador  coração  universidade"},
    {"n": 11, "titulo": "Digitação de frases", "min": 85, "build": build_11, 
     "explicacao": "Frases misturam palavras, espaços, maiúsculas e pontuação. Comece com frases curtas e avance "
                   "para frases mais longas. Mantenha o ritmo uniforme, sem acelerar nem travar entre palavras.",
     "exemplos": "O sol nasce cedo.    Eu gosto de café."},
    {"n": 12, "titulo": "Digitação de textos completos", "min": 85, "build": build_12,
     "explicacao": "Textos completos treinam a resistência e a concentração. Olhe para o texto na tela, não para "
                   "o teclado, e mantenha um ritmo constante até o final.",
     "exemplos": "Parágrafos de 2 a 4 linhas, com vírgulas, pontos e acentos."},
    {"n": 13, "titulo": "Treino de precisão e redução de erros", "min": 95, "build": build_13,
     "explicacao": "Aqui a velocidade não importa: o objetivo é errar o mínimo possível. Digite devagar, confira "
                   "cada letra e use Backspace assim que notar um erro. A aula é considerada concluída com "
                   "95% ou mais de precisão.",
     "exemplos": "exceção  excesso  pêssego  paralelepípedo  pneumonia"},
    {"n": 14, "titulo": "Treino de velocidade", "min": 85, "build": build_14,
     "explicacao": "Com a precisão sob controle, é hora de ganhar ritmo. Use palavras muito comuns, frases e "
                   "textos. Mantenha a precisão acima de 85% e tente superar sua velocidade anterior "
                   "(medida em palavras por minuto, ppm).",
     "exemplos": "de a o que e do da em um para com não uma os no se"},
    {"n": 15, "titulo": "Teste final de digitação", "min": 90, "build": build_15,
     "explicacao": "Um teste completo com palavras, frases e textos. Use tudo o que aprendeu. A aula é "
                   "considerada concluída com 90% ou mais de precisão.",
     "exemplos": "Aquecimento -> Frases -> Textos"},
]

# ----------------------------------------------------------------------------
