<p align="center">
  <img src="src/digita_facil/assets/logo.svg" width="96" alt="Logo do Digita Fácil">
</p>

<h1 align="center">Digita Fácil</h1>

Cole um texto e deixe o computador digitá-lo por você, em qualquer programa do Windows.
Você pode pausar, continuar, cancelar e acompanhar ao vivo o que já foi digitado e o
que ainda falta.

![Editor](docs/editor.png)

| Player durante a digitação | Concluído (tema escuro) | Modo compacto |
| --- | --- | --- |
| ![Player](docs/player.png) | ![Player escuro](docs/player-escuro.png) | ![Player compacto](docs/player-compacto.png) |

| Configurações | Tema escuro |
| --- | --- |
| ![Configurações](docs/configuracoes.png) | ![Editor escuro](docs/editor-escuro.png) |

## Recursos

- **Player flutuante que não rouba o foco.** Durante a digitação, o editor dá lugar a um
  player sem moldura, sempre no topo e arrastável pelo cabeçalho. Você clica em Pausar,
  Continuar ou Cancelar e o cursor continua onde o texto está sendo digitado. Há também um
  modo compacto, que mostra só o progresso e os botões.
- **Prévia ao vivo.** O que já foi digitado aparece esmaecido, o caractere atual é destacado
  e o restante fica em cor normal. Há também barra de progresso, tempo decorrido e tempo restante.
- **Contagem visual.** Um anel animado indica quanto falta para começar ou continuar.
- **Retomar de qualquer ponto.** Com a digitação pausada, clique no texto para escolher de
  onde ela continua.
- **Atalhos globais**, que funcionam em qualquer programa:

  | Tecla | Ação |
  | --- | --- |
  | `F7` | Digita o que está na área de transferência |
  | `F8` | Inicia, pausa ou continua |
  | `F9` | Cancela |

- **Acentos e qualquer caractere.** Digita á, ç, ã, —, emojis etc. em qualquer layout de
  teclado, inclusive ABNT2.
- **Velocidade.** Presets Lenta, Natural, Rápida e Turbo, ou um intervalo personalizado.
  Pode ser alterada durante a digitação.
- **Digitação natural.** O ritmo humano varia o intervalo entre teclas e faz pausas maiores
  depois de pontuação. A opção de erros de digitação digita uma letra vizinha errada de vez
  em quando e corrige com Backspace.
- **Opções para cada destino:**
  - Shift+Enter nas quebras de linha, para chats onde Enter envia a mensagem.
  - Ignorar indentação, para editores de código que indentam sozinhos.
  - Modo compatibilidade, para acesso remoto, máquinas virtuais e jogos.
- **Segurança.** A digitação pausa sozinha se a janela do app estiver em foco ou se você
  levar o mouse ao canto superior esquerdo da tela (failsafe). Enquanto você segura
  Ctrl, Alt, Shift ou Win, ela espera, para que nenhuma letra vire um atalho.
- **Conforto:**
  - Tema claro e escuro, seguindo o Windows, inclusive na barra de título.
  - Logo e ícones vetoriais próprios.
  - Arraste um arquivo de texto para o editor para carregá-lo.
  - Configurações organizadas por seção, com interruptores, aplicadas na hora.
  - Histórico dos últimos textos.
  - Avisos sonoros.
  - O rascunho e as preferências ficam salvos.

## Requisitos

- Windows 10 ou 11
- Python 3.9 ou mais recente
- [PySide6-Essentials](https://pypi.org/project/PySide6-Essentials/) (Qt), instalado
  automaticamente pelo `pip install`

## Como usar

```powershell
pip install -e .   # instala as dependências

# opção 1: dois cliques em "Digita Fácil.pyw"

# opção 2: rodar como módulo
$env:PYTHONPATH = "src"; python -m digita_facil

# opção 3: usar o comando instalado
digita-facil
```

1. Cole o texto (Ctrl+V ou o botão **Colar**).
2. Escolha a velocidade e clique em **Iniciar digitação** (ou F8).
3. Durante a contagem, clique no lugar onde o texto deve ser digitado.
4. Use o player ou F8/F9 para pausar, continuar e cancelar.

Também dá para não abrir o editor: copie um texto em qualquer programa, clique onde ele
deve ser digitado e aperte **F7**.

## Estrutura

```
src/digita_facil/
├── app.py               # controlador: fluxo, atalhos, janelas, log
├── engine.py            # motor de digitação (independente de plataforma)
├── config.py            # configurações persistentes
├── assets/              # logo.svg e icon.ico
├── ui/                  # interface em Qt (PySide6)
│   ├── theme.py         # paletas clara/escura e folha de estilos
│   ├── icons.py         # ícones vetoriais e logo
│   ├── widgets.py       # toggle, controle segmentado, anel de contagem, toast...
│   ├── settings_store.py
│   ├── editor_window.py
│   ├── player_window.py
│   └── settings_dialog.py
└── winapi/              # SendInput, RegisterHotKey, janela sem ativação
tests/                   # pytest com backend falso (não digita de verdade)
tools/build_icon.py      # gera o icon.ico a partir do logo.svg
```

## Desenvolvimento

```powershell
python -m pip install -e ".[dev]"
python -m pytest
```

As configurações e o log ficam em `%APPDATA%\DigitaFacil`. Para usar outra pasta, defina a
variável `DIGITA_FACIL_HOME`.
