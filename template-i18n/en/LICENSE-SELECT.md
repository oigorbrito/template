# License selection

Copier asks for the license when it creates the project and writes `LICENSE`:

- MIT (default): full text, with the given copyright holder and the current year.
- Apache 2.0: full, unmodified text, which names no copyright holder.
- *Decide later*: a placeholder to replace with the full text. For another license,
  copy the text from https://spdx.org/licenses/ to `LICENSE`.

Updating the project with Copier never changes `LICENSE`.

The harness demands a complete license only at the first release or when
`production_deployed` is `true` in `policy/project-state.json`. Until then a missing
or placeholder license is `NOT_APPLICABLE`.

The local harness recognizes `LICENSE`, `COPYING`, or `LICENSES/` as a license
location.
