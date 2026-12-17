<p align="center">
  <img src="src/digita_facil/assets/logo.svg" width="104" alt="Logo do Digita Fácil">
</p>

<h1 align="center">Digita Fácil</h1>

<p align="center">
  <b>Cole um texto e ele é digitado sozinho, em qualquer programa do Windows.</b><br>
  Para quando o Ctrl+V não funciona: acesso remoto, máquinas virtuais, sistemas antigos e formulários que bloqueiam colar.
</p>

<p align="center">
  <a href="https://github.com/felipedmoura/digita-facil/releases/latest/download/DigitaFacil.exe"><img src="https://img.shields.io/badge/Baixar%20para%20Windows-DigitaFacil.exe-4F46E5?style=for-the-badge&logo=windows&logoColor=white" alt="Baixar para Windows"></a>
</p>

<p align="center">
  <a href="https://github.com/felipedmoura/digita-facil/releases/latest"><img src="https://img.shields.io/github/v/release/felipedmoura/digita-facil?color=4F46E5&label=vers%C3%A3o" alt="Versão"></a>
  <a href="https://github.com/felipedmoura/digita-facil/releases"><img src="https://img.shields.io/github/downloads/felipedmoura/digita-facil/total?color=2563EB&label=downloads" alt="Downloads"></a>
  <a href="https://github.com/felipedmoura/digita-facil/actions/workflows/tests.yml"><img src="https://github.com/felipedmoura/digita-facil/actions/workflows/tests.yml/badge.svg" alt="Testes"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/felipedmoura/digita-facil?color=16A34A" alt="Licença MIT"></a>
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?logo=windows" alt="Windows 10 e 11">
  <a href="https://github.com/felipedmoura/digita-facil/stargazers"><img src="https://img.shields.io/github/stars/felipedmoura/digita-facil?style=social" alt="Estrelas"></a>
</p>

<p align="center">
  <a href="#️-download">Download</a> ·
  <a href="#-como-usar">Como usar</a> ·
  <a href="#-recursos">Recursos</a> ·
  <a href="docs/GUIA.md">Guia completo</a> ·
  <a href="#-perguntas-frequentes">Perguntas frequentes</a> ·
  <a href="README.en.md">English</a>
</p>

<p align="center">
  <img src="docs/demo.gif" width="860" alt="Demonstração do Digita Fácil: o texto colado é digitado automaticamente em outra janela, com pausa e retomada">
</p>

---

## 💡 Para que serve?

O Digita Fácil é um **digitador automático** (*auto typer*). Você cola um texto e ele
pressiona as teclas por você, caractere por caractere, como se você estivesse digitando.
Isso resolve situações em que **não é possível colar**:

| Situação | Exemplo |
| --- | --- |
| 🖥️ **Acesso remoto** | RDP, VNC, AnyDesk e consoles KVM/IPMI que não compartilham a área de transferência |
| 💿 **Máquinas virtuais** | Hyper-V, VirtualBox e VMware sem os *guest tools* instalados, instalação de sistemas |
| 🔐 **Campos que bloqueiam colar** | Formulários, sistemas legados, terminais e prompts de senha |
| 🎬 **Gravações e demonstrações** | Tutoriais, *screencasts* e apresentações com digitação natural e sem erros |
| ♿ **Acessibilidade** | Inserir textos longos sem esforço repetitivo nas mãos |
| 🧪 **Testes** | Preencher campos e simular a digitação de um usuário real |

## ⬇️ Download

