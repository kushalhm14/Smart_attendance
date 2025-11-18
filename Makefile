# Makefile for Smart Attendance System
# For Windows PowerShell

.PHONY: help install install-dev setup init run test clean lint format

help:
	@echo "Smart Attendance System - Available Commands"
	@echo ""
	@echo "  make install      - Install production dependencies"
	@echo "  make install-dev  - Install development dependencies"
	@echo "  make setup        - Complete setup (venv + install + init)"
	@echo "  make init         - Initialize database"
	@echo "  make run          - Run the application"
	@echo "  make test         - Run tests"
	@echo "  make lint         - Run linters"
	@echo "  make format       - Format code"
	@echo "  make clean        - Clean temporary files"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt

setup:
	python -m venv venv
	.\venv\Scripts\Activate.ps1 ; pip install -r requirements.txt
	@echo "Please create .env file and run: make init"

init:
	python scripts/init_db.py

run:
	python main.py

test:
	pytest

test-cov:
	pytest --cov=. --cov-report=html --cov-report=term

lint:
	flake8 . --exclude=venv,migrations
	mypy . --exclude=venv

format:
	black .
	isort .

clean:
	@echo "Cleaning temporary files..."
	@if exist __pycache__ rd /s /q __pycache__
	@if exist .pytest_cache rd /s /q .pytest_cache
	@if exist htmlcov rd /s /q htmlcov
	@if exist .coverage del .coverage
	@if exist *.pyc del /s *.pyc
	@echo "Clean complete"

migration:
	alembic revision --autogenerate -m "$(msg)"

migrate-up:
	alembic upgrade head

migrate-down:
	alembic downgrade -1

backup:
	python scripts/backup.py

# For Windows, use these PowerShell aliases:
# Set-Alias -Name make -Value "path\to\make.exe"
