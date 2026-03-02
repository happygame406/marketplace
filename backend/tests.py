import requests
import json
import time

BASE_URL = 'http://localhost:5000/api'

def run_tests():
    print("=" * 50)
    print("ЗАПУСК ТЕСТОВ")
    print("=" * 50)
    
    # Тест 1: Получение товаров
    try:
        response = requests.get(f'{BASE_URL}/products')
        if response.status_code == 200:
            data = response.json()
            print("✅ GET /products - OK")
            print(f"   Найдено товаров: {data['total']}")
        else:
            print("❌ GET /products - Ошибка")
    except Exception as e:
        print(f"❌ GET /products - {e}")
    
    # Тест 2: Поиск товаров
    try:
        response = requests.get(f'{BASE_URL}/products?q=телефон')
        if response.status_code == 200:
            print("✅ Поиск товаров - OK")
        else:
            print("❌ Поиск товаров - Ошибка")
    except Exception as e:
        print(f"❌ Поиск товаров - {e}")
    
    # Тест 3: Фильтр по цене
    try:
        response = requests.get(f'{BASE_URL}/products?min_price=2000&max_price=8000')
        if response.status_code == 200:
            print("✅ Фильтр по цене - OK")
        else:
            print("❌ Фильтр по цене - Ошибка")
    except Exception as e:
        print(f"❌ Фильтр по цене - {e}")
    
    # Тест 4: Сортировка
    try:
        response = requests.get(f'{BASE_URL}/products?sort=price_asc')
        if response.status_code == 200:
            print("✅ Сортировка - OK")
        else:
            print("❌ Сортировка - Ошибка")
    except Exception as e:
        print(f"❌ Сортировка - {e}")
    
    # Тест 5: Регистрация
    try:
        import random
        email = f"test{random.randint(1000, 9999)}@test.com"
        user_data = {
            'name': 'Тестовый User',
            'email': email,
            'password': '123456'
        }
        response = requests.post(f'{BASE_URL}/register', json=user_data)
        if response.status_code in [200, 201]:
            print("✅ Регистрация - OK")
        else:
            print("❌ Регистрация - Ошибка")
    except Exception as e:
        print(f"❌ Регистрация - {e}")
    
    # Тест 6: Вход
    try:
        user_data = {
            'email': 'test@test.com',
            'password': '123456'
        }
        response = requests.post(f'{BASE_URL}/login', json=user_data)
        if response.status_code == 200:
            print("✅ Вход - OK")
        else:
            print("❌ Вход - Ошибка")
    except Exception as e:
        print(f"❌ Вход - {e}")
    
    print("=" * 50)
    print("ТЕСТЫ ЗАВЕРШЕНЫ")
    print("=" * 50)

if __name__ == '__main__':
    print("Убедитесь, что сервер запущен на порту 5000")
    time.sleep(2)
    run_tests()