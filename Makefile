PYTHON ?= python3

.PHONY: lint test ci

lint:
	ruff check scripts tests

test:
	$(PYTHON) -m unittest discover -s tests -p "test_*.py" -v

ci: lint test