1. Baixe o **[DigitaFacil.exe](https://github.com/felipedmoura/digita-facil/releases/latest/download/DigitaFacil.exe)**.
   É um arquivo único, sem instalação.
2. Abra o arquivo. Na primeira vez, o Windows pode mostrar o aviso *"O Windows protegeu o computador"*,
   comum em programas novos sem assinatura paga. Clique em **Mais informações → Executar assim mesmo**.
   [Por que isso acontece?](#o-windows-ou-o-antivírus-alertou-sobre-o-arquivo-é-seguro)

> Prefere rodar pelo código-fonte? Veja [Rodando pelo código](#️-rodando-pelo-código).

## 🚀 Como usar

1. **Cole o texto** no Digita Fácil: Ctrl+V, o botão *Colar*, ou arraste um arquivo `.txt` para a janela.
2. Escolha a **velocidade** e clique em **Iniciar digitação** (ou aperte **F8**).
3. Durante a contagem regressiva, **clique onde o texto deve ser digitado**.
4. Acompanhe pelo player flutuante e **pause, continue ou cancele** quando quiser.

> ⚡ **Atalho rápido:** em qualquer programa, copie um texto, clique onde ele deve ser
> digitado e aperte **F7**. Não é preciso abrir o editor.

| Tecla | Ação (funciona em qualquer programa) |
| :---: | --- |
| <kbd>F7</kbd> | Digita o que está na área de transferência |
| <kbd>F8</kbd> | Inicia, pausa ou continua |
| <kbd>F9</kbd> | Cancela |

## ✨ Recursos

<table>
  <tr>
    <td width="50%">
      <img src="docs/player.png" alt="Player flutuante mostrando o progresso da digitação">
    </td>
    <td>
      <h3>Player flutuante que não rouba o foco</h3>
      Fica sempre no topo e não tira o cursor do lugar. Você clica em <b>Pausar</b>,
      <b>Continuar</b> ou <b>Cancelar</b> e a digitação segue na janela certa.
      <br><br>
      A prévia ao vivo mostra o que já foi digitado, a letra atual e o que falta, com
      porcentagem, tempo decorrido e tempo restante.
    </td>
  </tr>
  <tr>
    <td>
      <h3>Retome de onde quiser</h3>
      Pausou para corrigir algo? Clique em qualquer ponto do texto e a digitação continua dali.
      Há também um <b>modo compacto</b>, que mostra só o progresso e os botões.
    </td>
    <td><img src="docs/player-compacto.png" alt="Player no modo compacto"></td>
  </tr>
</table>

- **Qualquer caractere.** Acentos, ç, símbolos e emojis em qualquer layout de teclado, inclusive ABNT2.
- **Quatro velocidades** (Lenta, Natural, Rápida e Turbo) ou um intervalo personalizado.
  A velocidade pode ser alterada durante a digitação.
- **Digitação humana.** O ritmo varia, há pausas depois de pontuação e, se você ativar,
  **erros de digitação corrigidos** com Backspace.
- **Opções para cada destino:**
  - *Shift+Enter* nas quebras de linha, para WhatsApp, Teams, Slack e Discord.
  - *Ignorar indentação*, para editores de código.
  - *Modo compatibilidade*, para RDP, máquinas virtuais e jogos.
- **Segurança:**
  - A digitação pausa sozinha se a própria janela do app estiver em foco.
  - Levar o mouse ao canto superior esquerdo da tela pausa na hora (*failsafe*).
  - Enquanto você segura Ctrl, Alt, Shift ou Win, a digitação espera, para não virar atalho.
- **Conforto:**
  - Tema claro e escuro, seguindo o Windows.
  - Histórico dos últimos textos.
  - Avisos sonoros.
  - Rascunho salvo automaticamente.
- **100% local e privado.** Não há internet, contas nem coleta de dados. O código é aberto.

<details>
<summary><b>📸 Mais capturas de tela</b></summary>
<br>

| Editor | Tema escuro |
| --- | --- |
| ![Editor do Digita Fácil](docs/editor.png) | ![Editor no tema escuro](docs/editor-escuro.png) |

| Configurações | Concluído |
| --- | --- |
| ![Configurações](docs/configuracoes.png) | ![Digitação concluída no tema escuro](docs/player-escuro.png) |

</details>

## ❓ Perguntas frequentes

#### O Windows ou o antivírus alertou sobre o arquivo. É seguro?
Sim. O alerta do SmartScreen aparece para programas novos que não têm um certificado de
assinatura pago. Alguns antivírus também desconfiam de qualquer programa que simula o
teclado, porque é isso que um digitador automático faz. Para conferir:
- O código é aberto e o `.exe` é gerado automaticamente pelo
  [GitHub Actions](.github/workflows/release.yml) a partir deste repositório.
- Cada versão publica o hash **SHA-256** do arquivo para conferência.
- Se preferir, [rode pelo código-fonte](#️-rodando-pelo-código).

#### O texto não aparece no programa de destino.
Ative **Configurações → Destino → Modo compatibilidade**. Ele simula as teclas físicas e
funciona em acesso remoto, máquinas virtuais e alguns jogos. Se o destino roda como
administrador, abra o Digita Fácil também como administrador.

#### Em chats, cada linha é enviada como uma mensagem separada.
Ative **Shift+Enter nas quebras de linha**.

#### No editor de código, a indentação fica duplicada.
Ative **Ignorar indentação**: o editor já indenta sozinho.

#### Os atalhos F7, F8 e F9 não funcionam.
Outro programa já usa essas teclas. O app avisa quando isso acontece, e os botões do
player continuam funcionando.

#### Funciona no macOS ou no Linux?
Por enquanto não. O envio de teclas usa a API do Windows. Contribuições são bem-vindas!

Mais respostas e dicas no **[guia completo](docs/GUIA.md)**.

## 🛠️ Rodando pelo código

Requisitos: Windows 10/11 e Python 3.9 ou mais recente.

```powershell
git clone https://github.com/felipedmoura/digita-facil.git
cd digita-facil
pip install -e .
digita-facil            # ou dois cliques em "Digita Fácil.pyw"
```

Para gerar o executável:

```powershell
pip install pyinstaller
python packaging/make_version_info.py
pyinstaller packaging/DigitaFacil.spec --noconfirm   # resultado em dist/DigitaFacil.exe
```

<details>
<summary><b>Arquitetura do projeto</b></summary>

```
src/digita_facil/
├── app.py               # controlador: fluxo, atalhos, janelas, log
├── engine.py            # motor de digitação (independente de plataforma)
├── config.py            # configurações persistentes (%APPDATA%\DigitaFacil)
├── assets/              # logo.svg e icon.ico
├── ui/                  # interface em Qt (PySide6)
│   ├── theme.py         # paletas clara/escura e folha de estilos
│   ├── icons.py         # ícones vetoriais e logo
│   ├── widgets.py       # toggle, controle segmentado, anel de contagem, toast...
│   ├── editor_window.py
│   ├── player_window.py
│   └── settings_dialog.py
└── winapi/              # SendInput (Unicode), RegisterHotKey, janela sem ativação
tests/                   # pytest com teclado simulado (não digita de verdade)
packaging/               # PyInstaller (.exe)
tools/                   # geração do ícone, do GIF e da imagem de divulgação
```

O motor de digitação roda numa thread própria e recebe um *backend* de teclado. Por isso
é testado sem tocar no teclado real.

</details>

## 🤝 Contribuindo

Sugestões, correções e novas ideias são muito bem-vindas! Veja o
**[guia de contribuição](CONTRIBUTING.md)** e as
[issues abertas](https://github.com/felipedmoura/digita-facil/issues).

- 🐛 Encontrou um problema? [Abra um relato de bug](https://github.com/felipedmoura/digita-facil/issues/new?template=bug_report.yml).
- 💡 Tem uma ideia? [Sugira um recurso](https://github.com/felipedmoura/digita-facil/issues/new?template=feature_request.yml).

## ⭐ Gostou?

Se o Digita Fácil te poupou tempo, **deixe uma estrela** ⭐ no repositório. Isso ajuda
outras pessoas a encontrarem o projeto.

## 📄 Licença

[MIT](LICENSE): use, modifique e distribua livremente.

<sub>Palavras-chave: digitador automático, digitar texto automaticamente, auto typer para Windows,
autotyper, simular digitação, colar texto onde não dá para colar, digitar em acesso remoto,
digitar em máquina virtual, digitação automática, alternativa ao AutoHotkey para digitar texto.</sub>
