import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'examedge-super-secret-key-2026'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///database.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static/uploads')