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

## language.py

Serve só para manter as traduções do próprio template. Em um projeto já configurado, não há o que conferir.

```bash
python scripts/language.py --check
```

- `--check`: lista os documentos alterados desde a última confirmação e termina com o código 1 se houver algum.
- `--record`: confirma que os dois idiomas dizem a mesma coisa e atualiza `template-i18n/manifest.json`.
