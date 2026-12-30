# External Sources

This template intentionally separates **source requirements** from **repository adapters**.

## OpenSSF OSPS Baseline

- Baseline currently used by this template: v2026.08.28
- https://baseline.openssf.org/versions/2026-08-28
- https://baseline.openssf.org/

Used for: maturity levels; contribution guidance; license location; dependency transparency; automated testing; release-conditioned documentation; SBOM/SCA/SAST controls; and level distinctions.

## OpenSSF Scorecard

- https://github.com/ossf/scorecard
- https://github.com/ossf/scorecard-action

Used for: recurring automated evaluation of repository security health. It is optional; use the official workflow. It does not replace the harness: in version 5.7.0, OpenSSF itself reports full coverage of 4 of the 24 OSPS Level 1 requirements.

## NIST SSDF

- https://csrc.nist.gov/projects/ssdf

Used for: secure software development practices organized around preparing the organization, protecting software, producing well-secured software, and responding to vulnerabilities. This template does not claim NIST compliance.

## DORA

- https://dora.dev/capabilities/version-control/
- https://dora.dev/capabilities/continuous-integration/
- https://dora.dev/capabilities/continuous-delivery/

Used for: empirical support for comprehensive version control, automated build/test feedback, CI, continuous testing, and versioning of automation/configuration/AI artifacts.

## Evidence-based software engineering

- https://cms.simula.no/sites/default/files/publications/Dyba.2005.1.pdf
- https://swehb.nasa.gov/display/SWEHBVB/SWE-029+-+Validation+Planning

Used for: the decision and evidence-level rules in `AGENTS.md`. Dybå, Kitchenham, and Jørgensen (2005) describe five steps: ask the question, search for evidence, appraise it critically, decide together with practical experience, and evaluate the result. The NASA handbook treats validation as showing that the product satisfies its intended use in the operational environment. The wording of the rules is a choice of this template; none of these materials tested it.

## Good practices in AGENTS.md

- https://owasp.org/Top10/2025/0x00_2025-Introduction/ — input, access, secrets, dependencies, and errors. It gathers data from more than 2.8 million applications; it shows frequent risks, not the effect of each recommendation.
- https://www.usenix.org/conference/usenixsecurity25/presentation/spracklen — dependencies. In 576 thousand code samples from 16 models, at least 5.2% of the packages suggested by commercial models and 21.7% of those suggested by open models did not exist.
- https://www.usenix.org/conference/osdi14/technical-sessions/presentation/yuan — errors. In 198 failures of five distributed systems, simple tests of error handling would have prevented most of the catastrophic failures.
- https://dora.dev/research/2017/2017-state-of-devops-report.pdf — modularity. Loosely coupled architecture and teams were the largest contributor to continuous delivery. This is an association found by survey.
- https://www.cs.drexel.edu/~yc349/papers/2016/icse2016-DL.pdf — modularity. In 41 projects, the more decoupled ones had better maintenance signals in their history. This is correlation, not cause.
- https://arxiv.org/abs/2007.12520 — complexity. With about 24 thousand evaluations of 427 snippets, cognitive complexity followed the time and the perceived difficulty, but not consistently the correct answers.
- https://irinsubria.uninsubria.it/bitstream/11383/2144151/1/OSF_preprint.pdf — complexity. The same metric was not better than counting lines of code. That is why `AGENTS.md` has no numeric limit.
- https://ece.uwaterloo.ca/~wshang/soen691/current/papers/pldi118-jin.pdf — performance. In 109 performance bugs, about two thirds came from wrong assumptions about the workload or about an API.
- https://genai.owasp.org/llmrisk/llm062025-excessive-agency/ — risky actions. It recommends minimal permissions and human approval for high-impact actions. This is expert guidance.
- https://genai.owasp.org/llmrisk/llm01-prompt-injection/ — external content. It recommends separating and identifying untrusted content. This is expert guidance.

The selection and the wording are choices of this template. No source measured the effect of these sentences on an agent.

## Size of AGENTS.md

