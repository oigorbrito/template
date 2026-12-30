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

## Criar um projeto

É preciso ter [Git](https://git-scm.com/downloads) e [Python](https://www.python.org/downloads/) 3.11 ou mais novo. Instale o [Copier](https://copier.readthedocs.io/) uma vez por computador:

```bash
python -m pip install copier
```

Depois, para cada projeto:

1. Se ele for para o GitHub, crie um repositório vazio em https://github.com/new, sem README nem licença. Para um projeto só local, pule este passo.
2. Abra o terminal na pasta onde você guarda os projetos e rode o comando abaixo, trocando `meu-projeto` pelo nome da pasta nova:

```bash
python -m copier copy https://github.com/oigorbrito/template.git meu-projeto
```

3. Responda às perguntas; Enter aceita a sugestão. O idioma escolhido vale para os documentos e para as mensagens dos scripts.
4. Siga os próximos passos que aparecem no final, já com os links do seu repositório.

Não use o botão *Use this template*: ele copia o repositório sem fazer as perguntas, e o projeto não recebe atualizações.

## Atualizar um projeto

Na pasta de um projeto criado com o Copier, com tudo salvo em commits:

```bash
python -m copier update
```

As correções do template chegam ao projeto, e as mudanças que você fez são mantidas. O `README.md` do projeto explica o que fazer quando os dois mudaram a mesma linha.

## Uso básico

**STATUS: NOT_RELEASED**

O template não tem versões lançadas. Projetos novos e atualizações usam a versão mais recente da branch principal.

## Retorno e contribuição

Para relatar um defeito ou sugerir uma melhoria no template, abra uma issue em https://github.com/oigorbrito/template/issues. Para propor uma mudança, siga `CONTRIBUTING.md`. As opções e os códigos de saída dos scripts estão em `docs/SCRIPTS.md`.

## Verificação canônica

```bash
python scripts/harness.py --run-tests
python -m unittest discover -s scripts/tests -v
```

Os dois comandos funcionam no Linux e no Windows. Se `python` não for encontrado, use `python3` (Linux) ou `py` (Windows). O `make` é opcional: cada alvo só chama um comando `python` listado no `Makefile`.

## Relato de defeitos

Use as Issues do GitHub para defeitos que não envolvem segurança. Vulnerabilidades devem seguir `SECURITY.md`.

## O que significa maturidade

`product_stage` em `policy/project-state.json` é só informativo. Termos como `MVP` **não** são tratados como prova de um nível de maturidade da OpenSSF.

O alvo normativo de maturidade de segurança é `osps_target_level`, e toda promoção precisa de evidência observável. Veja `docs/MATURITY.md`.
