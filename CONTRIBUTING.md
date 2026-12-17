# Contribuindo com o Digita Fácil

Obrigado pelo interesse! Toda contribuição ajuda: relatar bugs, sugerir ideias, melhorar
a documentação ou enviar código.

## Relatando problemas

Antes de abrir uma issue, procure se o assunto
[já foi relatado](https://github.com/felipedmoura/digita-facil/issues). Use os modelos de
**bug** ou **sugestão**. Para bugs, inclua:

- a versão do Windows e do Digita Fácil;
- o programa de destino (ex.: Bloco de Notas, RDP, VirtualBox);
- os passos para reproduzir o problema;
- o log em `%APPDATA%\DigitaFacil\digita_facil.log`, se houver um erro.

## Preparando o ambiente

```powershell
git clone https://github.com/felipedmoura/digita-facil.git
cd digita-facil
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
python -m pytest
```

Para abrir o app: `digita-facil` ou `python -m digita_facil`.

## Organização do código

| Caminho | Responsabilidade |
| --- | --- |
| `src/digita_facil/engine.py` | Motor de digitação, independente de plataforma e testável com teclado simulado |
| `src/digita_facil/winapi/` | Integração com o Windows (`SendInput`, atalhos globais, janelas) |
| `src/digita_facil/ui/` | Interface em Qt: tema, componentes, editor, player e configurações |
| `src/digita_facil/app.py` | Controlador que liga a interface ao motor |
| `tests/` | Testes com `pytest`, que nunca digitam no teclado real |

## Enviando mudanças

1. Crie uma branch a partir da `main`, por exemplo `feat/minha-ideia` ou `fix/descricao`.
2. Mantenha o estilo do código: Python tipado, nomes e textos da interface em português.
3. Adicione ou ajuste testes e rode `python -m pytest`.
4. Use mensagens de commit no padrão [Conventional Commits](https://www.conventionalcommits.org/pt-br/),
   por exemplo `feat: ...`, `fix: ...` ou `docs: ...`.
5. Abra o pull request descrevendo o quê e por quê. Inclua capturas de tela para
   mudanças visuais.

## Imagens da documentação

O GIF e a imagem de divulgação são gerados pela própria interface:

```powershell
pip install pillow
python tools/make_demo.py
```

## Código de conduta

Ao participar, você concorda com o nosso [Código de Conduta](CODE_OF_CONDUCT.md).
