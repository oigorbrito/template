# Testes

## Verificação local canônica

```bash
python scripts/harness.py --run-tests
python -m unittest discover -s scripts/tests -v
```

## Testes do projeto

Declare em `verify_commands`, no arquivo `policy/project-state.json`, os comandos que testam o seu projeto. Cada comando é uma lista: o programa e depois cada argumento. Exemplo para Node.js:

```json
"verify_commands": [
  ["npm", "ci"],
  ["npm", "test"]
]
```

Outros exemplos: `["python", "-m", "unittest", "discover", "-s", "tests"]`, `["go", "test", "./..."]`, `["cargo", "test"]`, `["dotnet", "test"]`, `["./gradlew", "test"]`. Os mesmos comandos funcionam no Windows e no Linux, porque o verificador localiza `npm.cmd` ou `gradlew.bat` quando necessário. Os comandos não passam por um shell; para usar `&&` ou `|`, coloque-os em um script e declare o script.

`python scripts/harness.py --run-tests` roda os comandos em ordem e para na primeira falha, que sempre faz a verificação falhar. Sem `--run-tests`, o resultado é `UNKNOWN_EXTERNAL`, porque nada foi executado. O `PASS` significa que os comandos terminaram com sucesso; o verificador não julga se os testes são suficientes.

O job `project-tests` roda os mesmos comandos no Linux e no Windows e precisa passar antes de um merge. Se o projeto precisar instalar algo antes, adicione os passos nesse job. Se ele não funcionar em um dos sistemas, retire esse sistema da lista `os`.

## Escopo atual dos testes

Os testes do próprio template ficam em `scripts/tests/` e só precisam do Python. A pasta `tests/` é reservada para o projeto, em qualquer linguagem, para que uma dependência ausente do projeto não quebre as verificações do template.

No repositório do template, `scripts/tests/test_copier.py` cria projetos com o Copier nos dois idiomas, roda neles o verificador e os testes, e confere que uma atualização preserva as mudanças do projeto. Ele precisa do Copier (`python -m pip install copier==9.19.3`) e não vai para os projetos criados.

As verificações das traduções e dos arquivos do Copier só valem para o próprio template. Elas rodam no CI dele; para rodar localmente:

```bash
GITHUB_REPOSITORY=oigorbrito/template python -m unittest discover -s scripts/tests -v
```

No Windows PowerShell:

```powershell
$env:GITHUB_REPOSITORY = "oigorbrito/template"
python -m unittest discover -s scripts/tests -v
Remove-Item Env:GITHUB_REPOSITORY
```

O CI roda os testes do template no Linux e no Windows (Windows PowerShell 5.1). O macOS não é testado.

O CI roda em cada pull request e em cada push para a branch principal (`main` ou `master`). Uma branch sem pull request não é testada no GitHub: rode a verificação local ou abra um pull request em rascunho. Se a branch principal tiver outro nome, adicione-o em `.github/workflows/verify.yml`.

## Busca de segredos

O job `secrets` em `.github/workflows/verify.yml` examina todo o histórico do Git com o gitleaks e precisa passar antes de um merge. Ele roda depois do push, então detecta um segredo, mas não impede que ele chegue ao GitHub; a *Push protection*, nas configurações do repositório, faz isso para os tipos de segredo que o GitHub reconhece. Revogue qualquer segredo que tenha sido enviado: apagá-lo dos arquivos não basta.

Para rodar a mesma busca localmente (requer Go):

```bash
go install github.com/zricethezav/gitleaks/v8@v8.30.1
gitleaks git --redact --verbose .
```

Para um falso positivo confirmado, adicione a impressão digital (fingerprint) informada a um arquivo `.gitleaksignore`. O Dependabot atualiza as GitHub Actions fixadas, mas não as versões do gitleaks, do zizmor, do Copier, do jscpd e do Ruff, que são atualizadas à mão no workflow e aqui. A versão do gitleaks também está em `.pre-commit-config.yaml`.

Para barrar o segredo antes do commit, no seu computador, instale o [pre-commit](https://pre-commit.com/) uma vez por cópia do repositório:

```bash
python -m pip install pre-commit
python -m pre_commit install
```

## Segurança dos workflows

O job `workflow-security` analisa os workflows com o [zizmor](https://docs.zizmor.sh/) e precisa passar antes de um merge. Só achados de gravidade alta bloqueiam. Em `.github/zizmor.yml`, as actions do próprio GitHub podem usar uma tag, como `actions/checkout@v7`; as de terceiros precisam do SHA do commit, porque uma tag pode ser trocada por outra pessoa. Para rodar localmente:

```bash
python -m pip install zizmor==1.34.0
zizmor --offline --min-severity high .
```

## Estilo e segurança do código

O job `lint` roda o Ruff nos scripts do template a cada mudança e precisa passar antes de um merge. Ele procura erros prováveis, desvios de estilo e padrões inseguros conhecidos (regras `S`, equivalentes às do Bandit). É uma análise por padrões: não segue o caminho dos dados entre funções, então a ausência de avisos não prova que o código é seguro.

O job só roda no repositório do template, e `scripts/ruff.toml` só vale para a pasta `scripts/`, então nada disso afeta um projeto criado a partir dele, em qualquer linguagem. Para rodar localmente:

```bash
python -m pip install ruff==0.17.8
python -m ruff check scripts
```

No seu projeto, declare o linter da sua linguagem em `verify_commands`. Para a análise de segurança em um repositório público, ative *CodeQL analysis* em *Settings > Advanced Security*: a configuração padrão detecta as linguagens que ela suporta.

## Código duplicado

O job `duplication` roda o jscpd e grava o resultado no resumo do job. Ele reconhece muitas linguagens, ignora arquivos que não conhece e nunca bloqueia um merge: estudos encontraram tanto falhas causadas por cópias inconsistentes quanto casos em que a duplicação é uma escolha razoável (veja `docs/SOURCES.md`), então nenhum percentual é um limite universal defensável. Para rodar localmente (requer Node.js):

```bash
npx jscpd@5.4.4 . --ignore "**/*.md"
```

## Gatilho de maturidade

- OSPS nível 2: os testes automatizados devem rodar no CI antes de uma mudança ser aceita, quando o controle aplicável exigir.
- OSPS nível 3: a documentação deve explicar quando e como os testes rodam, e mudanças relevantes devem adicionar ou atualizar testes conforme a política documentada.

O verificador não afirma que um repositório está no nível 2 ou 3 só porque este arquivo existe.
