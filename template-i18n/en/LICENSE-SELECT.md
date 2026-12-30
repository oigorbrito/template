# License selection

The template ships with its own MIT License in `LICENSE`. `scripts/bootstrap.py`
replaces it using `--author` and `--spdx`:

- `--spdx MIT` (default): writes the full MIT text with your name and the current year.
- `--spdx Apache-2.0`: writes the full, unmodified Apache 2.0 text, which names no
  copyright holder.
- any other SPDX identifier: writes a placeholder to replace with the full text.
- a `LICENSE` that no longer matches the template's is never overwritten.

The harness demands a complete license only at the first release or when
`production_deployed` is `true` in `policy/project-state.json`. Until then a missing
or placeholder license is `NOT_APPLICABLE`.

The local harness recognizes `LICENSE`, `COPYING`, or `LICENSES/` as a license
location.
