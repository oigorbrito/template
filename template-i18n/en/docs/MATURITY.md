# Maturity and Applicability Model

## Normative baseline

This repository uses **OpenSSF OSPS Baseline v2026.08.28** as the normative maturity reference for this starter harness.

OSPS defines:

- Level 1: any code or non-code project with any number of maintainers/users.
- Level 2: code project with at least two maintainers and a small number of consistent users.
- Level 3: code project with a large number of consistent users.

The harness does not invent a numeric threshold for "large number of users". Promotion therefore requires explicit human evidence in `policy/project-state.json`.

## Product stage is non-normative

`exploration`, `prototype`, `MVP`, `mature-MVP`, and `production` may be useful product labels, but they are not OSPS maturity levels. They never satisfy an OSPS control on their own.

## Observable triggers

The harness recognizes these observable triggers:

1. **First release observed** — `release.made=true` in the state file or at least one Git tag present. If the local copy may lack the tags (partial clone), the result is `UNKNOWN_EXTERNAL`.
2. **Maintainer count changed** — used to prompt reassessment, not automatic promotion.
3. **OSPS target level changed** — activates corresponding locally verifiable controls.
4. **Project available to other people** — a release, or `production_deployed=true` in the state file (set it when the project becomes available online). Only then does a missing or placeholder license become a `GAP`. This is a local choice for projects used only on the owner's machine: OSPS itself expects a license in any active open source project, so add one earlier if the repository is public.
5. **Project implementation present** — code files in any folder, recognized by their extension. If there are only files that the harness cannot classify, the result is `UNKNOWN_EXTERNAL`. Project tests must exist and be declared in `verify_commands`; the result is `PASS` only when they run and pass.

## State transition rule

A transition never means "all requirements pass". It means **new requirements may become applicable**.

Example:

```text
first release observed
        ↓
release-conditioned controls become applicable
        ↓
harness checks available local evidence
        ↓
PASS / GAP / UNKNOWN_EXTERNAL
```

## External checks

Some requirements cannot be proven from files alone, including MFA, repository rule enforcement, branch deletion protection, collaborator permissions, and some hosted CI/security settings. The harness must report these as `UNKNOWN_EXTERNAL` unless queried via an authoritative platform API.

## Level 1 coverage

The harness reports every one of the 24 Level 1 requirements of OSPS Baseline v2026.08.28, whichever target level is set. A requirement it cannot prove in the current run appears as `UNKNOWN_EXTERNAL` and is counted in `NOT_VERIFIED_LOCALLY`. `LOCAL_GAPS=0` therefore means that no local check failed, not that the project meets Level 1.

Several local checks are heuristics (workflow script injection, privileged triggers, secret-bearing file names, compiled files, license wording). Their `PASS` means that no known problem pattern was found. Levels 2 and 3 are only partly covered.

## Reassessment rule

When project facts no longer fit the recorded target maturity, report `MATURITY_REASSESSMENT_REQUIRED`. Never silently promote or demote maturity.
