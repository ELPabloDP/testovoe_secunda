// Конфигурация API
const API_BASE_URL = 'http://localhost:8000/api/v1';
const API_KEY = 'dev-api-key-12345';

// Заголовки для всех запросов
const headers = {
    'X-API-Key': API_KEY,
    'Content-Type': 'application/json'
};

// Состояние приложения
let allOrganizations = [];
let allBuildings = [];
let allActivities = [];

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', async () => {
    await loadInitialData();
});

// Загрузка начальных данных
async function loadInitialData() {
    try {
        showLoading(true);
        
        // Загружаем все данные параллельно
        const [orgs, buildings, activities, activityTree] = await Promise.all([
            fetchAPI('/organizations/'),
            fetchAPI('/buildings/'),
            fetchAPI('/activities/'),
            fetchAPI('/activities/tree')
        ]);

        allOrganizations = orgs;
        allBuildings = buildings;
        allActivities = activities;

        // Заполняем селекты
        populateBuildingSelect(buildings);
        populateActivitySelect(activities);
        
        // Отображаем результаты
        displayOrganizations(orgs);
        displayActivityTree(activityTree);
        
        // Обновляем статистику
        updateStats(orgs.length, buildings.length, activities.length);
        
        showLoading(false);
    } catch (error) {
        showError('Ошибка загрузки данных: ' + error.message);
        showLoading(false);
    }
}

// Универсальная функция для API запросов
async function fetchAPI(endpoint, options = {}) {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        headers: { ...headers, ...options.headers }
    });

    if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    }

    return response.json();
}

// Загрузка всех организаций
async function loadAllOrganizations() {
    try {
        showLoading(true);
        const orgs = await fetchAPI('/organizations/');
        displayOrganizations(orgs);
        showLoading(false);
    } catch (error) {
        showError('Ошибка загрузки организаций: ' + error.message);
        showLoading(false);
    }
}

// Поиск по названию
async function searchByName() {
    const name = document.getElementById('searchName').value.trim();
    if (!name) {
        alert('Введите название для поиска');
        return;
    }

    try {
        showLoading(true);
        const orgs = await fetchAPI(`/organizations/?name=${encodeURIComponent(name)}`);
        displayOrganizations(orgs);
        showLoading(false);
    } catch (error) {
        showError('Ошибка поиска: ' + error.message);
        showLoading(false);
    }
}

// Поиск по виду деятельности
async function searchByActivity() {
    const activityId = document.getElementById('activitySelect').value;
    if (!activityId) {
        alert('Выберите вид деятельности');
        return;
    }

    try {
        showLoading(true);
        const orgs = await fetchAPI(`/organizations/?activity_id=${activityId}`);
        displayOrganizations(orgs);
        showLoading(false);
    } catch (error) {
        showError('Ошибка поиска: ' + error.message);
        showLoading(false);
    }
}

// Поиск по зданию
async function searchByBuilding() {
    const buildingId = document.getElementById('buildingSelect').value;
    if (!buildingId) {
        alert('Выберите здание');
        return;
    }

    try {
        showLoading(true);
        const orgs = await fetchAPI(`/organizations/?building_id=${buildingId}`);
        displayOrganizations(orgs);
        showLoading(false);
    } catch (error) {
        showError('Ошибка поиска: ' + error.message);
        showLoading(false);
    }
}

// Геопоиск в радиусе
async function searchByRadius() {
    const lat = document.getElementById('geoLat').value;
    const lon = document.getElementById('geoLon').value;
    const radius = document.getElementById('geoRadius').value;

    if (!lat || !lon || !radius) {
        alert('Заполните все поля для геопоиска');
        return;
    }

    try {
        showLoading(true);
        const orgs = await fetchAPI(
            `/organizations/by-location/radius?latitude=${lat}&longitude=${lon}&radius=${radius}`
        );
        displayOrganizations(orgs);
        showLoading(false);
    } catch (error) {
        showError('Ошибка геопоиска: ' + error.message);
        showLoading(false);
    }
}

// Отображение организаций
function displayOrganizations(orgs) {
    const resultsDiv = document.getElementById('results');
    const countBadge = document.getElementById('resultCount');
    
    countBadge.textContent = orgs.length;

    if (orgs.length === 0) {
        resultsDiv.innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">Организации не найдены</p>';
        return;
    }

    resultsDiv.innerHTML = orgs.map(org => `
        <div class="org-card">
            <h4>${org.name}</h4>
            <div class="org-info">
                <div class="org-info-item">
                    <strong>📍 Адрес:</strong>
                    <span>${org.building?.address || 'Не указан'}</span>
                </div>
                <div class="org-info-item">
                    <strong>📞 Телефоны:</strong>
                    <div class="phones">
                        ${org.phones.map(p => `<span class="phone-badge">${p.phone_number}</span>`).join('')}
                    </div>
                </div>
                <div class="org-info-item">
                    <strong>💼 Деятельность:</strong>
                    <div class="activities">
                        ${org.activities.map(a => `<span class="activity-badge">${a.name}</span>`).join('')}
                    </div>
                </div>
            </div>
        </div>
    `).join('');
}

// Отображение дерева деятельностей
function displayActivityTree(tree) {
    const treeDiv = document.getElementById('activityTree');
    
    function renderTreeItem(item, level = 1) {
        let html = `<div class="tree-item level-${level}">${item.name}</div>`;
        
        if (item.children && item.children.length > 0) {
            html += item.children.map(child => renderTreeItem(child, level + 1)).join('');
        }
        
        return html;
    }

    treeDiv.innerHTML = tree.map(item => renderTreeItem(item)).join('');
}

// Заполнение селекта зданий
function populateBuildingSelect(buildings) {
    const select = document.getElementById('buildingSelect');
    select.innerHTML = '<option value="">Выберите здание...</option>' +
        buildings.map(b => `<option value="${b.id}">${b.address}</option>`).join('');
}

// Заполнение селекта видов деятельности
function populateActivitySelect(activities) {
    const select = document.getElementById('activitySelect');
    
    // группируем по уровням
    const level1 = activities.filter(a => a.level === 1);
    const level2 = activities.filter(a => a.level === 2);
    const level3 = activities.filter(a => a.level === 3);

    let html = '<option value="">Выберите вид деятельности...</option>';
    
    level1.forEach(a1 => {
        html += `<option value="${a1.id}">${a1.name}</option>`;
        
        level2.filter(a2 => a2.parent_id === a1.id).forEach(a2 => {
            html += `<option value="${a2.id}">  → ${a2.name}</option>`;
            
            level3.filter(a3 => a3.parent_id === a2.id).forEach(a3 => {
                html += `<option value="${a3.id}">    → ${a3.name}</option>`;
            });
        });
    });

    select.innerHTML = html;
}

// Обновление статистики
function updateStats(orgCount, buildingCount, activityCount) {
    document.getElementById('orgCount').textContent = orgCount;
    document.getElementById('buildingCount').textContent = buildingCount;
    document.getElementById('activityCount').textContent = activityCount;
}

// Показать/скрыть загрузку
function showLoading(show) {
    const loadingDiv = document.getElementById('loading');
    const resultsDiv = document.getElementById('results');
    
    if (show) {
        loadingDiv.style.display = 'block';
        resultsDiv.style.display = 'none';
    } else {
        loadingDiv.style.display = 'none';
        resultsDiv.style.display = 'grid';
    }
}

// Показать ошибку
function showError(message) {
    const errorDiv = document.getElementById('error');
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
    
    setTimeout(() => {
        errorDiv.style.display = 'none';
    }, 5000);
}
