from flask import Flask, request, jsonify, session
from flask_cors import CORS
import sqlite3
import hashlib
import os
from functools import wraps
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'super-secret-key-123'
CORS(app, supports_credentials=True)

# Путь к БД
DB_PATH = 'marketplace.db'

# Инициализация БД
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Создаем таблицу пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Создаем таблицу товаров с полем image_url
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            category TEXT,
            image_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Проверяем, есть ли тестовый пользователь
    cursor.execute("SELECT * FROM users WHERE email = 'test@test.com'")
    if not cursor.fetchone():
        password_hash = hashlib.sha256('123456'.encode()).hexdigest()
        cursor.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ('Тестовый User', 'test@test.com', password_hash)
        )
        print("Добавлен тестовый пользователь")
    
    # Проверяем, есть ли тестовые товары
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        # Добавляем товары с реальными URL картинок
        products = [
            # Путешествия
            ('Билет на остров Эпштейна', 'Проведи время с кайфом', 1000000, 'Путешествия', 'https://s0.rbk.ru/v6_top_pics/resized/600xH/media/img/8/99/347708246915998.webp'),
            ('Билет до Кавказа', 'Чем выше горы тем ниже приоры', 20000, 'Путешествия', 'https://imcdn.bolshayastrana.com/940x00/7598ffd2e33e025ce77e522d3af6db143744116925d2b66fe030a5499e8cdaf5.jpeg'),
            
            # Игрушки
            ('ТунТунТун Захур', 'ТунТунТунТунТунТунТунТунТунТунТунТунТунТунТун', 6500, 'Игрушки', 'https://ir.ozone.ru/s3/multimedia-1-1/c1000/7573274245.jpg'),
            ('Лариили Ларила', 'Слонокактус', 6500, 'Игрушки', 'https://avatars.mds.yandex.net/get-mpic/15406152/2a00000196f40873f3b4467061f6bf38b819/orig'),
            
            # Животные
            ('Коала', 'Баря фу...', 8999, 'Животные', 'https://i.redd.it/oykwujt52zw21.png'),
            ('Спирит Брейкер', 'Я, короче, всегда, такой, ну я плохо играю, да? И меня используют, как это, типа, давай, он такой, с разбегу и... А, Spirit Breaker', 5499, 'Животные', 'https://images.meme-arsenal.com/1b7280ad368371b500bbac6527b09425.jpg'),
        ]
        
        for product in products:
            cursor.execute(
                "INSERT INTO products (name, description, price, category, image_url) VALUES (?, ?, ?, ?, ?)",
                product
            )
        
        print(f"Добавлено товаров: {len(products)}")
    
    conn.commit()
    conn.close()
    print("База данных инициализирована!")

# Вспомогательные функции для работы с БД
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Декоратор для проверки авторизации
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Требуется авторизация'}), 401
        return f(*args, **kwargs)
    return decorated_function

