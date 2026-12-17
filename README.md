# Digita Fácil

Cole um texto e deixe o computador digitá-lo por você, em qualquer programa do Windows.
Você pode pausar, continuar, cancelar e acompanhar ao vivo o que já foi digitado e o
que ainda falta.

![Editor](docs/editor.png)

| Durante a digitação | Concluído (tema escuro) |
| --- | --- |
| ![Player](docs/player.png) | ![Player escuro](docs/player-escuro.png) |

## Recursos

- **Player flutuante que não rouba o foco.** Durante a digitação, uma janela compacta fica
  sempre no topo. Você clica em Pausar, Continuar ou Cancelar e o cursor continua onde o
  texto está sendo digitado.
- **Prévia ao vivo.** O que já foi digitado aparece em verde, o caractere atual em amarelo
  e o restante sem destaque. Há também barra de progresso, tempo decorrido e tempo restante.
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
  - Tema claro e escuro, seguindo o Windows.
  - Histórico dos últimos textos.
  - Avisos sonoros.
  - O rascunho e as preferências ficam salvos.

## Requisitos

- Windows 10 ou 11
- Python 3.9 ou mais recente. Não há dependências externas.

## Como usar

```powershell
# opção 1: dois cliques em "Digita Fácil.pyw"

# opção 2: rodar como módulo
$env:PYTHONPATH = "src"; python -m digita_facil

# opção 3: instalar e usar o comando
pip install .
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
├── app.py            # controlador: fluxo, atalhos, telas, log
├── engine.py         # motor de digitação (independente de plataforma)
├── config.py         # configurações persistentes
├── ui/
│   ├── theme.py      # paletas clara/escura e estilos ttk
│   ├── widgets.py    # tooltip, controle segmentado, pílula de status
│   ├── model.py      # variáveis das opções compartilhadas entre as telas
│   ├── editor_view.py
│   └── player_view.py
└── winapi/           # SendInput, RegisterHotKey, janela sem ativação
tests/                # pytest com backend falso (não digita de verdade)
```

## Desenvolvimento

```powershell
python -m pip install -e ".[dev]"
python -m pytest
```

As configurações e o log ficam em `%APPDATA%\DigitaFacil`. Para usar outra pasta, defina a
variável `DIGITA_FACIL_HOME`.
