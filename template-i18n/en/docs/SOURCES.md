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

Used for: recurring automated evaluation of repository security health. The provided workflow is an example and must be pinned/configured before being enabled.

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

## GitHub

- https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository
- https://docs.github.com/en/copilot/reference/custom-instructions-support

Used for: template repository mechanics and recognized locations for Copilot/agent instructions.

- https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository
- https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference

Also used for: private vulnerability reporting and Dependabot configuration.

## Agent tools

- https://code.claude.com/docs/en/permissions
- https://code.claude.com/docs/en/skills
- https://learn.chatgpt.com/docs/build-skills
- https://geminicli.com/docs/cli/skills/

Used for: where each tool looks for skills and how to keep Claude Code from reading secrets. Codex and Gemini CLI read `.agents/skills/`; Claude Code reads `.claude/skills/` and ignores a `.claudeignore` file. `.claude/settings.json` blocks only files that usually hold secrets: blocking folders such as `build/` would also prevent editing code in a folder with that name. The block applies to Claude Code's file tools and is not a barrier against every program.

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
- the custom `evidence-reviewer` agent profile

These adapters must not be cited as if OpenSSF, NIST, DORA, or GitHub dictated their exact names or formats.
