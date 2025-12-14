"""
Telegram бот для обработки документов
Извлекает текст, создает краткое описание и ключевые слова через AI, сохраняет в Google Sheets
"""

import os
import logging
from datetime import datetime
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv
from document_processor import DocumentProcessor
from ai_service import AIService
from sheets_service import SheetsService

load_dotenv()

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class TelegramBot:
    """Основной класс Telegram бота"""
    
    def __init__(self):
        self.token = os.getenv('TELEGRAM_BOT_TOKEN')
        if not self.token:
            raise ValueError("TELEGRAM_BOT_TOKEN не найден в переменных окружения")
        
        self.doc_processor = DocumentProcessor()
        self.ai_service = AIService()
        self.sheets_service = SheetsService()
        self.supported_formats = ['.pdf', '.docx', '.txt', '.md']
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        await update.message.reply_text(
            "Привет! Отправь мне документ (PDF, DOCX, TXT или MD), "
            "и я создам краткое описание и извлеку ключевые слова."
        )
    
    async def handle_document(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик загрузки документов"""
        document = update.message.document
        user = update.message.from_user
        
        if not document:
            await update.message.reply_text("Пожалуйста, отправьте файл.")
            return
        
        file_name = document.file_name
        file_extension = os.path.splitext(file_name)[1].lower()
        
        if file_extension not in self.supported_formats:
            await update.message.reply_text(
                f"Неподдерживаемый формат. Поддерживаются: {', '.join(self.supported_formats)}"
            )
            return
        
        await update.message.reply_text("Обрабатываю документ...")
        file_path = None
        
        try:
            # Скачивание файла с fallback методами
            file = await context.bot.get_file(document.file_id)
            file_path = f"temp_{document.file_id}{file_extension}"
            downloaded = await self._download_file(file, file_path)
            
            if not downloaded:
                raise Exception("Не удалось скачать файл из Telegram")
            
            # Извлечение текста и обработка
            text = self.doc_processor.extract_text(file_path, file_extension)
            if not text or len(text.strip()) < 50:
                await update.message.reply_text("Не удалось извлечь текст из документа или текст слишком короткий.")
                return
            
            language = self.doc_processor.detect_language(text)
            summary, keywords = await self.ai_service.process_text(text)
            
            # Формирование метаданных
            metadata = {
                'timestamp': datetime.now().isoformat(),
                'uploader': f"{user.first_name} {user.last_name or ''}".strip() or user.username or "Unknown",
                'file_name': file_name,
                'file_size': document.file_size,
                'file_type': file_extension[1:].upper(),
                'language': language,
                'summary': summary,
                'keywords': ', '.join(keywords) if isinstance(keywords, list) else keywords
            }
            
            # Сохранение в Google Sheets
            sheets_saved = False
            try:
                self.sheets_service.save_to_sheets(metadata)
                sheets_saved = True
            except Exception as sheets_error:
                logger.error(f"Ошибка при сохранении в Google Sheets: {sheets_error}")
            
            # Отправка результата пользователю
            response_text = (
                f"Документ обработан!\n\n"
                f"Файл: {file_name}\n"
                f"Размер: {document.file_size} байт\n"
                f"Язык: {language}\n\n"
                f"Краткое описание:\n{summary}\n\n"
                f"Ключевые слова: {metadata['keywords']}\n\n"
            )
            response_text += "Данные сохранены в Google Sheets." if sheets_saved else "Не удалось сохранить в Google Sheets."
            
            await update.message.reply_text(response_text)
        
        except Exception as e:
            logger.error(f"Ошибка при обработке документа: {e}", exc_info=True)
            await update.message.reply_text(self._format_error_message(str(e)))
        
        finally:
            # Очистка временных файлов
            if file_path and os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except Exception as cleanup_error:
                    logger.error(f"Ошибка при удалении временного файла: {cleanup_error}")
    
    async def _download_file(self, file, file_path: str) -> bool:
        """Скачивает файл из Telegram с использованием fallback методов"""
        # Метод 1: download_as_bytearray
        try:
            file_bytes = await file.download_as_bytearray()
            if file_bytes and len(file_bytes) > 0:
                with open(file_path, 'wb') as f:
                    f.write(file_bytes)
                logger.info(f"Файл скачан: {len(file_bytes)} байт")
                return True
        except (AttributeError, Exception) as e:
            logger.warning(f"download_as_bytearray не сработал: {e}")
        
        # Метод 2: download_to_drive (fallback)
        try:
            await file.download_to_drive(file_path)
            if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
                logger.info("Файл скачан через download_to_drive")
                return True
        except Exception as e:
            logger.error(f"download_to_drive не сработал: {e}")
        
        return False
    
    def _format_error_message(self, error_msg: str) -> str:
        """Форматирует понятные сообщения об ошибках для пользователя"""
        if "не является DOCX документом" in error_msg or "не является ZIP архивом" in error_msg:
            return (
                "ОШИБКА: Файл DOCX поврежден или имеет неправильный формат.\n\n"
                "Попробуйте:\n"
                "1. Открыть файл в Microsoft Word\n"
                "2. Сохранить его заново как DOCX\n"
                "3. Отправить снова"
            )
        elif "не является PDF документом" in error_msg or "Не удалось извлечь текст из PDF" in error_msg:
            return (
                "ОШИБКА: Файл PDF поврежден или имеет неправильный формат.\n\n"
                "Попробуйте:\n"
                "1. Открыть файл в программе просмотра PDF\n"
                "2. Сохранить его заново\n"
                "3. Отправить снова"
            )
        elif "Не удалось скачать" in error_msg:
            return "ОШИБКА: Не удалось скачать файл из Telegram.\n\nПопробуйте отправить файл снова."
        else:
            return f"ОШИБКА: Произошла ошибка при обработке документа:\n{error_msg}"
    
    def run(self):
        """Запускает бота"""
        application = Application.builder().token(self.token).build()
        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(MessageHandler(filters.Document.ALL, self.handle_document))
        
        logger.info("Бот запущен...")
        application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    bot = TelegramBot()
    bot.run()

