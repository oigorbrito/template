---
name: handoff
description: Gera resumo estruturado e enxuto do estado atual para trocar de sessão ou compactar contexto sem perda de decisões. Não usar para tarefas curtas concluídas na mesma sessão.
---

# Protocolo de Handoff de Sessão

Produza um bloco compacto apenas com fatos observados na sessão:

```markdown
## Handoff
- **Objetivo:** <meta atual em 1 frase>
- **Concluído:** <itens verificados com comando/resultado>
- **Arquivos alterados:** <caminhos exatos>
- **Decisões e restrições:** <escolhas técnicas tomadas e por quê>
- **Pendências / Bloqueios:** <o que falta ou falhou>
- **Próximo passo exato:** <comando ou arquivo/linha para retomar imediatamente>
```

Não inclua histórico conversacional nem suposições não verificadas.
