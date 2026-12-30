# Escolha da licença

O template vem com a própria licença MIT em `LICENSE`. O `scripts/bootstrap.py`
a substitui usando `--author` e `--spdx`:

- `--spdx MIT` (padrão): grava o texto completo da MIT com o seu nome e o ano atual.
- `--spdx Apache-2.0`: grava o texto completo e sem alterações da Apache 2.0, que não
  cita o titular dos direitos.
- qualquer outro identificador SPDX: grava um texto provisório, a ser trocado pelo completo.
- um `LICENSE` que já é diferente do original do template nunca é sobrescrito.

O verificador só exige uma licença completa no primeiro lançamento ou quando
`production_deployed` for `true` em `policy/project-state.json`. Até lá, uma licença
ausente ou provisória é `NOT_APPLICABLE`.

O verificador local reconhece `LICENSE`, `COPYING` ou `LICENSES/` como local da
licença.
