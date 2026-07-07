# 🔧 IT-Support Hub

**Полнофункциональная система приёма заявок в техподдержку**

## ✨ Основные возможности

✅ **Многоязычность** - Украинский, Русский, Английский  
✅ **Веб-интерфейс** - Работает с любого ПК через браузер  
✅ **Загрузка файлов** - Фото, логи, документы  
✅ **Telegram интеграция** - Моментальные уведомления  
✅ **Панель администратора** - Управление заявками  
✅ **Excel база данных** - Все заявки в tickets.xlsx  
✅ **Безопасность** - Аутентификация администратора  
✅ **Логирование** - Полные логи операций  

## 🚀 Быстрый старт

### Требования
- Python 3.8+
- pip

### Установка

```bash
# Клонировать репозиторий
git clone https://github.com/strangersol/C-Users-Dennim-Desktop-It-support-hub.git
cd C-Users-Dennim-Desktop-It-support-hub

# Создать виртуальное окружение
python -m venv venv

# Активировать окружение
# На Windows:
venv\Scripts\activate
# На Mac/Linux:
source venv/bin/activate

# Установить зависимости
pip install -r requirements.txt

# Скопировать конфигурацию
cp .env.example .env

# Запустить приложение
python backend/app.py
```

### Доступ

- **Веб-форма**: http://localhost:5000
- **Админ-панель**: http://localhost:5000/admin
- **Учётные данные**: admin / admin123

## 🔑 Конфигурация Telegram

1. **Создать бота** через @BotFather
2. **Получить Chat ID**
3. **Обновить .env**:
   ```
   TELEGRAM_BOT_TOKEN=ваш_токен
   TELEGRAM_CHAT_ID=ваш_chat_id
   ```

## 📊 База данных

Автоматически создаётся `tickets.xlsx` с полями:
- ID заявки
- Дата создания
- Статус (Open/In Progress/Closed)
- Email, телефон, компания, отдел
- Описание и логи
- Загруженные файлы

## 🌐 Развёртывание

### На Linux сервере

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app
```

### С Docker

```bash
docker build -t it-support-hub .
docker run -p 5000:5000 it-support-hub
```

## 📁 Структура проекта

```
IT-support-hub/
├── backend/
│   ├── app.py              # Flask приложение
│   ├── config.py           # Конфигурация
│   ├── database.py         # Excel БД
│   ├── telegram_bot.py     # Telegram интеграция
│   └── languages/          # Переводы
├── frontend/
│   ├── index.html          # Главная страница
│   ├── admin.html          # Админ-панель
│   ├── styles.css          # Стили
│   ├── script.js           # JavaScript
│   └── admin.js            # Admin JS
├── uploads/                # Загруженные файлы
├── logs/                   # Логи
└── requirements.txt        # Зависимости
```

## 📞 API

### Публичные
```
POST   /api/ticket              # Создать заявку
GET    /api/translations/<lang> # Получить переводы
```

### Администратор
```
POST   /api/admin/login         # Вход
POST   /api/admin/logout        # Выход
GET    /api/admin/tickets       # Получить заявки
GET    /api/admin/ticket/<id>   # Получить заявку
PUT    /api/admin/ticket/<id>/status  # Обновить статус
DELETE /api/admin/ticket/<id>   # Удалить заявку
GET    /api/admin/stats         # Статистика
GET    /api/admin/file/<name>   # Скачать файл
```

## 🔒 Безопасность

- Все пароли в переменных окружения
- Валидация входных данных
- CORS защита
- Логирование всех операций

## 📝 Логирование

Логи сохраняются в `logs/app.log`

## 👨‍💻 Автор

[@strangersol](https://github.com/strangersol)

## 📄 Лицензия

MIT License

---

**Статус**: ✅ Полностью функционален