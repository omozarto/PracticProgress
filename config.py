import os

# Секретный ключ 
SECRET_KEY = os.environ.get('SECRET_KEY', 'super-secret-key-for-practice-12345')

# Данные СисАдмина (отдельно от бд)
ADMIN_LOGIN = "superadmin"
ADMIN_PASSWORD = "admin123"