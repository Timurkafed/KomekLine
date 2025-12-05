/**
 * KomekLine - Frontend JavaScript
 * Логика взаимодействия с API
 */

// API URL - поменять на реальный в проде
const API_URL = 'http://localhost:8000';

// ============================================
// Ticket Form Handler
// ============================================

document.getElementById('ticketForm')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    await submitTicket();
});

async function submitTicket() {
    const submitBtn = document.getElementById('submitBtn');
    const btnText = document.getElementById('btnText');
    const btnLoading = document.getElementById('btnLoading');

    // Показываем загрузку
    btnText.style.display = 'none';
    btnLoading.style.display = 'inline-block';
    submitBtn.disabled = true;

    const ticketData = {
        message: document.getElementById('message').value,
        email: document.getElementById('email').value || null,
        phone: document.getElementById('phone').value || null
    };

    try {
        const response = await fetch(`${API_URL}/api/tickets`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(ticketData)
        });

        if (!response.ok) throw new Error('Ошибка сервера');

        const result = await response.json();
        displayResult(result);

    } catch (error) {
        console.error('Error:', error);
        alert('Ошибка отправки. Убедитесь что сервер запущен (uvicorn main:app --reload)');
    } finally {
        btnText.style.display = 'inline';
        btnLoading.style.display = 'none';
        submitBtn.disabled = false;
    }
}

function displayResult(ticket) {
    const resultCard = document.getElementById('resultCard');
    const resultContent = document.getElementById('resultContent');
    const ticketIdBadge = document.getElementById('ticketId');

    ticketIdBadge.textContent = `#${ticket.id}`;
    ticketIdBadge.className = `badge badge-${ticket.status}`;

    // Маппинг приоритетов и отделов на русский
    const priorityLabels = {
        'low': 'Низкий',
        'medium': 'Средний',
        'high': 'Высокий',
        'critical': 'Критический'
    };

    const departmentLabels = {
        'it_support': 'IT Поддержка',
        'billing': 'Биллинг',
        'network': 'Сетевой отдел',
        'general': 'Общий отдел',
        'hr': 'HR'
    };

    let html = `
        <div style="margin-bottom: 1rem;">
            <strong>Приоритет:</strong> 
            <span class="badge badge-${ticket.priority}">${priorityLabels[ticket.priority]}</span>
        </div>
        <div style="margin-bottom: 1rem;">
            <strong>Отдел:</strong> ${departmentLabels[ticket.department]}
        </div>
        <div style="margin-bottom: 1rem;">
            <strong>AI Резюме:</strong> ${ticket.ai_summary}
        </div>
    `;

    if (ticket.auto_resolved && ticket.ai_suggested_response) {
        html += `
            <div class="response-card">
                <h3>✅ Автоматическое решение</h3>
                <p>${ticket.ai_suggested_response}</p>
            </div>
        `;
    } else {
        html += `
            <div style="background: rgba(255,107,53,0.1); border: 1px solid var(--accent); 
                        border-radius: var(--radius); padding: 1rem; margin-top: 1rem;">
                <h3 style="color: var(--accent);">🔄 Передано специалисту</h3>
                <p>Ваше обращение требует внимания специалиста. Ожидайте ответа.</p>
            </div>
        `;
    }

    resultContent.innerHTML = html;
    resultCard.style.display = 'block';
    resultCard.scrollIntoView({ behavior: 'smooth' });
}

// Заполнение примера
function fillExample(text) {
    document.getElementById('message').value = text;
    document.getElementById('message').focus();
}

// ============================================
// Dashboard Functions
// ============================================

async function loadDashboard() {
    try {
        // Загружаем статистику
        const statsRes = await fetch(`${API_URL}/api/dashboard/stats`);
        if (statsRes.ok) {
            const stats = await statsRes.json();
            displayStats(stats);
        }

        // Загружаем тикеты
        const ticketsRes = await fetch(`${API_URL}/api/tickets`);
        if (ticketsRes.ok) {
            const tickets = await ticketsRes.json();
            displayTickets(tickets);
        }

    } catch (error) {
        console.error('Dashboard error:', error);
        document.getElementById('content')?.insertAdjacentHTML('afterbegin',
            '<div class="card" style="background: rgba(255,71,87,0.1); border-color: #ff4757;">' +
            '<p>⚠️ Не удалось загрузить данные. Запустите сервер: <code>uvicorn main:app --reload</code></p>' +
            '</div>'
        );
    }
}

function displayStats(stats) {
    document.getElementById('totalTickets').textContent = stats.total_tickets;
    document.getElementById('autoResolved').textContent = stats.auto_resolved;
    document.getElementById('pendingTickets').textContent = stats.pending;

    const autoRate = stats.total_tickets > 0
        ? Math.round((stats.auto_resolved / stats.total_tickets) * 100)
        : 0;
    document.getElementById('autoRate').textContent = autoRate + '%';

    document.getElementById('accuracy').textContent = Math.round(stats.accuracy_rate * 100) + '%';
    document.getElementById('avgTime').textContent = stats.avg_response_time.toFixed(1) + 's';
}

function displayTickets(tickets) {
    const tbody = document.getElementById('ticketsBody');
    if (!tbody) return;

    const priorityLabels = {
        'low': 'Низкий', 'medium': 'Средний',
        'high': 'Высокий', 'critical': 'Критический'
    };

    const statusLabels = {
        'new': 'Новый', 'in_progress': 'В работе',
        'resolved': 'Решён', 'closed': 'Закрыт'
    };

    const departmentLabels = {
        'it_support': 'IT', 'billing': 'Биллинг',
        'network': 'Сеть', 'general': 'Общий', 'hr': 'HR'
    };

    if (tickets.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; padding: 2rem;">Нет тикетов. Создайте первый!</td></tr>';
        return;
    }

    tbody.innerHTML = tickets.map(t => `
        <tr>
            <td><strong>#${t.id}</strong></td>
            <td>${t.message.substring(0, 50)}${t.message.length > 50 ? '...' : ''}</td>
            <td>${departmentLabels[t.department]}</td>
            <td><span class="badge badge-${t.priority}">${priorityLabels[t.priority]}</span></td>
            <td><span class="badge badge-${t.status}">${statusLabels[t.status]}</span></td>
            <td>${t.auto_resolved ? '✅ AI' : '👤 Оператор'}</td>
        </tr>
    `).join('');
}

// Загрузка дашборда если мы на странице дашборда
if (window.location.pathname.includes('dashboard')) {
    loadDashboard();
    // Автообновление каждые 10 секунд
    setInterval(loadDashboard, 10000);
}
