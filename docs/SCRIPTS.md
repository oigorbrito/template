# Referência dos scripts

Rode os comandos na raiz do repositório. Todos precisam só do Python 3.11 ou mais novo e do Git, e nenhum acessa a internet, exceto se os comandos de teste do seu projeto fizerem isso. Um erro de digitação em uma opção termina com o código 2.

## harness.py

Verifica o repositório e imprime um relatório. Não altera nenhum arquivo.

```bash
python scripts/harness.py
```

- `--run-tests`: roda antes os comandos de `verify_commands`; uma falha sempre termina com o código 1.
- `--strict`: termina com o código 1 quando houver algum `GAP`. O mesmo acontece se `enforce_local_gaps` for `true`.

Entrada: `policy/project-state.json`, descrito em `policy/project-state.schema.json`, e os arquivos do repositório.

Saída: uma linha por resultado, com o rótulo, o código do requisito e a explicação. Depois vêm os totais `LOCAL_GAPS`, `NOT_VERIFIED_LOCALLY` e `MATURITY_REASSESSMENT_SIGNALS`. O significado dos rótulos está em `AGENTS.md`.

Códigos de saída:

- `0`: o relatório foi gerado. Pode haver `GAP`, porque o padrão é só informar.
- `1`: um teste do projeto falhou, ou há `GAP` no modo que os exige.
- `2`: `policy/project-state.json` está ausente ou não segue o esquema: campo desconhecido, ausente ou de tipo errado. A mensagem diz qual.

## bootstrap.py

Configura um projeto recém-criado: idioma, nome, descrição e licença. Depois roda o `harness.py`, mostra um resumo do resultado e lista os próximos passos, com a configuração de nome e e-mail do Git se ela faltar e a proteção da branch principal no GitHub. Pergunta o que não for informado nas opções.

```bash
python scripts/bootstrap.py
```

- `--name`: nome do projeto; a pergunta sugere o nome do repositório no GitHub ou, sem ele, o da pasta.
- `--description`: descrição curta. Se ficar vazia, o `README.md` mantém o aviso `STATUS: UNDEFINED`.
- `--author`: nome usado na licença MIT; o padrão é o `user.name` do Git ou, sem ele, o dono do repositório no GitHub.
- `--spdx`: licença, como `MIT` (padrão) ou `Apache-2.0`. Veja `LICENSE-SELECT.md`.
- `--lang`: `pt-BR` (padrão) ou `en`.

Altera `README.md`, `LICENSE`, `policy/project-state.json` e os documentos traduzidos, e apaga `template-i18n/`. Uma licença ou um documento que você já mudou não é sobrescrito. Ao rodar de novo, o título e a descrição que já estão no `README.md` também ficam como estão, e o script avisa.

Código de saída: o do `harness.py`. Se ele falhar, o relatório completo aparece no lugar do resumo.

## install-hooks.py

Instala, na pasta de hooks do repositório (`.git/hooks`), um hook `pre-push` que roda `harness.py --strict` antes de cada push e o impede se houver algum `GAP`. Ele não roda os testes do projeto; o CI faz isso. Para enviar mesmo assim em um caso justificado, use `git push --no-verify`. Quem instalou o hook antes desta versão precisa instalar de novo. Um hook `pre-push` que já exista é guardado como `pre-push.backup` e deixa de rodar. O script não tem opções.

```bash
python scripts/install-hooks.py
```

Códigos de saída: `0` se instalou; `1` se a pasta não for a raiz de um repositório Git ou se `core.hooksPath` apontar para outra pasta. Nesse caso nada é gravado, porque ela pode servir a outros repositórios, e o script mostra o comando a adicionar lá. Para desinstalar, apague `.git/hooks/pre-push`.

## language.py

Serve só para manter as traduções do próprio template. Em um projeto já configurado, não há o que conferir.

```bash
python scripts/language.py --check
```

- `--check`: lista os documentos alterados desde a última confirmação e termina com o código 1 se houver algum.
- `--record`: confirma que os dois idiomas dizem a mesma coisa e atualiza `template-i18n/manifest.json`.
