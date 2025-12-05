"""
Pydantic модели для KomekLine API
Это схемы данных - как должны выглядеть входящие и исходящие данные
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum


class Priority(str, Enum):
    """Приоритеты тикетов"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Department(str, Enum):
    """Отделы Kazakhtelecom для маршрутизации"""
    IT_SUPPORT = "it_support"           # Техподдержка IT
    BILLING = "billing"                  # Биллинг и оплата
    NETWORK = "network"                  # Сетевые проблемы
    GENERAL = "general"                  # Общие вопросы
    HR = "hr"                            # Кадры


class TicketStatus(str, Enum):
    """Статусы тикета"""
    NEW = "new"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TicketCreate(BaseModel):
    """Модель для создания нового тикета (что приходит от пользователя)"""
    message: str                         # Текст обращения
    email: Optional[str] = None          # Email пользователя
    phone: Optional[str] = None          # Телефон
    language: Optional[str] = "ru"       # Язык: ru или kz


class TicketResponse(BaseModel):
    """Модель ответа тикета (что возвращаем пользователю)"""
    id: int
    message: str
    email: Optional[str]
    phone: Optional[str]
    language: str
    priority: Priority
    department: Department
    status: TicketStatus
    ai_summary: str                      # AI резюме проблемы
    ai_suggested_response: Optional[str] # Предложенный AI ответ
    auto_resolved: bool                  # Решено автоматически?
    created_at: datetime


class ClassifyRequest(BaseModel):
    """Запрос на классификацию текста"""
    text: str
    language: Optional[str] = "ru"


class ClassifyResponse(BaseModel):
    """Результат классификации от AI"""
    department: Department
    priority: Priority
    summary: str
    suggested_response: Optional[str]
    confidence: float                    # Уверенность AI (0-1)
    auto_resolvable: bool               # Можно решить автоматически?


class DashboardStats(BaseModel):
    """Статистика для дашборда"""
    total_tickets: int
    auto_resolved: int
    pending: int
    avg_response_time: float             # Среднее время ответа (сек)
    accuracy_rate: float                 # Точность классификации
    by_department: dict                  # Распределение по отделам
    by_priority: dict                    # Распределение по приоритету
