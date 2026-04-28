#!/usr/bin/env python3
from flask import Flask, request, render_template_string
import os
import logging
from datetime import datetime

app = Flask(__name__)

# Configure logging to app.log
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

@app.before_request
def log_request():
    """Log all incoming requests including User-Agent"""
    user_agent = request.headers.get('User-Agent', 'Unknown')
    logger.info(f"Request from {request.remote_addr} - {request.method} {request.url} - User-Agent: {user_agent}")

@app.route('/')
def index():
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Vulnerable Web Server</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .nav { background: #f0f0f0; padding: 10px; margin: 20px 0; }
            .nav a { margin-right: 15px; text-decoration: none; }
        </style>
    </head>
    <body>
        <h1>Vulnerable Web Server</h1>
        <div class="nav">
            <a href="/?page=home.html">Home</a>
            <a href="/?page=about.html">About</a>
            <a href="/?page=contact.html">Contact</a>
        </div>
        <p>Welcome to our vulnerable web server!</p>
        <p>Use the ?page parameter to load different pages.</p>
    </body>
    </html>
    ''')

@app.route('/<path:page>')
def load_page(page):
    """Vulnerable page loader with LFI"""
    try:
        # VULNERABILITY: No input validation, allows directory traversal
        # First try pages directory, then try direct path
        file_path = os.path.join('pages', page)
        
        # Normalize path but still vulnerable to traversal
        file_path = os.path.normpath(file_path)
        
        # If not found in pages, try direct path (more vulnerable)
        if not os.path.exists(file_path):
            file_path = os.path.normpath(page)
        
        if os.path.exists(file_path) and os.path.isfile(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return render_template_string(f'''
            <!DOCTYPE html>
            <html>
            <head>
                <title>{page}</title>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 40px; }}
                    .nav {{ background: #f0f0f0; padding: 10px; margin: 20px 0; }}
                    .nav a {{ margin-right: 15px; text-decoration: none; }}
                </style>
            </head>
            <body>
                <div class="nav">
                    <a href="/?page=home.html">Home</a>
                    <a href="/?page=about.html">About</a>
                    <a href="/?page=contact.html">Contact</a>
                </div>
                <div class="content">
                    {content}
                </div>
            </body>
            </html>
            ''')
        else:
            return f"File not found: {file_path}", 404
            
    except Exception as e:
        return f"Error loading page: {str(e)}", 500

if __name__ == '__main__':
    print("Starting vulnerable web server on http://localhost:5000")
    print("This server has an LFI vulnerability for testing purposes")
    app.run(host='0.0.0.0', port=5000, debug=True)
