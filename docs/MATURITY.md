# Modelo de maturidade e aplicabilidade

## Baseline normativa

Este repositório usa a **OpenSSF OSPS Baseline v2026.08.28** como referência normativa de maturidade.

A OSPS define:

- Nível 1: qualquer projeto, com ou sem código, com qualquer número de mantenedores ou usuários.
- Nível 2: projeto de código com pelo menos dois mantenedores e um número pequeno de usuários constantes.
- Nível 3: projeto de código com um número grande de usuários constantes.

O verificador não inventa um limite numérico para "número grande de usuários". Por isso, a promoção exige evidência humana explícita em `policy/project-state.json`.

## O estágio do produto não é normativo

`exploration`, `prototype`, `MVP`, `mature-MVP` e `production` podem ser rótulos úteis de produto, mas não são níveis de maturidade OSPS. Sozinhos, eles nunca atendem a um controle da OSPS.

## Gatilhos observáveis

O verificador reconhece estes gatilhos observáveis:

1. **Primeiro lançamento observado** — `release.made=true` no arquivo de estado ou pelo menos uma tag no Git. Se a cópia local puder estar sem as tags (clone parcial), o resultado é `UNKNOWN_EXTERNAL`.
2. **Número de mantenedores mudou** — usado para sugerir reavaliação, não promoção automática.
3. **Nível alvo da OSPS mudou** — ativa os controles correspondentes que podem ser verificados localmente.
4. **Projeto disponível para outras pessoas** — um lançamento, ou `production_deployed=true` no arquivo de estado (use quando o projeto ficar disponível online). Só então uma licença ausente ou provisória vira `GAP`. Esta é uma escolha local para projetos usados só na máquina de quem os criou: a própria OSPS espera uma licença em qualquer projeto de código aberto ativo, então adicione uma antes disso se o repositório for público.
5. **Implementação do projeto presente** — arquivos de código em qualquer pasta, reconhecidos pela extensão. Se só houver arquivos que o verificador não sabe classificar, o resultado é `UNKNOWN_EXTERNAL`. Os testes do projeto precisam existir e estar declarados em `verify_commands`; o resultado só é `PASS` quando eles rodam e passam.

## Regra de transição de estado

Uma transição nunca significa "todos os requisitos foram atendidos". Ela significa que **novos requisitos podem passar a valer**.

Exemplo:

```text
primeiro lançamento observado
        ↓
controles condicionados a lançamento passam a valer
        ↓
o verificador confere a evidência local disponível
        ↓
PASS / GAP / UNKNOWN_EXTERNAL
```

## Verificações externas

Alguns requisitos não podem ser provados só com arquivos, como MFA, aplicação das regras do repositório, proteção contra exclusão de branch, permissões de colaboradores e algumas configurações de CI e segurança da plataforma. O verificador deve informá-los como `UNKNOWN_EXTERNAL`, a menos que sejam consultados por uma API oficial da plataforma.

## Cobertura do nível 1

O verificador informa cada um dos 24 requisitos de nível 1 da OSPS Baseline v2026.08.28, qualquer que seja o nível alvo. Um requisito que ele não consegue provar na execução atual aparece como `UNKNOWN_EXTERNAL` e é contado em `NOT_VERIFIED_LOCALLY`. Portanto, `LOCAL_GAPS=0` significa que nenhuma verificação local falhou, não que o projeto atende ao nível 1.

Várias verificações locais são heurísticas (injeção em scripts de workflow, gatilhos com privilégios, nomes de arquivos que guardam segredos, arquivos compilados, texto da licença). O `PASS` delas significa que nenhum padrão conhecido de problema foi encontrado. Os níveis 2 e 3 são cobertos só em parte.

## Regra de reavaliação

Quando os fatos do projeto não corresponderem mais à maturidade alvo registrada, informe `MATURITY_REASSESSMENT_REQUIRED`. Nunca promova nem rebaixe a maturidade em silêncio.
