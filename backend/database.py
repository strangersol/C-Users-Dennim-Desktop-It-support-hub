import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from datetime import datetime
import os
from config import Config
import logging

logger = logging.getLogger(__name__)

class TicketDatabase:
    """Работа с Excel базой данных заявок"""
    
    def __init__(self, filename=None):
        self.filename = filename or Config.DATABASE_FILE
        self.ensure_database_exists()
    
    def ensure_database_exists(self):
        """Создаёт базу данных если её нет"""
        if not os.path.exists(self.filename):
            self.create_new_database()
    
    def create_new_database(self):
        """Создаёт новый Excel файл с заголовками"""
        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Tickets"
            
            headers = [
                "ID", "Дата создания", "Статус", "Email", 
                "Телефон", "Компания", "Отдел", "Описание", 
                "Логи", "Файл фото", "Telegram", "Примечания"
            ]
            
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=11)
            border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.fill = header_fill
                cell.font = header_font
                cell.border = border
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            
            ws.column_dimensions['A'].width = 8
            ws.column_dimensions['B'].width = 15
            ws.column_dimensions['C'].width = 12
            ws.column_dimensions['D'].width = 20
            ws.column_dimensions['E'].width = 15
            ws.column_dimensions['F'].width = 15
            ws.column_dimensions['G'].width = 15
            ws.column_dimensions['H'].width = 30
            ws.column_dimensions['I'].width = 30
            ws.column_dimensions['J'].width = 20
            ws.column_dimensions['K'].width = 10
            ws.column_dimensions['L'].width = 20
            
            ws.freeze_panes = "A2"
            
            wb.save(self.filename)
            logger.info(f"Создана новая база данных: {self.filename}")
        except Exception as e:
            logger.error(f"Ошибка при создании базы данных: {str(e)}")
            raise
    
    def get_next_ticket_id(self):
        """Возвращает следующий ID заявки"""
        try:
            wb = openpyxl.load_workbook(self.filename)
            ws = wb.active
            
            last_id = 0
            for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=1):
                if row[0].value:
                    try:
                        last_id = int(row[0].value)
                    except:
                        pass
            
            return last_id + 1
        except Exception as e:
            logger.error(f"Ошибка при получении ID: {str(e)}")
            return 1
    
    def add_ticket(self, ticket_data):
        """Добавляет новую заявку в базу"""
        try:
            wb = openpyxl.load_workbook(self.filename)
            ws = wb.active
            
            ticket_id = self.get_next_ticket_id()
            created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            row_data = [
                ticket_id,
                created_date,
                "open",
                ticket_data.get('email', ''),
                ticket_data.get('phone', ''),
                ticket_data.get('company', ''),
                ticket_data.get('department', ''),
                ticket_data.get('description', ''),
                ticket_data.get('logs', ''),
                ticket_data.get('photo_file', ''),
                "✓" if ticket_data.get('telegram_sent') else "",
                ticket_data.get('notes', '')
            ]
            
            next_row = ws.max_row + 1
            for col, value in enumerate(row_data, 1):
                cell = ws.cell(row=next_row, column=col, value=value)
                cell.alignment = Alignment(wrap_text=True, vertical="top")
            
            wb.save(self.filename)
            logger.info(f"Добавлена заявка #{ticket_id}")
            return ticket_id
        except Exception as e:
            logger.error(f"Ошибка при добавлении заявки: {str(e)}")
            raise
    
    def get_all_tickets(self):
        """Получает все заявки"""
        try:
            wb = openpyxl.load_workbook(self.filename)
            ws = wb.active
            
            tickets = []
            for row in ws.iter_rows(min_row=2, values_only=False):
                if row[0].value is None:
                    continue
                
                ticket = {
                    'id': row[0].value,
                    'created_date': row[1].value,
                    'status': row[2].value,
                    'email': row[3].value,
                    'phone': row[4].value,
                    'company': row[5].value,
                    'department': row[6].value,
                    'description': row[7].value,
                    'logs': row[8].value,
                    'photo_file': row[9].value,
                    'telegram': row[10].value,
                    'notes': row[11].value
                }
                tickets.append(ticket)
            
            return tickets
        except Exception as e:
            logger.error(f"Ошибка при получении заявок: {str(e)}")
            return []
    
    def get_ticket_by_id(self, ticket_id):
        """Получает заявку по ID"""
        try:
            wb = openpyxl.load_workbook(self.filename)
            ws = wb.active
            
            for row in ws.iter_rows(min_row=2, values_only=False):
                if row[0].value == ticket_id:
                    return {
                        'id': row[0].value,
                        'created_date': row[1].value,
                        'status': row[2].value,
                        'email': row[3].value,
                        'phone': row[4].value,
                        'company': row[5].value,
                        'department': row[6].value,
                        'description': row[7].value,
                        'logs': row[8].value,
                        'photo_file': row[9].value,
                        'telegram': row[10].value,
                        'notes': row[11].value
                    }
            return None
        except Exception as e:
            logger.error(f"Ошибка при получении заявки: {str(e)}")
            return None
    
    def update_ticket_status(self, ticket_id, status):
        """Обновляет статус заявки"""
        try:
            wb = openpyxl.load_workbook(self.filename)
            ws = wb.active
            
            for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
                if row[0].value == ticket_id:
                    row[2].value = status
                    wb.save(self.filename)
                    logger.info(f"Обновлён статус заявки #{ticket_id}: {status}")
                    return True
            
            return False
        except Exception as e:
            logger.error(f"Ошибка при обновлении статуса: {str(e)}")
            return False
    
    def delete_ticket(self, ticket_id):
        """Удаляет заявку"""
        try:
            wb = openpyxl.load_workbook(self.filename)
            ws = wb.active
            
            for idx, row in enumerate(ws.iter_rows(min_row=2, max_row=ws.max_row), 2):
                if row[0].value == ticket_id:
                    ws.delete_rows(idx, 1)
                    wb.save(self.filename)
                    logger.info(f"Удалена заявка #{ticket_id}")
                    return True
            
            return False
        except Exception as e:
            logger.error(f"Ошибка при удалении заявки: {str(e)}")
            return False