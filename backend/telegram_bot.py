import requests
import logging
from config import Config
from datetime import datetime

logger = logging.getLogger(__name__)

class TelegramBot:
    """Интеграция с Telegram ботом"""
    
    def __init__(self):
        self.token = Config.TELEGRAM_BOT_TOKEN
        self.chat_id = Config.TELEGRAM_CHAT_ID
        self.api_url = f"https://api.telegram.org/bot{self.token}"
    
    def is_configured(self):
        """Проверяет, настроен ли Telegram бот"""
        return bool(self.token and self.chat_id)
    
    def send_ticket_notification(self, ticket_data, ticket_id):
        """Отправляет уведомление о новой заявке в Telegram"""
        if not self.is_configured():
            logger.warning("Telegram не настроен")
            return False
        
        try:
            message = self._format_ticket_message(ticket_data, ticket_id)
            return self._send_message(message)
        except Exception as e:
            logger.error(f"Ошибка при отправке Telegram уведомления: {str(e)}")
            return False
    
    def send_status_update(self, ticket_id, status, lang='ru'):
        """Отправляет обновление статуса заявки"""
        if not self.is_configured():
            return False
        
        try:
            status_names = {
                'open': {'ru': 'Открыта', 'uk': 'Відкрита', 'en': 'Open'},
                'in_progress': {'ru': 'В обработке', 'uk': 'У обробці', 'en': 'In Progress'},
                'closed': {'ru': 'Закрыта', 'uk': 'Закрита', 'en': 'Closed'}
            }
            
            status_text = status_names.get(status, {}).get(lang, status)
            message = f"🔔 Заявка #{ticket_id}\n\nСтатус изменён: {status_text}"
            return self._send_message(message)
        except Exception as e:
            logger.error(f"Ошибка при отправке обновления статуса: {str(e)}")
            return False
    
    def _format_ticket_message(self, ticket_data, ticket_id):
        """Форматирует сообщение заявки для Telegram"""
        message = f"""
📋 <b>НОВАЯ ЗАЯВКА #{ticket_id}</b>

📧 <b>Email:</b> {ticket_data.get('email', 'N/A')}
📱 <b>Телефон:</b> {ticket_data.get('phone', 'N/A')}
🏢 <b>Компания:</b> {ticket_data.get('company', 'N/A')}
🏭 <b>Отдел:</b> {ticket_data.get('department', 'N/A')}

📝 <b>Описание:</b>
{ticket_data.get('description', 'N/A')[:200]}

⏰ <b>Время:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

{'📎 Загруженные логи' if ticket_data.get('logs') else ''}
"""
        return message.strip()
    
    def _send_message(self, message):
        """Отправляет сообщение в Telegram"""
        try:
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(
                f"{self.api_url}/sendMessage",
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info("Сообщение успешно отправлено в Telegram")
                return True
            else:
                logger.error(f"Ошибка Telegram API: {response.text}")
                return False
        except Exception as e:
            logger.error(f"Ошибка при отправке в Telegram: {str(e)}")
            return False
    
    def send_file(self, file_path, caption=""):
        """Отправляет файл в Telegram"""
        if not self.is_configured():
            return False
        
        try:
            with open(file_path, 'rb') as f:
                files = {'document': f}
                payload = {
                    'chat_id': self.chat_id,
                    'caption': caption[:1024]
                }
                
                response = requests.post(
                    f"{self.api_url}/sendDocument",
                    data=payload,
                    files=files,
                    timeout=30
                )
                
                return response.status_code == 200
        except Exception as e:
            logger.error(f"Ошибка при отправке файла в Telegram: {str(e)}")
            return False