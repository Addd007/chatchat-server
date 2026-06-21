# Makefile for Chatchat Server Testing

.PHONY: help install test test-unit test-integration test-security test-performance coverage clean

help:
	@echo "Chatchat Server Test Commands:"
	@echo "  make install          - Install dependencies"
	@echo "  make test             - Run all tests"
	@echo "  make test-unit        - Run unit tests only"
	@echo "  make test-integration - Run integration tests only"
	@echo "  make test-security    - Run security tests only"
	@echo "  make test-performance - Run performance tests"
	@echo "  make coverage         - Generate coverage report"
	@echo "  make clean            - Clean test artifacts"

install:
	poetry install

test:
	poetry run pytest tests/ -v

test-unit:
	poetry run pytest tests/unit/ -v

test-integration:
	poetry run pytest tests/integration/ -v

test-security:
	poetry run pytest tests/unit/security/ -v

test-performance:
	poetry run pytest tests/performance/ -v -m "not slow"

test-fast:
	poetry run pytest tests/ -v -m "not slow"

coverage:
	poetry run pytest tests/ --cov=chatchat --cov-report=html --cov-report=term
	@echo "Coverage report generated in htmlcov/index.html"

coverage-xml:
	poetry run pytest tests/ --cov=chatchat --cov-report=xml

lint:
	poetry run ruff check chatchat/
	poetry run mypy chatchat/

format:
	poetry run ruff format chatchat/

clean:
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage
	rm -rf coverage.xml
	rm -rf test-results
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

watch:
	poetry run pytest-watch tests/ -v

ci-test:
	poetry run pytest tests/ -v --tb=short --maxfail=1

pre-commit: lint test-fast
	@echo "Pre-commit checks passed!"
