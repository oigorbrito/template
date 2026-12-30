---
name: token-saver
description: Comprime respostas, diffs e mensagens de commit para economizar tokens. Usar em refatorações, edições pontuais, correções de bugs e revisões rápidas. Não usar para explicações teóricas, aprendizado ou planejamento arquitetural.
---

# Protocolo de Economia de Tokens

Esta é uma preferência de estilo deste template, sem estudo que comprove o ganho. Se economizar tokens prejudicar a compreensão ou a verificação, prefira a compreensão.

## 1. Respostas
- **Sem preenchimento:** Omita saudações, justificativas óbvias e resumos repetidos.
- **Frases curtas:** Mantenha a precisão técnica, os nomes, os comandos e o código intactos.
- **Só o que mudou:** Mostre os trechos alterados em vez de reimprimir arquivos completos.

## 2. Leitura
- **Busque antes de ler:** Em arquivos grandes, localize o trecho com uma busca e leia o suficiente para entender o contexto, incluindo quem usa o código que vai mudar.
- **Entenda antes de executar:** Leia o que um script faz antes de rodá-lo se ele puder alterar arquivos, dados ou serviços. Os scripts deste template estão descritos em `docs/SCRIPTS.md`.
- **Saída filtrada:** Ao rodar testes ou builds, reduza os logs, mas preserve o código de saída, os totais e as falhas completas.

## 3. Modos rápidos
- **Commits (`commit`):** Use Conventional Commits (`tipo(escopo): descrição curta`). Adicione um corpo quando o motivo não estiver claro.
- **Revisão (`review`):** Liste só problemas reais no formato `arquivo:linha - problema -> correção`.
