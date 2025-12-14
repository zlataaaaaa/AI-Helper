"""
Сервис для работы с Anthropic Claude API
Создает краткое описание и извлекает ключевые слова из текста
"""

import os
import asyncio
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()


class AIService:
    """Класс для взаимодействия с Anthropic Claude API"""
    
    def __init__(self):
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY не найден в переменных окружения")
        
        self.client = Anthropic(api_key=api_key)
        self.model = os.getenv('ANTHROPIC_MODEL')
        if not self.model:
            raise ValueError("ANTHROPIC_MODEL не найден в переменных окружения")
    
    async def process_text(self, text: str) -> tuple[str, list[str]]:
        """Создает краткое описание и извлекает ключевые слова из текста"""
        prompt = f"""Проанализируй следующий текст и выполни две задачи:

1. Создай краткое описание текста (3-7 предложений)
2. Извлеки 5-10 ключевых слов или фраз, наиболее важных для понимания содержания

Текст:
{text[:4000]}

Ответ предоставь в следующем формате:
SUMMARY: [краткое описание]
KEYWORDS: [ключевые слова через запятую]"""
        
        try:
            # Асинхронный вызов API через executor
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.client.messages.create(
                    model=self.model,
                    max_tokens=500,
                    temperature=0.3,
                    system="Ты помощник для анализа документов. Создавай краткие описания и извлекай ключевые слова.",
                    messages=[{"role": "user", "content": str(prompt)}]
                )
            )
            
            if not response.content or len(response.content) == 0:
                raise Exception("Пустой ответ от API")
            
            result = response.content[0].text if hasattr(response.content[0], 'text') else str(response.content[0])
            
            # Парсинг ответа
            if "SUMMARY:" in result and "KEYWORDS:" in result:
                parts = result.split("KEYWORDS:")
                summary = parts[0].replace("SUMMARY:", "").strip()
                keywords_str = parts[1].strip() if len(parts) > 1 else ""
                keywords = [kw.strip() for kw in keywords_str.split(",") if kw.strip()]
            else:
                summary = result[:500]
                keywords = []
            
            return summary, keywords[:10]
        
        except Exception as e:
            error_msg = str(e)
            if "403" in error_msg or "forbidden" in error_msg.lower():
                raise Exception(
                    f"Ошибка доступа к Anthropic API (403 Forbidden).\n"
                    f"Проверьте API ключ и доступ к модели {self.model} в консоли Anthropic: "
                    f"https://console.anthropic.com/\nДетали: {error_msg}"
                )
            raise Exception(f"Ошибка при обработке текста через AI: {error_msg}")

