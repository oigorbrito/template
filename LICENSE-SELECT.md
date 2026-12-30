# Escolha da licença

O Copier pergunta a licença ao criar o projeto e grava `LICENSE`:

- MIT (padrão): texto completo, com o titular informado e o ano atual.
- Apache 2.0: texto completo e sem alterações, que não cita o titular dos direitos.
- *Decidir depois*: texto provisório, a ser trocado pelo completo. Para outra licença,
  copie o texto de https://spdx.org/licenses/ para `LICENSE`.

Atualizar o projeto com o Copier nunca altera `LICENSE`.

O verificador só exige uma licença completa no primeiro lançamento ou quando
`production_deployed` for `true` em `policy/project-state.json`. Até lá, uma licença
ausente ou provisória é `NOT_APPLICABLE`.

O verificador local reconhece `LICENSE`, `COPYING` ou `LICENSES/` como local da
licença.
