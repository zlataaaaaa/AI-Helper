.PHONY: help install venv activate run clean test deactivate

# Переменные
VENV = venv
PYTHON = python
PIP = pip
BOT_FILE = bot.py

# Цвета для вывода
GREEN = \033[0;32m
YELLOW = \033[1;33m
NC = \033[0m # No Color

help: ## Показать справку по командам
	@echo "$(GREEN)Доступные команды:$(NC)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-15s$(NC) %s\n", $$1, $$2}'

venv: ## Создать виртуальное окружение
	@echo "$(GREEN)Создание виртуального окружения...$(NC)"
	$(PYTHON) -m venv $(VENV)
	@echo "$(GREEN)Виртуальное окружение создано!$(NC)"

install: venv ## Установить зависимости в виртуальное окружение
	@echo "$(GREEN)Установка зависимостей...$(NC)"
	$(VENV)\Scripts\python.exe -m pip install --upgrade pip
	$(VENV)\Scripts\python.exe -m pip install -r requirements.txt
	@echo "$(GREEN)Зависимости установлены!$(NC)"

install-dev: install ## Установить зависимости для разработки
	@echo "$(GREEN)Установка dev зависимостей...$(NC)"
	$(VENV)\Scripts\python.exe -m pip install -r requirements-dev.txt || echo "requirements-dev.txt не найден"

activate: ## Показать инструкцию по активации виртуального окружения
	@echo "$(GREEN)Для активации виртуального окружения выполните:$(NC)"
	@echo "  PowerShell: .\\$(VENV)\\Scripts\\Activate.ps1"
	@echo "  CMD: $(VENV)\\Scripts\\activate.bat"
	@echo "  Linux/Mac: source $(VENV)/bin/activate"

run: ## Запустить бота
	@echo "$(GREEN)Запуск бота...$(NC)"
	$(VENV)\Scripts\python.exe $(BOT_FILE)

run-dev: ## Запустить бота в режиме разработки (с логированием)
	@echo "$(GREEN)Запуск бота в режиме разработки...$(NC)"
	$(VENV)\Scripts\python.exe $(BOT_FILE) --debug

test: ## Запустить тесты
	@echo "$(GREEN)Запуск тестов...$(NC)"
	$(VENV)\Scripts\python.exe -m pytest tests/ || echo "Тесты не найдены"

clean: ## Очистить временные файлы и кэш
	@echo "$(GREEN)Очистка временных файлов...$(NC)"
	@if exist temp_* del /Q temp_* 2>nul || true
	@if exist __pycache__ rmdir /S /Q __pycache__ 2>nul || true
	@if exist *.pyc del /Q *.pyc 2>nul || true
	@if exist *.log del /Q *.log 2>nul || true
	@echo "$(GREEN)Очистка завершена!$(NC)"

clean-venv: ## Удалить виртуальное окружение
	@echo "$(YELLOW)Удаление виртуального окружения...$(NC)"
	@if exist $(VENV) rmdir /S /Q $(VENV) 2>nul || true
	@echo "$(GREEN)Виртуальное окружение удалено!$(NC)"

clean-all: clean clean-venv ## Удалить все временные файлы и виртуальное окружение
	@echo "$(GREEN)Полная очистка завершена!$(NC)"

check-env: ## Проверить наличие .env файла
	@if not exist .env ( \
		echo "$(YELLOW)Файл .env не найден!$(NC)" && \
		echo "Создайте файл .env на основе config.env.example" && \
		exit 1 \
	) else ( \
		echo "$(GREEN)Файл .env найден!$(NC)" \
	)

check-credentials: ## Проверить наличие credentials.json
	@if not exist credentials.json ( \
		echo "$(YELLOW)Файл credentials.json не найден!$(NC)" && \
		echo "Создайте файл credentials.json для работы с Google Sheets" && \
		exit 1 \
	) else ( \
		echo "$(GREEN)Файл credentials.json найден!$(NC)" \
	)

setup: check-env check-credentials install ## Полная настройка проекта
	@echo "$(GREEN)Проект настроен и готов к работе!$(NC)"
	@echo "$(YELLOW)Не забудьте активировать виртуальное окружение перед запуском бота!$(NC)"

update: ## Обновить зависимости
	@echo "$(GREEN)Обновление зависимостей...$(NC)"
	$(VENV)\Scripts\python.exe -m pip install --upgrade pip
	$(VENV)\Scripts\python.exe -m pip install --upgrade -r requirements.txt
	@echo "$(GREEN)Зависимости обновлены!$(NC)"

freeze: ## Зафиксировать текущие версии зависимостей
	@echo "$(GREEN)Создание requirements.txt из установленных пакетов...$(NC)"
	$(VENV)\Scripts\python.exe -m pip freeze > requirements-freeze.txt
	@echo "$(GREEN)Версии зависимостей сохранены в requirements-freeze.txt$(NC)"

lint: ## Проверить код линтером
	@echo "$(GREEN)Проверка кода...$(NC)"
	$(VENV)\Scripts\python.exe -m flake8 . || echo "flake8 не установлен"
	$(VENV)\Scripts\python.exe -m pylint *.py || echo "pylint не установлен"

format: ## Форматировать код
	@echo "$(GREEN)Форматирование кода...$(NC)"
	$(VENV)\Scripts\python.exe -m black . || echo "black не установлен"
	$(VENV)\Scripts\python.exe -m isort . || echo "isort не установлен"

deactivate: ## Показать инструкцию по деактивации виртуального окружения
	@echo "$(GREEN)Для деактивации виртуального окружения выполните:$(NC)"
	@echo "  deactivate"

.DEFAULT_GOAL := help

