# Digitando

Aplicativo de treinamento de digitação para Windows, feito em Python com CustomTkinter.

## Versão atual

A primeira versão contém:
- Lição inicial com a fileira central: A S D F G H J K L Ç.
- Destaque da próxima tecla.
- Letras digitadas corretamente em verde.
- Teclado virtual colorido por dedo.
- Indicadores de velocidade (PPM), precisão e erros.
- Barra de progresso.
- Salvamento local em `progresso.json`.

## Requisitos

- Python 3.10 ou superior
- Windows
- Conexão com a internet para instalar as dependências

## Instalação

Abra o terminal na pasta do projeto e execute:

```powershell
python -m pip install -r requirements.txt
```

## Executar

```powershell
python digitando.py
```

O arquivo `progresso.json` será criado automaticamente na pasta do programa após concluir uma lição.

## Gerar executável

Instale o PyInstaller:

```powershell
python -m pip install pyinstaller
```

Gere o executável:

```powershell
python -m PyInstaller --noconfirm --onefile --windowed --name Digitando digitando.py
```

O executável será criado em `dist/Digitando.exe`.

## Próximas etapas

1. Adicionar fileiras superior e inferior.
2. Criar seleção de lições e níveis.
3. Adicionar palavras, frases, acentos e números.
4. Melhorar o desenho do teclado ABNT2.
5. Criar histórico de desempenho.
