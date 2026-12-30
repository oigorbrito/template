# Fontes externas

Este template separa de propósito os **requisitos das fontes** dos **adaptadores do repositório**.

## OpenSSF OSPS Baseline

- Baseline usada hoje por este template: v2026.08.28
- https://baseline.openssf.org/versions/2026-08-28
- https://baseline.openssf.org/

Usada para: níveis de maturidade; orientação de contribuição; local da licença; transparência de dependências; testes automatizados; documentação condicionada a lançamento; controles de SBOM/SCA/SAST; e diferenças entre os níveis.

## OpenSSF Scorecard

- https://github.com/ossf/scorecard
- https://github.com/ossf/scorecard-action

Usado para: avaliação automática e recorrente da saúde de segurança do repositório. O workflow fornecido é um exemplo e precisa ser fixado e configurado antes de ser ativado.

## NIST SSDF

- https://csrc.nist.gov/projects/ssdf

Usado para: práticas de desenvolvimento seguro organizadas em preparar a organização, proteger o software, produzir software bem protegido e responder a vulnerabilidades. Este template não afirma conformidade com o NIST.

## DORA

- https://dora.dev/capabilities/version-control/
- https://dora.dev/capabilities/continuous-integration/
- https://dora.dev/capabilities/continuous-delivery/

Usada para: base empírica para controle de versão abrangente, feedback automatizado de build e testes, CI, testes contínuos e versionamento de automações, configurações e artefatos de IA.

## Engenharia de software baseada em evidências

- https://cms.simula.no/sites/default/files/publications/Dyba.2005.1.pdf
- https://swehb.nasa.gov/display/SWEHBVB/SWE-029+-+Validation+Planning

Usada para: as regras de decisão e de níveis de evidência do `AGENTS.md`. Dybå, Kitchenham e Jørgensen (2005) descrevem cinco passos: formular a pergunta, buscar evidência, avaliá-la criticamente, decidir com a experiência prática e medir o resultado. O manual da NASA trata a validação como mostrar que o produto atende ao uso pretendido no ambiente de operação. O texto das regras é uma escolha deste template; nenhum desses materiais testou essa redação.

## GitHub

- https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository
- https://docs.github.com/en/copilot/reference/custom-instructions-support

Usado para: funcionamento de repositórios template e locais reconhecidos para instruções do Copilot e de agentes.

- https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository
- https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference

Usado também para: relato privado de vulnerabilidades e configuração do Dependabot.

## Ferramentas de agentes

- https://code.claude.com/docs/en/permissions
- https://code.claude.com/docs/en/skills
- https://learn.chatgpt.com/docs/build-skills
- https://geminicli.com/docs/cli/skills/

Usadas para: onde cada ferramenta procura skills e como impedir que o Claude Code leia segredos. Codex e Gemini CLI leem `.agents/skills/`; o Claude Code lê `.claude/skills/` e ignora um arquivo `.claudeignore`. O `.claude/settings.json` bloqueia só arquivos que costumam guardar segredos: bloquear pastas como `build/` também impediria editar código em uma pasta com esse nome. O bloqueio vale para as ferramentas de arquivo do Claude Code e não é uma barreira contra qualquer programa.

## Gitleaks

- https://github.com/gitleaks/gitleaks

Usado para: busca de segredos no CI. O Betterleaks, anunciado pelo autor do Gitleaks como sucessor, foi comparado em 2026-12-30: os dois encontraram o mesmo número de segredos plantados (5), mas o Betterleaks também apontou uma senha de exemplo no histórico deste template. Ele aceita arquivos de configuração do Gitleaks, então trocar depois custa pouco.

## Ruff

- https://docs.astral.sh/ruff/rules/

Usado para: linter e análise estática de segurança dos scripts do template. O Bandit foi comparado em 2026-12-30: ele não apontou nenhum item de severidade média ou alta nos scripts, e o Ruff reúne o linter e as regras equivalentes em uma só ferramenta.

## Código duplicado

- https://arxiv.org/pdf/1701.05472 (Juergens et al., "Do Code Clones Matter?", ICSE 2009): em cinco sistemas, cerca de metade dos grupos de clones era inconsistente, e cerca de 15% dos grupos inconsistentes continham uma falha confirmada.
- https://doi.org/10.1007/s10664-008-9076-6 (Kapser e Godfrey, 2008): a duplicação pode ser uma opção de projeto razoável ou benéfica.
- https://github.com/kucherenko/jscpd

Usado para: informar código duplicado sem bloquear um merge.

## Adaptadores deste repositório (não são requisitos externos)

Os itens abaixo são escolhas de implementação feitas só para colocar em prática o material externo:

- `policy/project-state.json`
- `scripts/harness.py`
- rótulos de resultado `PASS`, `GAP`, `UNKNOWN_EXTERNAL`, `NOT_APPLICABLE`
- `MATURITY_REASSESSMENT_REQUIRED`
- exigir licença só no primeiro lançamento ou quando `production_deployed` for true
- usar `AGENTS.md` para instruir agentes a rodar o verificador
- português como idioma principal e inglês como opção
- `verify_commands` e a exigência de executar os testes do projeto para obter `PASS`
- as regras de decisão e os três níveis de evidência do `AGENTS.md`
- o perfil de agente `evidence-reviewer`

Esses adaptadores não podem ser citados como se a OpenSSF, o NIST, a DORA ou o GitHub tivessem ditado seus nomes ou formatos exatos.
