# Guia completo do Digita Fácil

Este guia explica cada recurso do app e traz dicas para os programas de destino mais comuns.

- [Primeiros passos](#primeiros-passos)
- [Durante a digitação](#durante-a-digitação)
- [Configurações](#configurações)
- [Dicas por programa de destino](#dicas-por-programa-de-destino)
- [Solução de problemas](#solução-de-problemas)
- [Onde ficam os dados](#onde-ficam-os-dados)

## Primeiros passos

1. Baixe o [DigitaFacil.exe](https://github.com/felipedmoura/digita-facil/releases/latest/download/DigitaFacil.exe)
   e abra-o. Ele é portátil: pode ficar em qualquer pasta ou num pendrive.
2. Coloque o texto no editor de uma destas formas:
   - **Ctrl+V** ou o botão **Colar**;
   - o botão **Abrir**, ou arraste um arquivo de texto para a janela;
   - **Recentes**, para reutilizar um texto já digitado.
3. Escolha a velocidade e clique em **Iniciar digitação** (ou <kbd>F8</kbd> / <kbd>Ctrl+Enter</kbd>).
4. O editor dá lugar ao **player**. Durante a contagem regressiva (5 s por padrão), clique no
   campo onde o texto deve ser digitado.

### O atalho F7

O jeito mais rápido de usar: em qualquer programa, **copie** um texto, **clique** onde ele
deve ser digitado e aperte <kbd>F7</kbd>. O Digita Fácil precisa estar aberto, mas pode
ficar minimizado.

## Durante a digitação

O player fica sempre visível e **não rouba o foco**: clicar nele não tira o cursor do
programa de destino.

| Ação | Como fazer |
| --- | --- |
| Pausar e continuar | Botão principal ou <kbd>F8</kbd>. Ao continuar há uma contagem curta (2 s) para reposicionar o cursor |
| Cancelar | Botão **Cancelar** ou <kbd>F9</kbd> |
| Continuar de outro ponto | Com a digitação pausada, clique no ponto desejado do texto, no player |
| Mudar a velocidade | Use o seletor do player. A mudança vale na hora |
| Mover o player | Arraste pelo cabeçalho |
| Modo compacto | Botão de seta no canto superior direito |

### Pausas automáticas

Por segurança, a digitação pausa sozinha quando:
- a janela do Digita Fácil fica em foco, para ele não digitar em si mesmo;
- o mouse vai ao **canto superior esquerdo** da tela (*failsafe*, pode ser desativado).

Enquanto você segura **Ctrl, Alt, Shift ou Win**, a digitação apenas espera. Assim, uma
letra nunca vira um atalho, como Ctrl+W.

## Configurações

Abra pelo ícone de ajustes no canto superior direito ou com <kbd>Ctrl+,</kbd>. As mudanças
valem na hora.

| Opção | O que faz |
| --- | --- |
| Intervalo entre teclas | Tempo base entre caracteres. Os presets usam Lenta = 110 ms, Natural = 55 ms, Rápida = 22 ms e Turbo = 4 ms |
| Ritmo humano | Varia o intervalo e faz pausas maiores depois de pontuação e quebras de linha |
| Simular erros de digitação | Às vezes digita uma tecla vizinha e corrige com Backspace |
| Contagem antes de começar / ao continuar | Segundos para posicionar o cursor |
| Shift+Enter nas quebras de linha | Para chats em que Enter envia a mensagem |
| Ignorar indentação | Não digita espaços e tabs do início das linhas |
| Modo compatibilidade | Simula teclas físicas em vez de eventos Unicode |
| Failsafe no canto da tela | Liga ou desliga a pausa pelo canto superior esquerdo |
| Avisos sonoros | Som ao concluir e quando a digitação pausar sozinha |
| Tema | Sistema, Claro ou Escuro |

## Dicas por programa de destino

| Destino | Recomendações |
| --- | --- |
| **Área de Trabalho Remota (RDP), AnyDesk, VNC** | Ative o *Modo compatibilidade*. Prefira as velocidades *Natural* ou *Lenta*, porque conexões lentas podem perder teclas |
| **VirtualBox, Hyper-V, VMware** | *Modo compatibilidade* e velocidade *Natural*. Clique dentro da VM durante a contagem |
| **Consoles KVM/IPMI e BIOS** | *Modo compatibilidade* e velocidade *Lenta*. Alguns consoles aceitam só caracteres ASCII |
| **WhatsApp, Teams, Slack, Discord** | Ative *Shift+Enter nas quebras de linha* |
| **VS Code e outras IDEs** | Ative *Ignorar indentação*. Desative o fechamento automático de parênteses e aspas, se houver duplicação |
| **Terminal, PowerShell, prompts de senha** | Funciona normalmente. Lembre que cada quebra de linha envia um Enter |
| **Gravação de tutoriais** | *Ritmo humano* ligado, velocidade *Natural* e, se quiser, *Simular erros* |

## Solução de problemas

**Nada é digitado no destino.**
- Ative o *Modo compatibilidade*.
- Se o programa de destino foi aberto **como administrador**, abra o Digita Fácil também
  como administrador. O Windows bloqueia o envio de teclas de um programa comum para um
  programa elevado.

**Aparecem caracteres errados ou trocados.** Desative o *Modo compatibilidade*, que
depende do layout de teclado. O modo padrão envia caracteres Unicode e não depende do
layout.

**Algumas teclas se perdem em conexões remotas.** Diminua a velocidade.

**O F7, F8 ou F9 não funciona.** Outro programa registrou a mesma tecla. O app avisa
quando isso acontece. Use os botões do player.

**O antivírus bloqueou o executável.** Veja
[a pergunta frequente](../README.md#o-windows-ou-o-antivírus-alertou-sobre-o-arquivo-é-seguro)
ou rode pelo código-fonte.

## Onde ficam os dados

Tudo fica no seu computador, em `%APPDATA%\DigitaFacil`:

| Arquivo | Conteúdo |
| --- | --- |
| `config.json` | Preferências, rascunho e histórico de textos |
| `digita_facil.log` | Registro de eventos e erros, útil para relatar bugs |

Para voltar ao estado inicial, feche o app e apague a pasta.
