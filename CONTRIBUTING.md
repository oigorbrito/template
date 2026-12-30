# Como contribuir

## Processo de contribuição

1. Abra ou cite uma issue quando a mudança não for trivial.
2. Trabalhe em uma branch, em vez de fazer commit direto na branch principal.
3. Mantenha as mudanças com escopo definido e fáceis de revisar.
4. Adicione ou atualize testes quando o comportamento mudar.
5. Rode a verificação canônica localmente; ela inclui os testes do projeto declarados em `verify_commands`:

```bash
python scripts/harness.py --run-tests
python -m unittest discover -s scripts/tests -v
```

6. Abra um pull request que descreva a mudança e a evidência executada.
7. Não informe nenhuma verificação como aprovada se ela não foi executada na mudança atual.

## Contribuições aceitáveis

As mudanças devem preservar interfaces e invariantes documentadas, evitar binários gerados no controle de versão e manter as mudanças de dependências explícitas e fáceis de revisar.

## Padrão do código dos scripts

No próprio template, os scripts em `scripts/` devem passar no Ruff sem avisos, conforme `scripts/ruff.toml`. Um aviso só pode ser desativado na própria linha e com o motivo escrito. Veja `docs/TESTING.md`. O código do seu projeto segue o padrão da linguagem que ele usa.

## Política de testes

No início do repositório, os testes podem ser mínimos. Conforme o projeto amadurece, o nível alvo da OSPS determina se testes automatizados no CI, execução de testes documentada e uma política de atualização de testes passam a ser obrigatórios. Veja `docs/MATURITY.md`.
