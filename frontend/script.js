const API_URL = 'http://localhost:5000/api';
let currentPage = 1;
let totalPages = 1;
let isLoading = false;
let searchTimeout = null;

// Кэшируем элементы DOM
const elements = {
    loading: null,
    error: null,
    products: null,
    pagination: null,
    search: null,
    minPrice: null,
    maxPrice: null,
    sort: null
};

// Инициализация при загрузке
document.addEventListener('DOMContentLoaded', function() {
    // Кэшируем элементы
    elements.loading = document.getElementById('loading');
    elements.error = document.getElementById('error');
    elements.products = document.getElementById('products');
    elements.pagination = document.getElementById('pagination');
    elements.search = document.getElementById('search');
    elements.minPrice = document.getElementById('minPrice');
    elements.maxPrice = document.getElementById('maxPrice');
    elements.sort = document.getElementById('sort');
    
    checkAuth();
    
    if (window.location.pathname.includes('index.html') || 
        window.location.pathname === '/' || 
        window.location.pathname.endsWith('index.html')) {
        loadProducts();
    }
    
    if (window.location.pathname.includes('product.html')) {
        loadProductDetail();
    }
});

// Авторизация
async function checkAuth() {
    try {
        const response = await fetch(`${API_URL}/me`, {
            credentials: 'include'
        });
        const data = await response.json();
        
        if (data.user) {
            const loginBtn = document.querySelector('.auth-buttons button:nth-child(1)');
            const registerBtn = document.querySelector('.auth-buttons button:nth-child(2)');
            const logoutBtn = document.getElementById('logoutBtn');
            const userInfo = document.getElementById('userInfo');
            
            if (loginBtn) loginBtn.style.display = 'none';
            if (registerBtn) registerBtn.style.display = 'none';
            if (logoutBtn) logoutBtn.style.display = 'inline-block';
            if (userInfo) userInfo.textContent = `Привет, ${data.user.name}!`;
        }
    } catch (error) {
        console.error('Ошибка авторизации:', error);
    }
}

// Модальные окна
function showLoginForm() {
    const modal = document.getElementById('loginModal');
    if (modal) modal.style.display = 'block';
}

function showRegisterForm() {
    const modal = document.getElementById('registerModal');
    if (modal) modal.style.display = 'block';
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) modal.style.display = 'none';
}

// Закрытие по клику вне модального окна
window.onclick = function(event) {
    const loginModal = document.getElementById('loginModal');
    const registerModal = document.getElementById('registerModal');
    
    if (event.target === loginModal) loginModal.style.display = 'none';
    if (event.target === registerModal) registerModal.style.display = 'none';
}

// Логин
async function login(event) {
    event.preventDefault();
    
    const email = document.getElementById('loginEmail')?.value;
    const password = document.getElementById('loginPassword')?.value;
    
    if (!email || !password) {
        alert('Заполните все поля');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/login`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ email, password }),
            credentials: 'include'
        });
        
        const result = await response.json();
        
        if (response.ok) {
            alert('Вход выполнен!');
            closeModal('loginModal');
            location.reload();
        } else {
            alert(result.error || 'Ошибка при входе');
        }
    } catch (error) {
        alert('Ошибка при входе');
    }
}

// Регистрация
async function register(event) {
    event.preventDefault();
    
    const name = document.getElementById('regName')?.value;
    const email = document.getElementById('regEmail')?.value;
    const password = document.getElementById('regPassword')?.value;
    
    if (!name || !email || !password) {
        alert('Заполните все поля');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/register`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ name, email, password })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            alert('Регистрация успешна! Теперь войдите.');
            closeModal('registerModal');
            // Очищаем форму
            document.getElementById('regName').value = '';
            document.getElementById('regEmail').value = '';
            document.getElementById('regPassword').value = '';
        } else {
            alert(result.error || 'Ошибка при регистрации');
        }
    } catch (error) {
        alert('Ошибка при регистрации');
    }
}

// Выход
async function logout() {
    try {
        await fetch(`${API_URL}/logout`, {
            method: 'POST',
            credentials: 'include'
        });
        location.reload();
    } catch (error) {
        console.error('Ошибка при выходе:', error);
    }
}

// Загрузка товаров
async function loadProducts() {
    if (isLoading) return;
    
    const search = elements.search?.value || '';
    const minPrice = elements.minPrice?.value || '';
    const maxPrice = elements.maxPrice?.value || '';
    const sort = elements.sort?.value || '';
    
    const url = `${API_URL}/products?page=${currentPage}&q=${encodeURIComponent(search)}&min_price=${minPrice}&max_price=${maxPrice}&sort=${sort}`;
    
    isLoading = true;
    
    // Показываем загрузку
    if (elements.loading) {
        elements.loading.style.display = 'block';
    }
    if (elements.error) {
        elements.error.style.display = 'none';
    }
    
    try {
        const response = await fetch(url);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Ошибка загрузки');
        }
        
        // Используем requestAnimationFrame для плавного обновления
        requestAnimationFrame(() => {
            displayProducts(data.data);
            setupPagination(data.pages);
        });
        
    } catch (error) {
        if (elements.error) {
            elements.error.style.display = 'block';
            elements.error.textContent = 'Ошибка загрузки товаров. Попробуйте позже.';
        }
    } finally {
        isLoading = false;
        if (elements.loading) {
            elements.loading.style.display = 'none';
        }
    }
}

