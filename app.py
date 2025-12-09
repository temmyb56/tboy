from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import re
import logging

app = Flask(__name__)
CORS(app, origins=['*'], allow_headers=['Content-Type'], methods=['GET', 'POST', 'OPTIONS'])

# Email configuration from environment variables
EMAIL_ADDRESS = os.environ.get('EMAIL_ADDRESS', 'ocooper830@gmail.com')
EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD', 'vgyqpnzyidhqclvo')
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 465

EMAIL_PATTERN = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
email_executor = ThreadPoolExecutor(max_workers=5)

tickets = []
ticket_counter = 100000

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/')
def serve_index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

def send_email_task(ticket_data):
    try:
        email_content = f"""Hello {ticket_data['full_name']}!

Your Conference Ticket is Ready!

Ticket Details:
- Ticket Number: {ticket_data['ticket_number']}
- Name: {ticket_data['full_name']}
- Username: @{ticket_data['github_username']}
- Date: {ticket_data['date']}
- Location: {ticket_data['location']}

Please keep this email as confirmation.

Conference Team"""

        msg = MIMEMultipart()
        msg.attach(MIMEText(email_content, 'plain'))
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = ticket_data['email']
        msg['Subject'] = f"Conference Ticket {ticket_data['ticket_number']} Ready!"

        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, timeout=30) as server:
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.sendmail(EMAIL_ADDRESS, ticket_data['email'], msg.as_string())
        
        logger.info(f"Email sent to {ticket_data['email']}")
    except Exception as e:
        logger.error(f"Email send failed: {e}")

@app.route('/api/generate-ticket', methods=['POST', 'OPTIONS'])
def generate_ticket():
    if request.method == 'OPTIONS':
        return '', 200
    
    global ticket_counter
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400
        
        required = ['full_name', 'email', 'github_username', 'avatar_base64']
        for field in required:
            if not data.get(field):
                return jsonify({'status': 'error', 'message': f'Missing {field}'}), 400
        
        if not re.match(EMAIL_PATTERN, data['email']):
            return jsonify({'status': 'error', 'message': 'Invalid email'}), 400
        
        ticket_number = f"TKT-{str(ticket_counter).zfill(6)}"
        ticket_counter += 1
        
        user_tz = data.get('timezone', 'UTC')
        locations = {
            'America/New_York': 'New York, NY',
            'America/Los_Angeles': 'Los Angeles, CA',
            'Europe/London': 'London, UK'
        }
        
        ticket_data = {
            'ticket_number': ticket_number,
            'full_name': data['full_name'],
            'email': data['email'],
            'github_username': data['github_username'].replace('@', ''),
            'avatar_base64': data['avatar_base64'],
            'location': locations.get(user_tz, 'Military Base'),
            'date': 'Jan 31, 2025',
            'created_at': datetime.now(timezone.utc).isoformat()
        }
        
        tickets.append(ticket_data)
        email_executor.submit(send_email_task, ticket_data)
        
        return jsonify({
            'status': 'success',
            'ticket': ticket_data,
            'message': 'Ticket generated'
        })
    
    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/tickets', methods=['GET'])
def get_tickets():
    sanitized = [{
        'ticket_number': t['ticket_number'],
        'full_name': t['full_name'],
        'github_username': t['github_username'],
        'location': t['location'],
        'date': t['date']
    } for t in tickets]
    return jsonify({'tickets': sanitized})

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
