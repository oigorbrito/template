## Resumo

<!-- Explique o problema, por que ele importa e a solução proposta. -->

Closes #

## Escopo

- Incluído:
- Não incluído:

## Evidência de verificação

Informe só verificações executadas no commit mais recente deste PR (`PASS`, `GAP`, `UNKNOWN_EXTERNAL`, `NOT_APPLICABLE`).

| Verificação | Comando / evidência | Resultado | Observações |
|---|---|---|---|
| Verificador e testes do projeto | `python scripts/harness.py --run-tests` | | |
| Testes do template | `python -m unittest discover -s scripts/tests -v` | | |
| Validação em uso real | Ambiente, passos e resultado, ou "não validado em uso real" | | |

## Impacto em maturidade e lançamento

- [ ] Nenhum gatilho de estado do projeto, maturidade ou lançamento mudou.
- [ ] Mudaram fatos sobre lançamento, mantenedores, usuários ou alvo OSPS (verificador executado de novo e revisado).
- [ ] Documentação atualizada onde necessário (`docs/ARCHITECTURE.md`, `docs/TESTING.md`, `docs/RELEASE.md`).
- [ ] Nenhuma credencial, token ou artefato gerado sem intenção foi incluído.