// Отображение товаров
function displayProducts(products) {
    if (!elements.products) return;
    
    if (products.length === 0) {
        elements.products.innerHTML = '<p class="no-products">Товары не найдены</p>';
        return;
    }
    
    // Используем строки вместо создания множества элементов
    const html = products.map(product => `
        <div class="product-card" onclick="goToProduct(${product.id})">
            <img src="${product.image_url || 'https://via.placeholder.com/200x200?text=Нет+фото'}" 
                 alt="${product.name}" 
                 loading="lazy"
                 onerror="this.src='https://via.placeholder.com/200x200?text=Нет+фото'">
            <h3>${product.name}</h3>
            <p>${product.description.substring(0, 60)}${product.description.length > 60 ? '...' : ''}</p>
            <div class="price">${product.price.toLocaleString()} ₽</div>
            <div class="category">${product.category || 'Разное'}</div>
        </div>
    `).join('');
    
    elements.products.innerHTML = html;
}

// Пагинация
function setupPagination(pages) {
    if (!elements.pagination) return;
    
    totalPages = pages;
    
    let html = '';
    
    if (currentPage > 1) {
        html += `<button onclick="changePage(${currentPage - 1})">← Назад</button>`;
    }
    
    const startPage = Math.max(1, currentPage - 2);
    const endPage = Math.min(pages, currentPage + 2);
    
    if (startPage > 1) {
        html += `<button onclick="changePage(1)">1</button>`;
        if (startPage > 2) {
            html += `<span>...</span>`;
        }
    }
    
    for (let i = startPage; i <= endPage; i++) {
        html += `<button onclick="changePage(${i})" ${i === currentPage ? 'class="active"' : ''}>${i}</button>`;
    }
    
    if (endPage < pages) {
        if (endPage < pages - 1) {
            html += `<span>...</span>`;
        }
        html += `<button onclick="changePage(${pages})">${pages}</button>`;
    }
    
    if (currentPage < pages) {
        html += `<button onclick="changePage(${currentPage + 1})">Вперед →</button>`;
    }
    
    elements.pagination.innerHTML = html;
}

// Смена страницы
function changePage(page) {
    if (page === currentPage) return;
    currentPage = page;
    loadProducts();
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
}

// Поиск с debounce
function searchProducts() {
    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(() => {
        currentPage = 1;
        loadProducts();
    }, 500);
}

// Фильтрация
function filterProducts() {
    currentPage = 1;
    loadProducts();
}

// Переход на страницу товара
function goToProduct(id) {
    window.location.href = `product.html?id=${id}`;
}

// Загрузка детальной страницы товара
async function loadProductDetail() {
    const urlParams = new URLSearchParams(window.location.search);
    const productId = urlParams.get('id');
    
    if (!productId) {
        window.location.href = 'index.html';
        return;
    }
    
    const loadingEl = document.getElementById('loading');
    const errorEl = document.getElementById('error');
    const productDetail = document.getElementById('productDetail');
    const recommended = document.getElementById('recommended');
    
    if (loadingEl) loadingEl.style.display = 'block';
    if (errorEl) errorEl.style.display = 'none';
    
    try {
        const response = await fetch(`${API_URL}/products/${productId}`);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Ошибка загрузки');
        }
        
        requestAnimationFrame(() => {
            if (productDetail) {
                productDetail.innerHTML = `
                    <div class="product-detail-container">
                        <div class="product-image">
                            <img src="${data.product.image_url}" 
                                 alt="${data.product.name}"
                                 onerror="this.src='https://via.placeholder.com/400x400?text=Нет+фото'">
                        </div>
                        <div class="product-info">
                            <h2>${data.product.name}</h2>
                            <div class="category">Категория: ${data.product.category || 'Разное'}</div>
                            <div class="price">${data.product.price.toLocaleString()} ₽</div>
                            <div class="description">${data.product.description || 'Описание отсутствует'}</div>
                            <button class="buy-btn" onclick="alert('Функция покупки в разработке')">Купить</button>
                        </div>
                    </div>
                `;
            }
            
            if (recommended && data.recommended) {
                if (data.recommended.length === 0) {
                    recommended.innerHTML = '<p>Нет рекомендуемых товаров</p>';
                } else {
                    recommended.innerHTML = data.recommended.map(product => `
                        <div class="product-card" onclick="goToProduct(${product.id})">
                            <img src="${product.image_url}" 
                                 alt="${product.name}"
                                 loading="lazy"
                                 onerror="this.src='https://via.placeholder.com/200x200?text=Нет+фото'">
                            <h4>${product.name}</h4>
                            <div class="price">${product.price.toLocaleString()} ₽</div>
                        </div>
                    `).join('');
                }
            }
        });
        
    } catch (error) {
        if (errorEl) {
            errorEl.style.display = 'block';
            errorEl.textContent = 'Ошибка загрузки товара';
        }
    } finally {
        if (loadingEl) loadingEl.style.display = 'none';
    }
}