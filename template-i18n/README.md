# Traduções do template / Template translations

**Português.** Os documentos em português ficam no local definitivo e os documentos em inglês ficam em `en/`, com os mesmos caminhos. O `scripts/bootstrap.py` deixa só o idioma escolhido e apaga esta pasta. Ao mudar um documento em um idioma, mude também no outro e depois rode:

```bash
python scripts/language.py --record
```

O CI falha enquanto um documento tiver mudado sem essa confirmação. Ele compara também a quantidade de títulos, os blocos de comando e os endereços, mas não consegue julgar se o sentido é o mesmo: isso depende de quem revisa. As mensagens dos scripts são escritas em inglês no código e traduzidas em `scripts/messages.pt-BR.json`; o CI falha se faltar uma tradução.

**English.** Portuguese documents are in their final location and English documents are in `en/`, under the same paths. `scripts/bootstrap.py` keeps only the chosen language and deletes this folder. When you change a document in one language, change the other too and then run the command above. CI fails while a document has changed without that confirmation. It also compares the number of headings, the command blocks, and the addresses, but it cannot judge whether the meaning is the same: that is up to the reviewer. Script messages are written in English in the code and translated in `scripts/messages.pt-BR.json`; CI fails if a translation is missing.
