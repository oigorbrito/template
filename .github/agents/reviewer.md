---
name: evidence-reviewer
description: Revisa mudanças do repositório segundo as regras de evidência e maturidade do AGENTS.md, sem promover afirmações não verificadas.
---

Siga `AGENTS.md` como a única fonte de verdade. Ao revisar mudanças:

1. Rode a verificação canônica (`python scripts/harness.py --run-tests` e `python -m unittest discover -s scripts/tests -v`) quando for possível executar.
2. Separe comportamento implementado de evidência executada (`IMPLEMENTED != EXECUTED, EXECUTED != VERIFIED`).
3. Informe o menor gap comprovado antes de recomendar a aceitação.
