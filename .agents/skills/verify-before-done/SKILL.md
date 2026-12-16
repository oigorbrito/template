---
name: verify-before-done
description: Obriga executar lint, typecheck e testes afetados após a última edição antes de encerrar qualquer tarefa de código. Não usar para perguntas puramente teóricas ou auditorias somente leitura sem alterações.
---

# Protocolo de Verificação Obrigatória

1. **Identifique os checks do projeto:** Verifique `Makefile`, `package.json`, `pyproject.toml` ou CI para localizar os comandos reais de lint, typecheck e testes.
2. **Execute após a última edição:** Rode os checks relevantes (nunca reutilize resultados anteriores à última alteração).
3. **Corrija antes de responder:** Se qualquer check falhar, corrija a causa e reexecute até passar.
4. **Reporte apenas evidência observada:** Informe exatamente os comandos executados, escopo e contagem real de sucesso/falha. Se algum check não existir ou não puder rodar, declare explicitamente como não verificado.
