PYTHON ?= python

.PHONY: verify test bootstrap hooks help

help:
	@echo "Comandos / Commands:"
	@echo "  make verify     - Verificador, testes do projeto e do template / Harness, project and template tests"
	@echo "  make test       - Igual a verify / Alias to verify"
	@echo "  make bootstrap  - Configurar o projeto / Set up the project"
	@echo "  make hooks      - Instalar o hook de pre-push / Install the pre-push hook"

verify:
	$(PYTHON) scripts/harness.py --run-tests
	$(PYTHON) -m unittest discover -s scripts/tests -v

test: verify

bootstrap:
	$(PYTHON) scripts/bootstrap.py

hooks:
	$(PYTHON) scripts/install-hooks.py
