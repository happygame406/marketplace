from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Импортируем модели, чтобы они были доступны
from models import User, Product

db = SQLAlchemy()

def init_db(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()
        # Добавляем тестового пользователя и товары, если их нет
        if User.query.count() == 0:
            create_test_data()

def create_test_data():
    # Создаем тестового пользователя
    test_user = User(
        name='Тестовый User',
        email='test@test.com'
    )
    test_user.set_password('123456')
    db.session.add(test_user)
    
    # Создаем 5 тестовых товаров
    products = [
        Product(name='Билет на остров Эпштейна', description='Проведи время с кайфом', price=15000, category='Путишествия'),
        Product(name='Бррр Бррр Патапим', description='Твой надёжный деревянный друг', price=5000, category='Игрушки'),
        Product(name='Довганик', description='Друг надёжней Бррр Брр Патапима', price=2000, category='Игрушки'),
        Product(name='', description='Удобные кроссовки для бега', price=8000, category='Обувь'),
        Product(name='Рюкзак', description='Рюкзак для ноутбука 15 дюймов', price=3000, category='Аксессуары')
    ]
    
    for product in products:
        db.session.add(product)
    
    db.session.commit()
    print("Тестовые данные успешно добавлены!")