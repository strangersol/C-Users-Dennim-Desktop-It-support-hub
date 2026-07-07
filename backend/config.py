import os
from datetime import datetime

class Config:
    """Конфигурация приложения"""
    
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_ENV') == 'development'
    
    # Telegram
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
    TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')
    
    # Admin
    ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin123')
    
    # Database
    DATABASE_FILE = os.getenv('DATABASE_FILE', 'tickets.xlsx')
    UPLOADS_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'uploads')
    LOGS_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'logs')
    
    # File upload
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 5242880))  # 5MB
    ALLOWED_EXTENSIONS = set(os.getenv('ALLOWED_EXTENSIONS', 'jpg,jpeg,png,pdf,txt,log').split(','))
    
    # Ensure folders exist
    os.makedirs(UPLOADS_FOLDER, exist_ok=True)
    os.makedirs(LOGS_FOLDER, exist_ok=True)