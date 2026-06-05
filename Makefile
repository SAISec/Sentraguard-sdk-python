.PHONY: install lint typecheck test test-live build check-dist clean

install:
	python -m pip install -e ".[dev,all]"

lint:
	ruff check .

format:
	ruff format .

typecheck:
	mypy src/sentraguard

test:
	pytest -q

test-live:
	pytest -q -m live tests/test_live_smoke.py

build:
	python -m build

check-dist: build
	twine check dist/*

clean:
	rm -rf dist build .pytest_cache .mypy_cache .ruff_cache **/__pycache__ src/*.egg-info
