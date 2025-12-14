"""
Сервис для работы с Google Sheets
Сохраняет метаданные обработанных документов
"""

import os
import gspread
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

load_dotenv()


class SheetsService:
    """Класс для взаимодействия с Google Sheets"""
    
    def __init__(self):
        self.credentials_path = os.getenv('GOOGLE_CREDENTIALS_PATH', 'credentials.json')
        self.spreadsheet_id = os.getenv('GOOGLE_SPREADSHEET_ID')
        self.client = None
        self.spreadsheet = None
        self.sheet = None
        self._initialized = False
    
    def _initialize(self):
        """Ленивая инициализация - только при первом использовании"""
        if self._initialized:
            return
        
        if not os.path.exists(self.credentials_path):
            raise FileNotFoundError(f"Файл credentials.json не найден: {self.credentials_path}")
        
        if not self.spreadsheet_id:
            raise ValueError("GOOGLE_SPREADSHEET_ID не найден в переменных окружения")
        
        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]
        
        creds = Credentials.from_service_account_file(self.credentials_path, scopes=scopes)
        self.client = gspread.authorize(creds)
        self.spreadsheet = self.client.open_by_key(self.spreadsheet_id)
        self.sheet = self.spreadsheet.sheet1
        
        self._ensure_headers()
        self._initialized = True
    
    def _ensure_headers(self):
        """Проверяет наличие заголовков в таблице, добавляет если отсутствуют"""
        try:
            headers = self.sheet.row_values(1)
            required_headers = [
                'timestamp', 'uploader', 'file_name', 'file_size',
                'file_type', 'language', 'summary', 'keywords'
            ]
            
            if not headers or headers[0] != 'timestamp':
                self.sheet.insert_row(required_headers, 1)
        except Exception:
            required_headers = [
                'timestamp', 'uploader', 'file_name', 'file_size',
                'file_type', 'language', 'summary', 'keywords'
            ]
            self.sheet.insert_row(required_headers, 1)
    
    def save_to_sheets(self, metadata: dict):
        """Сохраняет метаданные в Google Sheets"""
        try:
            self._initialize()
            row = [
                metadata.get('timestamp', ''),
                metadata.get('uploader', ''),
                metadata.get('file_name', ''),
                metadata.get('file_size', ''),
                metadata.get('file_type', ''),
                metadata.get('language', ''),
                metadata.get('summary', ''),
                metadata.get('keywords', '')
            ]
            self.sheet.append_row(row)
        except Exception as e:
            raise Exception(f"Ошибка при сохранении в Google Sheets: {str(e)}")

