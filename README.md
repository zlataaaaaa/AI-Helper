# Telegram Bot для обработки документов

Telegram бот, который обрабатывает документы (PDF, DOCX, TXT, MD), извлекает текст, создает краткое описание и ключевые слова с помощью AI (Anthropic Claude), и сохраняет результаты в Google Sheets.

## Возможности

- Поддержка форматов: PDF, DOCX, TXT, MD
- Автоматическое создание краткого описания через Anthropic Claude API
- Извлечение ключевых слов из документа
- Автоматическое определение языка текста
- Сохранение результатов в Google Sheets
- Надежная обработка с fallback механизмами

## Требования

- Python 3.8+
- Telegram Bot Token
- Anthropic API Key
- Google Service Account (для работы с Google Sheets)

## Установка

### 1. Клонирование и настройка окружения

```bash
# Создание виртуального окружения
python -m venv venv

# Активация виртуального окружения
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
ANTHROPIC_API_KEY=your_anthropic_api_key
ANTHROPIC_MODEL=claude-sonnet-4-0
GOOGLE_CREDENTIALS_PATH=credentials.json
GOOGLE_SPREADSHEET_ID=your_google_spreadsheet_id
```

### 3. Получение Telegram Bot Token

1. Откройте [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте команду `/newbot`
3. Следуйте инструкциям для создания бота
4. Скопируйте полученный токен в `.env`

### 4. Получение Anthropic API Key

1. Зарегистрируйтесь на [console.anthropic.com](https://console.anthropic.com/)
2. Перейдите в раздел API Keys
3. Создайте новый API ключ
4. Скопируйте ключ в `.env`
5. Убедитесь, что у вас есть доступ к выбранной модели

### 5. Настройка Google Sheets

#### Шаг 1: Создание Service Account

1. Перейдите в [Google Cloud Console](https://console.cloud.google.com/)
2. Создайте новый проект или выберите существующий
3. Включите Google Sheets API и Google Drive API
4. Перейдите в "IAM & Admin" → "Service Accounts"
5. Создайте новый Service Account
6. Скачайте JSON ключ и сохраните как `credentials.json` в корне проекта

#### Шаг 2: Настройка Google Sheet

1. Создайте новую Google таблицу
2. Поделитесь доступом с email из `credentials.json` (найдите в файле поле `client_email`)
3. Дайте права "Редактор"
4. Скопируйте ID таблицы из URL (между `/d/` и `/edit`)
5. Вставьте ID в `.env` как `GOOGLE_SPREADSHEET_ID`

## Запуск

```bash
# Активация виртуального окружения (если еще не активировано)
venv\Scripts\activate  # Windows
# или
source venv/bin/activate  # Linux/Mac

# Запуск бота
python bot.py
```

## Использование

1. Найдите вашего бота в Telegram
2. Отправьте команду `/start`
3. Отправьте документ (PDF, DOCX, TXT или MD)
4. Дождитесь обработки
5. Получите результат с кратким описанием и ключевыми словами
6. Результаты автоматически сохраняются в Google Sheets

## Структура проекта

```
.
├── bot.py                  # Основной файл бота
├── document_processor.py   # Обработка документов
├── ai_service.py          # Работа с Anthropic API
├── sheets_service.py      # Работа с Google Sheets
├── requirements.txt       # Зависимости проекта
├── .env                   # Переменные окружения (не в git)
├── credentials.json       # Google Service Account (не в git)
└── README.md             # Документация
```

## Обработка ошибок

Бот автоматически обрабатывает различные ошибки и предоставляет понятные сообщения:

- **Ошибки скачивания файла**: Предложение отправить файл заново
- **Поврежденные PDF/DOCX**: Инструкции по исправлению файла
- **Ошибки API**: Детальная информация о проблеме с API ключом или моделью
- **Ошибки Google Sheets**: Предупреждение, но бот продолжает работу

## Технические детали

### Обработка документов

- **PDF**: Использует `pdfplumber` (основной) и `PyPDF2` (fallback)
- **DOCX**: Проверка целостности ZIP структуры, извлечение из параграфов и таблиц
- **TXT/MD**: Поддержка различных кодировок (UTF-8, CP1251, Latin-1)

### AI обработка

- Использует Anthropic Claude API
- Ограничение текста до 4000 символов для анализа
- Создает краткое описание (3-7 предложений)
- Извлекает 5-10 ключевых слов

### Google Sheets

- Ленивая инициализация (подключение только при первом сохранении)
- Автоматическое создание заголовков при первом запуске
- Сохранение всех метаданных документа

## Устранение неполадок

### Бот не отвечает

- Проверьте, что бот запущен (`python bot.py`)
- Убедитесь, что `TELEGRAM_BOT_TOKEN` правильный
- Проверьте логи на наличие ошибок

### Ошибка 403 Forbidden от Anthropic API

- Проверьте правильность API ключа
- Убедитесь, что у вас есть доступ к выбранной модели
- Проверьте лимиты запросов в консоли Anthropic

### Ошибка при сохранении в Google Sheets

- Проверьте наличие файла `credentials.json`
- Убедитесь, что Service Account имеет доступ к таблице
- Проверьте правильность `GOOGLE_SPREADSHEET_ID`

### Файлы не обрабатываются

- Убедитесь, что файл не поврежден
- Проверьте формат файла (поддерживаются только PDF, DOCX, TXT, MD)
- Для PDF: файл должен содержать текст (не только изображения)
- Для DOCX: попробуйте открыть и сохранить файл в Word заново

## Лицензия

MIT

## Автор

Создано для автоматизации обработки документов через Telegram бота.

