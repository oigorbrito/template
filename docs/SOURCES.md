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

Usado para: avaliação automática e recorrente da saúde de segurança do repositório. É opcional; use o workflow oficial. Ele não substitui o verificador: na versão 5.7.0, a própria OpenSSF informa cobertura completa de 4 dos 24 requisitos de nível 1 da OSPS.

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

## Boas práticas do AGENTS.md

- https://owasp.org/Top10/2025/0x00_2025-Introduction/ — entradas, acesso, segredos, dependências e erros. Reúne dados de mais de 2,8 milhões de aplicações; mostra riscos frequentes, não o efeito de cada recomendação.
- https://www.usenix.org/conference/usenixsecurity25/presentation/spracklen — dependências. Em 576 mil amostras de código de 16 modelos, pelo menos 5,2% dos pacotes sugeridos por modelos comerciais e 21,7% dos sugeridos por modelos abertos não existiam.
- https://www.usenix.org/conference/osdi14/technical-sessions/presentation/yuan — erros. Em 198 falhas de cinco sistemas distribuídos, testes simples do tratamento de erros teriam evitado a maioria das falhas catastróficas.
- https://dora.dev/research/2017/2017-state-of-devops-report.pdf — modularidade. Arquitetura e equipes com baixo acoplamento foram o maior fator para a entrega contínua. É uma associação obtida por questionário.
- https://www.cs.drexel.edu/~yc349/papers/2016/icse2016-DL.pdf — modularidade. Em 41 projetos, os mais desacoplados tiveram sinais melhores de manutenção no histórico. É correlação, não causa.
- https://arxiv.org/abs/2007.12520 — complexidade. Com cerca de 24 mil avaliações de 427 trechos, a complexidade cognitiva acompanhou o tempo e a percepção de dificuldade, mas não de forma consistente os acertos.
- https://irinsubria.uninsubria.it/bitstream/11383/2144151/1/OSF_preprint.pdf — complexidade. A mesma métrica não foi melhor que contar linhas de código. Por isso não há limite numérico no `AGENTS.md`.
- https://ece.uwaterloo.ca/~wshang/soen691/current/papers/pldi118-jin.pdf — desempenho. Em 109 defeitos de desempenho, cerca de dois terços vieram de suposições erradas sobre o uso ou sobre uma API.
- https://genai.owasp.org/llmrisk/llm062025-excessive-agency/ — ações de risco. Recomenda permissões mínimas e aprovação humana para ações de alto impacto. É orientação de especialistas.
- https://genai.owasp.org/llmrisk/llm01-prompt-injection/ — conteúdo externo. Recomenda separar e identificar conteúdo não confiável. É orientação de especialistas.

A seleção e a redação são escolhas deste template. Nenhuma fonte mediu o efeito destas frases em um agente.

## Tamanho do AGENTS.md

- https://arxiv.org/html/2602.11988 — resumos do repositório não ajudaram os agentes, e arquivos de contexto aumentaram o custo em até cerca de 20%. As instruções foram seguidas.
- https://arxiv.org/abs/2507.11538 — os modelos seguem menos instruções conforme a quantidade cresce, e favorecem as primeiras.
- https://code.claude.com/docs/en/memory — recomenda menos de 200 linhas e instruções concretas.

Usadas para: manter as boas práticas em dez itens curtos e deixar as explicações aqui.

## GitHub

- https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository
- https://docs.github.com/en/copilot/reference/custom-instructions-support

Usado para: funcionamento de repositórios template e locais reconhecidos para instruções do Copilot e de agentes.

- https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository
- https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference

Usado também para: relato privado de vulnerabilidades e configuração do Dependabot.

## Ferramentas de agentes

- https://code.claude.com/docs/en/permissions

Usada para: como impedir que o Claude Code leia segredos. Ele ignora um arquivo `.claudeignore`. O `.claude/settings.json` bloqueia só arquivos que costumam guardar segredos: bloquear pastas como `build/` também impediria editar código em uma pasta com esse nome. O bloqueio vale para as ferramentas de arquivo do Claude Code e não é uma barreira contra qualquer programa.

## Skills

- https://arxiv.org/html/2602.12670
- https://bartlomiejkrupa.dev/articles/does-superpowers-beat-no-plugin/

Usadas para: não trazer skills. O SkillsBench mediu +4,5 pontos em engenharia de software, o menor ganho entre as áreas, e nenhum ganho médio em skills escritas pelo próprio modelo. Em 192 execuções com tarefas pequenas, o pacote superpowers só teve um ganho claro. As skills que o template trazia nunca foram medidas.

## zizmor

- https://docs.zizmor.sh/
- https://arxiv.org/html/2601.14455

Usado para: análise de segurança dos workflows no CI, no lugar das regras próprias do verificador. Em uma comparação feita em 2026-12-30 com três injeções plantadas, o verificador aprovou uma delas por engano e o zizmor apontou as três. O estudo compara nove analisadores: o zizmor tem a cobertura mais ampla, mas mistura achados de baixa confiança, por isso só a gravidade alta bloqueia.

## Copier

- https://copier.readthedocs.io/

Usado para: criar um projeto nos dois idiomas e levar as correções do template aos projetos já criados, no lugar de um script de configuração próprio. O Cookiecutter é mais usado, mas não tem um comando próprio de atualização. O botão *Use this template* do GitHub também não atualiza.

## pre-commit

- https://pre-commit.com/

Usado para: buscar segredos antes do commit, no lugar de um instalador de hooks próprio.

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
- a seleção e a redação das boas práticas do `AGENTS.md`
- o perfil de agente `evidence-reviewer`

Esses adaptadores não podem ser citados como se a OpenSSF, o NIST, a DORA ou o GitHub tivessem ditado seus nomes ou formatos exatos.
