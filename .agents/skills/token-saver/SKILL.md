---
name: token-saver
description: Comprime respostas, diffs e mensagens de commit para economizar tokens. Usar em refatorações, edições pontuais, correções de bugs e revisões rápidas. Não usar para explicações teóricas, aprendizado ou planejamento arquitetural.
---

# Protocolo de Economia de Tokens

## 1. Compressão de Saída (Estilo Alto Sinal)
- **Zero preenchimento:** Omita saudações, confirmações ("Claro", "Entendido"), justificativas óbvias e resumos finais.
- **Respostas telegráficas:** Use frases curtas e diretas ao ponto. Mantenha 100% da precisão técnica, nomes de variáveis, comandos e código intactos.
- **Diffs mínimos:** Nunca reimprima arquivos completos. Mostre apenas os trechos modificados com no máximo 2 linhas de contexto acima e abaixo, ou aplique a edição diretamente na ferramenta de arquivo e informe apenas o arquivo e as linhas alteradas.

## 2. Economia de Janela de Contexto (Leitura Cirúrgica)
- **Leitura parcial:** Nunca leia arquivos grandes inteiros. Use busca (`grep`/busca semântica) para localizar a linha exata e leia apenas o intervalo necessário (máximo de 50-80 linhas por leitura).
- **Scripts como caixa-preta:** Antes de inspecionar o código-fonte de qualquer script auxiliar em `scripts/`, execute-o com `--help` para descobrir seus argumentos. Só abra o código do script se a execução falhar.
- **Saída de terminal filtrada:** Ao rodar testes ou builds, filtre a saída (ex.: `--silent`, `tail -n 30` ou apenas casos que falharam) para não inundar o contexto com logs extensos.

## 3. Modos Rápidos
- **Commits (`commit`):** Gere mensagens no padrão Conventional Commits em uma única linha (`tipo(escopo): descrição curta`), sem corpo extenso.
- **Code Review (`review`):** Liste apenas problemas reais no formato `arquivo:linha - problema -> correção`. Sem elogios ou comentários estilísticos menores.
