---
name: systematic-debugging
description: Protocolo de depuração em 4 etapas (Reproduzir, Isolar causa raiz, Corrigir na origem, Validar) para falhas, bugs e testes quebrados. Não usar para criação de features novas do zero ou refatorações estéticas sem defeito.
---

# Protocolo de Depuração Sistemática

Proibido aplicar alterações especulativas em loop. Siga esta ordem estrita:

1. **Reproduzir:** Execute o comando ou teste que falha e registre a mensagem de erro exata e o stack trace.
2. **Isolar a causa raiz:** Leia apenas os trechos relevantes indicados pelo erro, inspecione entradas/estado e formule uma hipótese testável antes de editar.
3. **Corrigir na origem:** Aplique, no ponto que origina a falha, a correção que a evidência sustenta, qualquer que seja o tamanho dela (evite mascarar sintomas com `try/except` genérico ou sleeps).
4. **Validar:** Reexecute o caso que falhou e os testes relacionados; se falhar novamente, pare, reavalie a hipótese e repita a partir da etapa 2.
