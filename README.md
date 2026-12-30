# Digitando

Aplicativo de treinamento de digitação para Windows, desenvolvido em Python com CustomTkinter.

## Recursos

- Curso progressivo em 19 aulas, da posição inicial até textos.
- Teclado virtual inspirado no padrão ABNT2, com fileiras e teclas especiais.
- Indicação da próxima tecla e do dedo recomendado.
- Feedback visual para teclas corretas e incorretas.
- Indicadores de velocidade (PPM), precisão, erros e tempo.
- Salvamento local do progresso em `progresso.json`.

## Requisitos

- Python 3.10 ou superior
- Windows
- Dependências listadas em `requirements.txt`

## Instalação

Abra o PowerShell na pasta do projeto e execute:

```powershell
python -m pip install -r requirements.txt
```

## Executar

```powershell
python digitando.py
```

## Progresso

O progresso é armazenado localmente no arquivo `progresso.json`, criado na pasta do programa. Não apague esse arquivo se quiser manter os dados de treinamento.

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

## Observações de teste

A atualização do código-fonte deve ser validada no Windows com o teclado físico ABNT2. Em especial, confira acentos mortos, combinações com Shift/AltGr, símbolos e redimensionamento da janela. A disposição visual do teclado é uma representação de treino e pode exigir ajustes conforme o sistema e o layout configurado no Windows.
