# Digitando — versão aprimorada

Aplicativo de treino de digitação em Python/Tkinter para teclado ABNT2.

## O que mudou\n- Interface renovada com paleta azul-marinho, azul e turquesa, cartões claros, botões destacados e tabelas mais legíveis.
- Menu lateral fixo e painel inicial organizado em cartões.
- 15 aulas agrupadas em cinco categorias, com filtro por situação; nenhuma aula fica bloqueada.
- Teclado virtual ABNT2 que destaca a próxima tecla e mostra o dedo recomendado.
- Métricas explícitas: cada tecla digitada conta como tentativa; correções com Backspace não apagam erros anteriores, e a precisão usa acertos/tentativas. A velocidade usa caracteres corretos divididos por cinco por minuto.
- Salvamento JSON atômico, compatível com `~/.digitando_progresso.json` da versão anterior.
- Histórico de resultados, configurações de fonte/tema, treino livre e teste de velocidade.
- Código separado em módulos para facilitar manutenção.

## Arquivos
- `main.py`: inicia a aplicação.
- `aulas.py`: banco de textos e as 15 aulas.
- `telas.py`: menu, navegação, cartões, progresso, histórico e configurações.
- `digitacao.py`: exercício, captura de teclas, métricas e teclado virtual.
- `progresso.py`: persistência, estatísticas e histórico.

## Requisitos e execução
- Python 3.8 ou superior.
- Tkinter (no Windows, normalmente acompanha a instalação oficial do Python).

Abra um terminal nesta pasta e execute:

```bash
python main.py
```

No Windows, também é possível usar `pythonw main.py` para abrir sem console, ou gerar um executável com PyInstaller:

```bash
python -m pip install pyinstaller
pyinstaller --onefile --windowed --name Digitando main.py
```

O executável será criado na pasta `dist`. Faça backup de `~/.digitando_progresso.json` antes de reinstalações ou testes que alterem o progresso.
