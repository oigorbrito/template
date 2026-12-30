# Instruções para agentes

Estas instruções são um adaptador deste repositório, construído sobre controles definidos externamente. Elas **não são, por si, um requisito da OpenSSF, do NIST ou da DORA**.

> **Regra central de evidência:**
> **IMPLEMENTED != EXECUTED, EXECUTED != VERIFIED**
> (implementado não é executado, executado não é verificado)
> Nenhum agente deve presumir que algo funciona ou está em conformidade só porque o código foi escrito. Evidência observável e executável é o único critério aceito.

Antes de modificar código ou documentação:

1. Leia `policy/project-state.json`, `docs/MATURITY.md`, `docs/ARCHITECTURE.md` e `docs/TESTING.md`.
2. Rode `python scripts/harness.py` antes de afirmar que o repositório está pronto.
3. Nunca converta evidência ausente, desatualizada, inacessível ou não executada em `PASS`.
4. Use exatamente estes significados para os resultados:
   - `PASS`: a evidência foi encontrada ou executada e atende à verificação local.
   - `GAP`: um requisito local aplicável não foi atendido.
   - `UNKNOWN_EXTERNAL`: o requisito depende de um estado do repositório ou da plataforma que este verificador não consegue provar localmente.
   - `NOT_APPLICABLE`: o gatilho documentado não está ativo no momento.
5. Rótulos de produto como `prototype`, `MVP` ou `production` são só descritivos. Eles não promovem a maturidade OSPS.
6. Se um lançamento for observado (arquivo de estado ou tag do Git), rode as verificações condicionadas a lançamento e informe cada novo gap aplicável.
7. Se o número de mantenedores ou a população de usuários mudar de forma relevante, sinalize `MATURITY_REASSESSMENT_REQUIRED`; nunca promova o nível alvo em silêncio.
8. Não adicione nenhuma afirmação de segurança, lançamento, arquitetura ou conformidade sem evidência versionada ou verificável externamente.
9. Prefira a menor mudança que feche um gap documentado. Não adicione controles só pela aparência.
10. Depois de mudanças relevantes no projeto, rode de novo o verificador e os testes.

## Idioma

- O idioma principal do projeto é o português do Brasil. O inglês é opcional. A escolha fica registrada em `language` no arquivo `policy/project-state.json` (`pt-BR` ou `en`); siga esse valor.
- Escreva no idioma principal a documentação, as mensagens para o usuário, as issues e os pull requests.
- Não traduza código, comandos, nomes de arquivos nem os rótulos `PASS`, `GAP`, `UNKNOWN_EXTERNAL`, `NOT_APPLICABLE` e `STATUS: ...`: o verificador os lê literalmente.
- Mantenha uma só versão de cada documento. Crie uma tradução apenas quando houver leitores que precisem dela e, nesse caso, atualize os dois idiomas na mesma mudança.

## Mapa do repositório e verificação

- `src/` — implementação do projeto; `tests/` — testes do projeto (em qualquer linguagem)
- `scripts/` — `harness.py`, `bootstrap.py`, `install-hooks.py`, `language.py` (as mensagens dos scripts são traduzidas em `messages.pt-BR.json`); `scripts/tests/` — testes do próprio template
- `policy/` — `project-state.json`; `docs/` — `MATURITY.md`, `ARCHITECTURE.md`, `TESTING.md`
- `.agents/skills/` — skills para agentes neste repositório
- Verificação canônica: `make verify` (ou `python scripts/harness.py` e `python -m unittest discover -s scripts/tests -v`)
