# Template de repositório orientado por evidências

*[Read this in English](template-i18n/en/README.md)*

Este repositório é um **ponto de partida**, não uma afirmação de maturidade ou conformidade.

O objetivo é iniciar qualquer repositório novo (em qualquer linguagem ou stack) com:

- instruções de engenharia e regras de evidência versionadas;
- um comando mínimo e executável de verificação;
- estado do projeto legível por máquina;
- gatilhos explícitos de maturidade e de lançamento;
- relatório que nunca trata a falta de evidência como aprovação (`PASS`, `GAP`, `UNKNOWN_EXTERNAL`, `NOT_APPLICABLE`);
- um caminho claro para controles mais fortes, conforme requisitos definidos externamente passem a valer.

<!-- template-only -->
## Como obter, dar retorno e contribuir

1. Abra https://github.com/oigorbrito/template, clique em *Use this template* e depois em *Create a new repository*.
2. Clone o repositório criado e siga os primeiros passos abaixo. É preciso ter Git e Python 3.11 ou mais novo.
3. Confira o resultado com `python scripts/harness.py`.

As opções, os códigos de saída e os arquivos usados por cada script estão em `docs/SCRIPTS.md`.

Para relatar um defeito ou sugerir uma melhoria no template, abra uma issue em https://github.com/oigorbrito/template/issues. Para propor uma mudança, siga `CONTRIBUTING.md`.
<!-- /template-only -->

## Verificação canônica

```bash
python scripts/harness.py --run-tests
python -m unittest discover -s scripts/tests -v
```

Os dois comandos funcionam no Linux e no Windows. Se `python` não for encontrado, use `python3` (Linux) ou `py` (Windows). O `make` é opcional: cada alvo só chama um comando `python` listado no `Makefile`.

## Primeiros passos

Rode o script interativo de configuração:

```bash
python scripts/bootstrap.py
```

Ele pergunta primeiro o idioma, português ou inglês. Para escolher inglês sem a pergunta, use `--lang en`. Os documentos e as mensagens dos scripts ficam no idioma escolhido, e a outra versão é removida. Os rótulos de resultado (`PASS`, `GAP`, ...) e o código são iguais nos dois idiomas.

Para mudar de ideia antes do primeiro commit, desfaça a configuração com `git restore .` e rode o script de novo. Esse comando descarta todas as alterações ainda sem commit.

Ou siga estes passos manualmente (os documentos continuam em português):
1. Troque o nome e o propósito do projeto abaixo.
2. Antes do primeiro lançamento ou de colocar o projeto online, troque a licença MIT do template em `LICENSE` pela sua (veja `LICENSE-SELECT.md`).
3. Atualize `policy/project-state.json` somente com fatos observáveis.
4. Implemente o projeto (por exemplo, em `src/`, `app/` ou `lib/`) e os testes da sua stack (em `tests/` ou equivalente), e declare o comando de teste em `verify_commands` (veja `docs/TESTING.md`).
5. Proteja a branch principal no GitHub, em *Settings > Rules > Rulesets*; o GitHub não copia essas regras do template. Sem elas, uma mudança pode entrar mesmo com testes falhando. Escolha *New ruleset > Import a ruleset*, selecione `.github/rulesets/protect-default-branch.json` e clique em *Create*. O `bootstrap.py` mostra o link do seu repositório. Em um repositório privado, o GitHub só aplica as regras em planos pagos.
6. Em um repositório público, abra *Settings > Advanced Security*, ative *Private vulnerability reporting* (usado por `SECURITY.md`) e confirme que *Secret Protection* e *Push protection* estão ativos. O GitHub não copia essas configurações do template. Em um repositório privado, coloque um e-mail de contato em `SECURITY.md` no lugar do link de relato.
7. Opcional: rode `python -m pip install pre-commit` e depois `python -m pre_commit install` para buscar segredos antes de cada commit neste computador. Na primeira vez, ele pode baixar o Go e leva alguns minutos.
8. Opcional, em um repositório público: ative o OpenSSF Scorecard com o workflow oficial, em https://github.com/ossf/scorecard-action.

## Propósito do projeto

**STATUS: UNDEFINED**

Descreva o projeto aqui antes de considerar a implementação estabelecida.

## Uso básico

**STATUS: NOT_RELEASED**

Antes do primeiro lançamento oficial, troque esta seção por instruções de instalação, configuração e uso básico.

## Relato de defeitos

Use as Issues do GitHub para defeitos que não envolvem segurança. Vulnerabilidades devem seguir `SECURITY.md`.

## O que significa maturidade

`product_stage` em `policy/project-state.json` é só informativo. Termos como `MVP` **não** são tratados como prova de um nível de maturidade da OpenSSF.

O alvo normativo de maturidade de segurança é `osps_target_level`, e toda promoção precisa de evidência observável. Veja `docs/MATURITY.md`.
