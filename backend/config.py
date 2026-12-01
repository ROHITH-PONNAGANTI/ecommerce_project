import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secure-secret-key-change-this')
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'your_mysql_password')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'store_database')
