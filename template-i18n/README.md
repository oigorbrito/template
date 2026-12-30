# Traduções do template / Template translations

**Português.** Os documentos em português ficam no local definitivo e os documentos em inglês ficam em `en/`, com os mesmos caminhos. O Copier grava no projeto só o idioma escolhido: ao lado de cada documento há um arquivo `.jinja` de uma linha que escolhe a versão, e um documento novo precisa do seu. O `README.md.jinja` é o README dos projetos criados e contém os dois idiomas. Ao mudar um documento em um idioma, mude também no outro e depois rode:

```bash
python scripts/language.py --record
```

O CI falha enquanto um documento tiver mudado sem essa confirmação. Ele compara também a quantidade de títulos, os blocos de comando e os endereços, mas não consegue julgar se o sentido é o mesmo: isso depende de quem revisa. As mensagens dos scripts são escritas em inglês no código e traduzidas em `scripts/messages.pt-BR.json`; o CI falha se faltar uma tradução.

**English.** Portuguese documents are in their final location and English documents are in `en/`, under the same paths. Copier writes only the chosen language in the project: next to each document there is a one-line `.jinja` file that picks the version, and a new document needs its own. `README.md.jinja` is the README of the projects created and contains both languages. When you change a document in one language, change the other too and then run the command above. CI fails while a document has changed without that confirmation. It also compares the number of headings, the command blocks, and the addresses, but it cannot judge whether the meaning is the same: that is up to the reviewer. Script messages are written in English in the code and translated in `scripts/messages.pt-BR.json`; CI fails if a translation is missing.