- https://arxiv.org/html/2602.11988 — repository overviews did not help agents, and context files raised the cost by up to about 20%. The instructions were followed.
- https://arxiv.org/abs/2507.11538 — models follow fewer instructions as the number grows, and favor the first ones.
- https://code.claude.com/docs/en/memory — recommends fewer than 200 lines and concrete instructions.

Used for: keeping the good practices to ten short items and leaving the explanations here.

## GitHub

- https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository
- https://docs.github.com/en/copilot/reference/custom-instructions-support

Used for: template repository mechanics and recognized locations for Copilot/agent instructions.

- https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository
- https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference

Also used for: private vulnerability reporting and Dependabot configuration.

## Agent tools

- https://code.claude.com/docs/en/permissions

Used for: how to keep Claude Code from reading secrets. It ignores a `.claudeignore` file. `.claude/settings.json` blocks only files that usually hold secrets: blocking folders such as `build/` would also prevent editing code in a folder with that name. The block applies to Claude Code's file tools and is not a barrier against every program.

## Skills

- https://arxiv.org/html/2602.12670
- https://bartlomiejkrupa.dev/articles/does-superpowers-beat-no-plugin/

Used for: not shipping skills. SkillsBench measured +4.5 points in software engineering, the smallest gain of any area, and no average gain for skills written by the model itself. In 192 runs with small tasks, the superpowers package had only one clear gain. The skills this template used to ship were never measured.

## zizmor

- https://docs.zizmor.sh/
- https://arxiv.org/html/2601.14455

Used for: security analysis of the workflows in CI, instead of the harness's own rules. In a comparison on 2026-12-30 with three planted injections, the harness wrongly approved one and zizmor reported all three. The study compares nine analyzers: zizmor has the broadest coverage but mixes in low-confidence findings, so only high severity blocks.

## Copier

- https://copier.readthedocs.io/

Used for: creating a project in either language and bringing the template fixes to existing projects, instead of a custom setup script. Cookiecutter is more widely used but has no update command of its own. GitHub's *Use this template* button does not update either.

## pre-commit

- https://pre-commit.com/

Used for: scanning for secrets before the commit, instead of a custom hook installer.

## Gitleaks

- https://github.com/gitleaks/gitleaks

Used for: secret scanning in CI. Betterleaks, announced by the Gitleaks author as its successor, was compared on 2026-12-30: both found the same number of planted secrets (5), but Betterleaks also reported an example password in this template's history. It accepts Gitleaks configuration files, so switching later is inexpensive.

## Ruff

- https://docs.astral.sh/ruff/rules/

Used for: linting and static security analysis of the template scripts. Bandit was compared on 2026-12-30: it reported no item of medium or high severity in the scripts, and Ruff combines the linter and the equivalent rules in a single tool.

## Duplicated code

- https://arxiv.org/pdf/1701.05472 (Juergens et al., "Do Code Clones Matter?", ICSE 2009): in five systems, about half of the clone groups were inconsistent, and about 15% of the inconsistent groups contained a confirmed fault.
- https://doi.org/10.1007/s10664-008-9076-6 (Kapser and Godfrey, 2008): duplication can be a reasonable or beneficial design option.
- https://github.com/kucherenko/jscpd

Used for: reporting duplicated code without blocking a merge.

## Repository-specific adapters (not external requirements)

The following are implementation choices made solely to operationalize the external material:

- `policy/project-state.json`
- `scripts/harness.py`
- result labels `PASS`, `GAP`, `UNKNOWN_EXTERNAL`, `NOT_APPLICABLE`
- `MATURITY_REASSESSMENT_REQUIRED`
- demanding a license only at the first release or when `production_deployed` is true
- using `AGENTS.md` to instruct agents to run the harness
- Portuguese as the main language and English as an option
- `verify_commands` and requiring the project tests to run for a `PASS`
- the decision rules and the three evidence levels in `AGENTS.md`
- the selection and the wording of the good practices in `AGENTS.md`
- the custom `evidence-reviewer` agent profile

These adapters must not be cited as if OpenSSF, NIST, DORA, or GitHub dictated their exact names or formats.
