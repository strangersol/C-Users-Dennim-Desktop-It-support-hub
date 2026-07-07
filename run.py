import os
import sys

# Меняем директорию на корневую папку проекта
root_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(root_dir)
sys.path.insert(0, root_dir)
sys.path.insert(0, os.path.join(root_dir, 'backend'))

# Устанавливаем переменные окружения
os.environ['PYTHONPATH'] = os.path.join(root_dir, 'backend')

if __name__ == '__main__':
    # Импортируем приложение
    from backend.app import app, logger
    
    print("\n" + "="*50)
    print("🚀 Запуск IT-Support Hub")
    print("="*50)
    print("📍 Веб-форма: http://localhost:5000")
    print("🔐 Админ-панель: http://localhost:5000/admin")
    print("👤 Логин: admin")
    print("🔑 Пароль: admin123")
    print("="*50 + "\n")
    
    logger.info('Starting IT-Support Hub server')
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )