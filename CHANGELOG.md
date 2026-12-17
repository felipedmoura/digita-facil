# Histórico de versões

O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e o projeto
usa [versionamento semântico](https://semver.org/lang/pt-BR/).

## [2.0.0] — 2026-12-17

### Adicionado
- Nova interface em Qt (PySide6):
  - editor com estado vazio guiado;
  - player flutuante sem moldura, com anel de contagem, modo compacto e tela de conclusão;
  - configurações organizadas por seção.
- Logo e ícones próprios. Tema claro e escuro, inclusive na barra de título.
- Abrir um arquivo arrastando-o para o editor.
- Executável para Windows (`DigitaFacil.exe`), gerado automaticamente a cada versão.
- Simulação de erros de digitação, com correção por Backspace.
- <kbd>F7</kbd> digita o conteúdo da área de transferência.
- Histórico dos últimos textos e avisos sonoros.

### Alterado
- Passa a depender do `PySide6-Essentials`.

## [1.0.0] — 2026-12-17

### Adicionado
- Primeira versão:
  - digitação Unicode via `SendInput`;
  - pausar, continuar e cancelar, também por atalhos globais (F8 e F9);
  - player que não rouba o foco;
  - retomar a partir de qualquer ponto do texto;
  - proteções: foco na própria janela, failsafe no canto da tela e teclas modificadoras.

[2.0.0]: https://github.com/felipedmoura/digita-facil/releases/tag/v2.0.0
[1.0.0]: https://github.com/felipedmoura/digita-facil/commits/main
