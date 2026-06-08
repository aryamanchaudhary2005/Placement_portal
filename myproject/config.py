import os

folder = os.path.abspath(os.path.dirname(__file__))

SECRET_KEY = 'mykey12345'
DB_URI = 'sqlite:///' + os.path.join(folder, 'database', 'data.db')
UPLOAD_PATH = os.path.join(folder, 'static', 'uploads')
MAX_SIZE = 5 * 1024 * 1024
ALLOWED = {'pdf', 'doc', 'docx'}
