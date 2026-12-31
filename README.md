# Digitando

Aplicativo de treinamento de digitação para Windows, feito em Python com CustomTkinter. O curso acompanha a prática em tempo real e salva o progresso localmente.

## Recursos

- Curso progressivo com 19 aulas, da posição inicial a frases e textos.
- Teclado virtual no padrão ABNT2, com indicação da tecla e do dedo recomendado.
- Feedback visual para acertos e erros, com velocidade, precisão e tempo da tentativa.
- Aulas liberadas conforme o avanço, com meta de pelo menos 90% de precisão.
- Histórico local de tentativas, melhor velocidade e melhor precisão.
- Opção de ocultar as letras do teclado virtual nas aulas avançadas.
- Temas claro, escuro e automático, com preferência salva localmente.

## Requisitos

- Windows 10 ou 11
- Python 3.10 ou superior
- Conexão com a internet apenas para instalar a dependência

## Instalação

1. Baixe ou clone este repositório.
2. Abra o PowerShell na pasta do projeto.
3. (Recomendado) crie e ative um ambiente virtual:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Instale as dependências:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

## Executar

Na pasta do projeto, rode:

```powershell
python digitando.py
```

Clique em **Iniciar prática** e digite o texto mostrado. Use **Aulas** para voltar a uma aula já liberada e **Progresso** para ver seus melhores resultados. A tecla **Esc** reinicia a tentativa atual.

## Progresso e privacidade

O programa guarda aulas concluídas, aula atual, tema e resultados localmente em `progresso.json`. Ao executar o código-fonte, o arquivo fica na pasta do projeto. No executável criado pelo PyInstaller, fica em `%APPDATA%\\Digitando`, fora da pasta temporária interna do executável. Não há conta, login, envio de dados ou sincronização com a nuvem. Para fazer uma cópia, feche o programa e copie esse arquivo. Apagá-lo reinicia o progresso.

## Criar um executável

Com o ambiente virtual ativo, instale o PyInstaller e gere o executável:

```powershell
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed --name Digitando digitando.py
```

O arquivo será criado em `dist\Digitando.exe`. O progresso do executável será gravado em `%APPDATA%\\Digitando\\progresso.json`.

## Solução de problemas

- **O comando `python` não foi encontrado:** instale o Python pelo site oficial e marque a opção para adicioná-lo ao PATH. Também é possível tentar `py -3 digitando.py`.
- **A janela fecha ao abrir:** execute `python digitando.py` pelo PowerShell para ver a mensagem de erro.
- **Acentos ou símbolos não correspondem:** confira se o Windows está usando o layout de teclado esperado. O curso e o teclado virtual foram preparados para ABNT2.

## Estrutura

- `digitando.py`: interface, aulas, cálculo de desempenho e persistência local.
- `requirements.txt`: dependências Python.
