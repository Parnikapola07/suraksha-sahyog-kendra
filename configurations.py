import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-ssk'
    DEBUG = True
    APP_NAME = "Suraksha Sahyog Kendra"
    SQLALCHEMY_DATABASE_URI = 'sqlite:///ssk.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
