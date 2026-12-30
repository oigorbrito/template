# License selection

The template ships with its own MIT License in `LICENSE`. `scripts/bootstrap.py`
replaces it using `--author` and `--spdx`:

- `--spdx MIT` (default): writes the full MIT text with your name and the current year.
- any other SPDX identifier: writes a placeholder. The harness reports
  `GAP OSPS-LE-03.01` until you replace it with the full license text.
- a `LICENSE` that no longer matches the template's is never overwritten.

The local harness recognizes `LICENSE`, `COPYING`, or `LICENSES/` as a license
location.
