"""
KomekLine - AI HelpDesk API для Kazakhtelecom
Главный файл FastAPI приложения

Запуск: uvicorn main:app --reload
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import List

from models import (
    TicketCreate, TicketResponse, ClassifyRequest, ClassifyResponse,
    DashboardStats, Priority, Department, TicketStatus
)
from classifier import classify_ticket, detect_language

# ============================================
# Инициализация приложения
# ============================================

app = FastAPI(
    title="KomekLine API",
    description="AI-powered HelpDesk для Kazakhtelecom. Автоматическая классификация и маршрутизация тикетов.",
    version="1.0.0"
)

# CORS - разрешаем запросы с фронтенда
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В проде заменить на конкретный домен
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# In-Memory хранилище (вместо PostgreSQL пока)
# ============================================

tickets_db: List[dict] = []
ticket_counter = 0


# ============================================
# API Endpoints
# ============================================

@app.get("/")
async def root():
    """Проверка что API работает"""
    return {
        "service": "KomekLine API",
        "status": "running",
        "version": "1.0.0",
        "description": "AI HelpDesk для Kazakhtelecom"
    }


@app.post("/api/tickets", response_model=TicketResponse)
async def create_ticket(ticket: TicketCreate):
    """
    Создание нового тикета
    
    1. Принимает обращение от пользователя
    2. Классифицирует через AI
    3. Определяет отдел и приоритет
    4. Если типовой вопрос - отвечает автоматически
    """
    global ticket_counter
    
    # Определяем язык если не указан
    language = ticket.language or detect_language(ticket.message)
    
    # Классифицируем через AI
    classification = classify_ticket(ticket.message, language)
    
    # Создаем тикет
    ticket_counter += 1
    new_ticket = {
        "id": ticket_counter,
        "message": ticket.message,
        "email": ticket.email,
        "phone": ticket.phone,
        "language": language,
        "priority": classification.priority,
        "department": classification.department,
        "status": TicketStatus.RESOLVED if classification.auto_resolvable else TicketStatus.NEW,
        "ai_summary": classification.summary,
        "ai_suggested_response": classification.suggested_response,
        "auto_resolved": classification.auto_resolvable,
        "created_at": datetime.now()
    }
    
    tickets_db.append(new_ticket)
    
    return TicketResponse(**new_ticket)


@app.get("/api/tickets", response_model=List[TicketResponse])
async def get_tickets(
    status: TicketStatus = None,
    department: Department = None,
    priority: Priority = None
):
    """
    Получение списка тикетов с фильтрацией
    Для админ-панели и операторов
    """
    result = tickets_db
    
    if status:
        result = [t for t in result if t["status"] == status]
    if department:
        result = [t for t in result if t["department"] == department]
    if priority:
        result = [t for t in result if t["priority"] == priority]
    
    return [TicketResponse(**t) for t in result]


@app.get("/api/tickets/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: int):
    """Получение одного тикета по ID"""
    for ticket in tickets_db:
        if ticket["id"] == ticket_id:
            return TicketResponse(**ticket)
    raise HTTPException(status_code=404, detail="Тикет не найден")


@app.post("/api/classify", response_model=ClassifyResponse)
async def classify_text(request: ClassifyRequest):
    """
    Классификация текста без создания тикета
    Полезно для тестирования AI
    """
    return classify_ticket(request.text, request.language)


@app.get("/api/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats():
    """
    Статистика для дашборда
    Показывает метрики работы AI
    """
    total = len(tickets_db)
    auto_resolved = len([t for t in tickets_db if t["auto_resolved"]])
    pending = len([t for t in tickets_db if t["status"] == TicketStatus.NEW])
    
    # Распределение по отделам
    by_department = {}
    for dept in Department:
        count = len([t for t in tickets_db if t["department"] == dept])
        by_department[dept.value] = count
    
    # Распределение по приоритету
    by_priority = {}
    for prio in Priority:
        count = len([t for t in tickets_db if t["priority"] == prio])
        by_priority[prio.value] = count
    
    return DashboardStats(
        total_tickets=total,
        auto_resolved=auto_resolved,
        pending=pending,
        avg_response_time=2.5,  # Mock - в реальности считать из БД
        accuracy_rate=0.85,      # Mock
        by_department=by_department,
        by_priority=by_priority
    )


@app.patch("/api/tickets/{ticket_id}/status")
async def update_ticket_status(ticket_id: int, status: TicketStatus):
    """Обновление статуса тикета оператором"""
    for ticket in tickets_db:
        if ticket["id"] == ticket_id:
            ticket["status"] = status
            return {"message": "Статус обновлен", "new_status": status}
    raise HTTPException(status_code=404, detail="Тикет не найден")


# ============================================
# Health Check
# ============================================

@app.get("/health")
async def health_check():
    """Для мониторинга"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}