# Эндпоинты для пользователей
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    
    if not all(k in data for k in ['name', 'email', 'password']):
        return jsonify({'error': 'Заполните все поля'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Проверяем, существует ли пользователь
    cursor.execute("SELECT * FROM users WHERE email = ?", (data['email'],))
    if cursor.fetchone():
        conn.close()
        return jsonify({'error': 'Email уже используется'}), 400
    
    # Добавляем пользователя
    password_hash = hash_password(data['password'])
    cursor.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        (data['name'], data['email'], password_hash)
    )
    conn.commit()
    
    user_id = cursor.lastrowid
    conn.close()
    
    return jsonify({
        'message': 'Регистрация успешна',
        'user': {'id': user_id, 'name': data['name'], 'email': data['email']}
    }), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM users WHERE email = ?", (data.get('email'),))
    user = cursor.fetchone()
    conn.close()
    
    if user and user['password_hash'] == hash_password(data.get('password')):
        session['user_id'] = user['id']
        return jsonify({
            'message': 'Вход выполнен',
            'user': {'id': user['id'], 'name': user['name'], 'email': user['email']}
        })
    
    return jsonify({'error': 'Неверный email или пароль'}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    return jsonify({'message': 'Выход выполнен'})

@app.route('/api/me', methods=['GET'])
def get_current_user():
    if 'user_id' in session:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, email FROM users WHERE id = ?", (session['user_id'],))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return jsonify({'user': {'id': user['id'], 'name': user['name'], 'email': user['email']}})
    
    return jsonify({'user': None})

# Эндпоинты для товаров
@app.route('/api/products', methods=['GET'])
def get_products():
    try:
        # Параметры запроса
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)
        q = request.args.get('q', '')
        min_price = request.args.get('min_price', type=float)
        max_price = request.args.get('max_price', type=float)
        sort = request.args.get('sort', '')
        
        conn = get_db()
        cursor = conn.cursor()
        
        # Базовый запрос
        query = "SELECT * FROM products WHERE 1=1"
        params = []
        
        # Поиск по названию
        if q:
            query += " AND (name LIKE ? OR description LIKE ?)"
            params.append(f'%{q}%')
            params.append(f'%{q}%')
        
        # Фильтр по цене
        if min_price is not None:
            query += " AND price >= ?"
            params.append(min_price)
        if max_price is not None:
            query += " AND price <= ?"
            params.append(max_price)
        
        # Сортировка
        if sort == 'price_asc':
            query += " ORDER BY price ASC"
        elif sort == 'price_desc':
            query += " ORDER BY price DESC"
        elif sort == 'name_asc':
            query += " ORDER BY name ASC"
        
        # Получаем общее количество
        count_query = query.replace("SELECT *", "SELECT COUNT(*) as count")
        cursor.execute(count_query, params)
        total = cursor.fetchone()['count']
        
        # Пагинация
        query += " LIMIT ? OFFSET ?"
        params.append(page_size)
        params.append((page - 1) * page_size)
        
        cursor.execute(query, params)
        products = cursor.fetchall()
        conn.close()
        
        # Преобразуем в список словарей
        products_list = []
        for p in products:
            products_list.append({
                'id': p['id'],
                'name': p['name'],
                'description': p['description'],
                'price': p['price'],
                'category': p['category'],
                'image_url': p['image_url'] if p['image_url'] else 'https://via.placeholder.com/200x200?text=Нет+фото'
            })
        
        return jsonify({
            'data': products_list,
            'total': total,
            'page': page,
            'page_size': page_size,
            'pages': (total + page_size - 1) // page_size
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()
    
    if not product:
        conn.close()
        return jsonify({'error': 'Товар не найден'}), 404
    
    # Получаем рекомендуемые товары (из той же категории)
    cursor.execute(
        "SELECT * FROM products WHERE category = ? AND id != ? ORDER BY RANDOM() LIMIT 4",
        (product['category'], product_id)
    )
    recommended = cursor.fetchall()
    conn.close()
    
    # Преобразуем товар в словарь
    product_dict = {
        'id': product['id'],
        'name': product['name'],
        'description': product['description'],
        'price': product['price'],
        'category': product['category'],
        'image_url': product['image_url'] if product['image_url'] else 'https://via.placeholder.com/400x400?text=Нет+фото'
    }
    
    # Преобразуем рекомендуемые товары
    recommended_list = []
    for r in recommended:
        recommended_list.append({
            'id': r['id'],
            'name': r['name'],
            'price': r['price'],
            'image_url': r['image_url'] if r['image_url'] else 'https://via.placeholder.com/200x200?text=Нет+фото'
        })
    
    return jsonify({
        'product': product_dict,
        'recommended': recommended_list
    })

# Эндпоинт для добавления нового товара (для админа)
@app.route('/api/products', methods=['POST'])
@login_required
def create_product():
    data = request.json
    
    required_fields = ['name', 'price']
    if not all(k in data for k in required_fields):
        return jsonify({'error': 'Заполните обязательные поля'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute(
        """INSERT INTO products (name, description, price, category, image_url) 
           VALUES (?, ?, ?, ?, ?)""",
        (data['name'], data.get('description', ''), data['price'], 
         data.get('category', 'Разное'), data.get('image_url', ''))
    )
    conn.commit()
    product_id = cursor.lastrowid
    conn.close()
    
    return jsonify({'message': 'Товар добавлен', 'id': product_id}), 201

if __name__ == '__main__':
    # Удаляем старую БД если хотим пересоздать
    # if os.path.exists(DB_PATH):
    #     os.remove(DB_PATH)
    #     print("Старая БД удалена")
    
    init_db()
    print("Сервер запущен на http://localhost:5000")
    app.run(debug=True, port=5000)