"""
Обработка документов: извлечение текста из PDF, DOCX, TXT, MD
"""

import os
import zipfile
import PyPDF2
import pdfplumber
from docx import Document
from langdetect import detect, LangDetectException
import logging

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Класс для извлечения текста из различных форматов документов"""
    
    def extract_text(self, file_path: str, file_extension: str) -> str:
        """Извлекает текст из документа в зависимости от формата"""
        if not os.path.exists(file_path):
            raise Exception(f"Файл не найден: {file_path}")
        
        file_size = os.path.getsize(file_path)
        if file_size == 0:
            raise Exception("Файл пуст")
        
        try:
            if file_extension == '.pdf':
                return self._extract_from_pdf(file_path)
            elif file_extension == '.docx':
                return self._extract_from_docx(file_path)
            elif file_extension in ['.txt', '.md']:
                return self._extract_from_text(file_path)
            else:
                raise Exception(f"Неподдерживаемый формат: {file_extension}")
        except Exception as e:
            logger.error(f"Ошибка при извлечении текста: {e}")
            raise
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """Извлекает текст из PDF с использованием нескольких методов"""
        # Проверка PDF signature
        with open(file_path, 'rb') as f:
            header = f.read(8)
            if not header.startswith(b'%PDF'):
                raise Exception("Файл не является PDF документом")
        
        text = ""
        
        # Метод 1: pdfplumber (более надежный)
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            if text.strip():
                return text.strip()
        except Exception as e:
            logger.warning(f"pdfplumber не смог обработать: {e}")
        
        # Метод 2: PyPDF2 (fallback)
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file, strict=False)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            if text.strip():
                return text.strip()
        except Exception as e:
            logger.warning(f"PyPDF2 не смог обработать: {e}")
        
        raise Exception("Не удалось извлечь текст из PDF. Файл может быть поврежден или содержать только изображения.")
    
    def _extract_from_docx(self, file_path: str) -> str:
        """Извлекает текст из DOCX файла с проверкой структуры"""
        # Проверка ZIP signature (DOCX это ZIP архив)
        with open(file_path, 'rb') as f:
            header = f.read(4)
            if not header.startswith(b'PK'):
                raise Exception("Файл не является DOCX документом")
        
        # Проверка целостности ZIP архива
        try:
            with zipfile.ZipFile(file_path, 'r') as zip_file:
                if zip_file.testzip():
                    raise Exception("ZIP архив поврежден")
                
                zip_contents = zip_file.namelist()
                if '[Content_Types].xml' not in zip_contents or 'word/document.xml' not in zip_contents:
                    raise Exception("Файл не является корректным DOCX")
        except zipfile.BadZipFile:
            raise Exception("Файл не является DOCX документом (не является ZIP архивом)")
        
        # Извлечение текста
        try:
            doc = Document(file_path)
            text_parts = []
            
            # Из параграфов
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text)
            
            # Из таблиц
            for table in doc.tables:
                for row in table.rows:
                    row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if row_text:
                        text_parts.append(" | ".join(row_text))
            
            text = "\n".join(text_parts)
            if not text.strip():
                raise Exception("Документ не содержит текста")
            
            return text.strip()
        except Exception as e:
            if "Package not found" in str(e):
                raise Exception("Файл DOCX поврежден. Попробуйте открыть файл в Word и сохранить заново.")
            raise Exception(f"Ошибка при обработке DOCX: {e}")
    
    def _extract_from_text(self, file_path: str) -> str:
        """Извлекает текст из текстового файла, пробуя разные кодировки"""
        encodings = ['utf-8', 'cp1251', 'latin-1']
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    return file.read().strip()
            except UnicodeDecodeError:
                continue
        raise Exception("Не удалось декодировать текстовый файл")
    
    def detect_language(self, text: str) -> str:
        """Определяет язык текста"""
        try:
            if len(text) < 10:
                return "unknown"
            
            lang = detect(text)
            lang_map = {
                'ru': 'Russian', 'en': 'English', 'de': 'German', 'fr': 'French',
                'es': 'Spanish', 'it': 'Italian', 'zh': 'Chinese', 'ja': 'Japanese', 'ko': 'Korean'
            }
            return lang_map.get(lang, lang.upper())
        except LangDetectException:
            return "unknown"

