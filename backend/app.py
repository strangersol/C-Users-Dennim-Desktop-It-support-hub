import os
import sys
import json
import logging
from datetime import datetime
from functools import wraps
from dotenv import load_dotenv

from flask import Flask, render_template, request, jsonify, session, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename

# Загружаем переменные окружения
load_dotenv()

# Получаем путь к текущей папке backend
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

# Теперь импортируем с правильным путем
from config import Config
from database import TicketDatabase
from telegram_bot import TelegramBot

app = Flask(__name__, template_folder='../frontend', static_folder='../frontend')
app.config.from_object(Config)
CORS(app)

db = TicketDatabase(Config.DATABASE_FILE)
telegram = TelegramBot()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(Config.LOGS_FOLDER, 'app.log')),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

translations = {}
for lang in ['uk', 'ru', 'en']:
    lang_file = os.path.join(os.path.dirname(__file__), f'languages/{lang}.json')
    with open(lang_file, 'r', encoding='utf-8') as f:
        translations[lang] = json.load(f)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function

def get_lang():
    lang = request.args.get('lang') or request.form.get('lang') or 'ru'
    return lang if lang in translations else 'ru'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/translations/<lang>')
def get_translations(lang):
    if lang not in translations:
        lang = 'ru'
    return jsonify(translations[lang])

@app.route('/api/ticket', methods=['POST'])
def create_ticket():
    try:
        lang = get_lang()
        
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        company = request.form.get('company', '').strip()
        department = request.form.get('department', '').strip()
        description = request.form.get('description', '').strip()
        logs = request.form.get('logs', '').strip()
        
        if not all([email, phone, description]):
            logger.warning('Validation error: insufficient data')
            return jsonify({
                'success': False,
                'message': translations[lang]['messages']['validation_error']
            }), 400
        
        if '@' not in email:
            return jsonify({
                'success': False,
                'message': 'Invalid email format'
            }), 400
        
        photo_file = None
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename and allowed_file(file.filename):
                try:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = secure_filename(f"{timestamp}_{file.filename}")
                    filepath = os.path.join(Config.UPLOADS_FOLDER, filename)
                    
                    if len(file.getvalue()) > Config.MAX_FILE_SIZE:
                        return jsonify({
                            'success': False,
                            'message': translations[lang]['messages']['file_error']
                        }), 400
                    
                    file.save(filepath)
                    photo_file = filename
                    logger.info(f'File saved: {filename}')
                except Exception as e:
                    logger.error(f'File save error: {str(e)}')
                    return jsonify({
                        'success': False,
                        'message': translations[lang]['messages']['file_error']
                    }), 400
        
        ticket_data = {
            'email': email,
            'phone': phone,
            'company': company,
            'department': department,
            'description': description,
            'logs': logs,
            'photo_file': photo_file,
            'notes': f'Language: {lang}'
        }
        
        ticket_id = db.add_ticket(ticket_data)
        
        telegram_sent = False
        if telegram.is_configured():
            telegram_sent = telegram.send_ticket_notification(ticket_data, ticket_id)
            if photo_file and telegram_sent:
                file_path = os.path.join(Config.UPLOADS_FOLDER, photo_file)
                telegram.send_file(file_path, f'Photo for ticket #{ticket_id}')
        
        logger.info(f'Ticket #{ticket_id} created from {email}')
        
        return jsonify({
            'success': True,
            'ticket_id': ticket_id,
            'message': translations[lang]['messages']['success'] % ticket_id
        }), 201
    
    except Exception as e:
        logger.error(f'Ticket creation error: {str(e)}')
        lang = get_lang()
        return jsonify({
            'success': False,
            'message': translations[lang]['messages']['error']
        }), 500

@app.route('/admin')
def admin_login_page():
    return render_template('admin.html')

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')
    
    if username == Config.ADMIN_USERNAME and password == Config.ADMIN_PASSWORD:
        session['admin_logged_in'] = True
        session['username'] = username
        logger.info(f'Admin logged in: {username}')
        return jsonify({'success': True}), 200
    else:
        logger.warning(f'Failed login attempt: {username}')
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

@app.route('/api/admin/logout', methods=['POST'])
@login_required
def admin_logout():
    session.clear()
    logger.info('Admin logged out')
    return jsonify({'success': True}), 200

@app.route('/api/admin/tickets', methods=['GET'])
@login_required
def get_tickets():
    status_filter = request.args.get('status', '')
    tickets = db.get_all_tickets()
    
    if status_filter:
        tickets = [t for t in tickets if t['status'] == status_filter]
    
    return jsonify(tickets), 200

@app.route('/api/admin/ticket/<int:ticket_id>', methods=['GET'])
@login_required
def get_ticket(ticket_id):
    ticket = db.get_ticket_by_id(ticket_id)
    if not ticket:
        return jsonify({'error': 'Ticket not found'}), 404
    return jsonify(ticket), 200

@app.route('/api/admin/ticket/<int:ticket_id>/status', methods=['PUT'])
@login_required
def update_ticket_status(ticket_id):
    data = request.get_json()
    status = data.get('status', '')
    
    if status not in ['open', 'in_progress', 'closed']:
        return jsonify({'error': 'Invalid status'}), 400
    
    success = db.update_ticket_status(ticket_id, status)
    
    if success:
        logger.info(f'Ticket #{ticket_id} status updated: {status}')
        if telegram.is_configured():
            telegram.send_status_update(ticket_id, status)
        return jsonify({'success': True}), 200
    else:
        return jsonify({'error': 'Ticket not found'}), 404

@app.route('/api/admin/ticket/<int:ticket_id>', methods=['DELETE'])
@login_required
def delete_ticket(ticket_id):
    success = db.delete_ticket(ticket_id)
    
    if success:
        logger.info(f'Ticket #{ticket_id} deleted')
        return jsonify({'success': True}), 200
    else:
        return jsonify({'error': 'Ticket not found'}), 404

@app.route('/api/admin/file/<filename>', methods=['GET'])
@login_required
def download_file(filename):
    try:
        filepath = os.path.join(Config.UPLOADS_FOLDER, secure_filename(filename))
        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found'}), 404
        return send_file(filepath, as_attachment=True)
    except Exception as e:
        logger.error(f'File download error: {str(e)}')
        return jsonify({'error': 'Error downloading file'}), 500

@app.route('/api/admin/stats', methods=['GET'])
@login_required
def get_stats():
    tickets = db.get_all_tickets()
    stats = {
        'total': len(tickets),
        'open': len([t for t in tickets if t['status'] == 'open']),
        'in_progress': len([t for t in tickets if t['status'] == 'in_progress']),
        'closed': len([t for t in tickets if t['status'] == 'closed'])
    }
    return jsonify(stats), 200

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(error):
    logger.error(f'Server error: {str(error)}')
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    logger.info('Starting IT-Support Hub')
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=app.config['DEBUG']
    )