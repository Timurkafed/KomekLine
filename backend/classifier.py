"""
AI Классификатор для KomekLine
Пока это MOCK (заглушка) - потом заменим на реальный LLM (OpenAI/Anthropic)
Логика работает на ключевых словах
"""

from models import Department, Priority, ClassifyResponse


# База знаний - типовые вопросы и ответы (FAQ)
KNOWLEDGE_BASE = {
    "пароль": {
        "response": "Для сброса пароля перейдите на портал self-service.kazakhtelecom.kz или позвоните на внутренний номер 1234.",
        "department": Department.IT_SUPPORT,
        "auto_resolve": True
    },
    "құпия сөз": {  # "пароль" на казахском
        "response": "Құпия сөзді қалпына келтіру үшін self-service.kazakhtelecom.kz порталына өтіңіз немесе 1234 ішкі нөміріне қоңырау шалыңыз.",
        "department": Department.IT_SUPPORT,
        "auto_resolve": True
    },
    "vpn": {
        "response": "Инструкция по настройке VPN: 1) Скачайте клиент с intranet.kz 2) Введите логин: ваш email 3) Пароль: корпоративный. При проблемах - тикет в IT.",
        "department": Department.IT_SUPPORT,
        "auto_resolve": True
    },
    "интернет": {
        "response": "Проверьте подключение кабеля и перезагрузите роутер. Если не помогло, создаем заявку в сетевой отдел.",
        "department": Department.NETWORK,
        "auto_resolve": False
    },
    "оплата": {
        "response": None,
        "department": Department.BILLING,
        "auto_resolve": False
    },
    "төлем": {  # "оплата" на казахском
        "response": None,
        "department": Department.BILLING,
        "auto_resolve": False
    },
    "зарплата": {
        "response": None,
        "department": Department.HR,
        "auto_resolve": False
    },
    "жалақы": {  # "зарплата" на казахском
        "response": None,
        "department": Department.HR,
        "auto_resolve": False
    },
    "отпуск": {
        "response": None,
        "department": Department.HR,
        "auto_resolve": False
    },
    "сервер": {
        "response": None,
        "department": Department.IT_SUPPORT,
        "auto_resolve": False
    },
}

# Слова-триггеры для определения приоритета
PRIORITY_KEYWORDS = {
    Priority.CRITICAL: ["срочно", "критично", "не работает", "авария", "жедел", "апат", "сломался", "упал"],
    Priority.HIGH: ["важно", "быстро", "сегодня", "маңызды", "бүгін", "проблема"],
    Priority.MEDIUM: ["нужно", "помогите", "көмек", "керек"],
    Priority.LOW: ["вопрос", "сұрақ", "интересно", "когда"]
}


def detect_language(text: str) -> str:
    """
    Простое определение языка по наличию казахских букв
    Казахский алфавит содержит: ә, ғ, қ, ң, ө, ұ, ү, һ, і
    """
    kazakh_chars = set("әғқңөұүһіӘҒҚҢӨҰҮҺІ")
    if any(char in kazakh_chars for char in text):
        return "kz"
    return "ru"


def determine_priority(text: str) -> Priority:
    """Определение приоритета по ключевым словам"""
    text_lower = text.lower()
    
    for priority, keywords in PRIORITY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text_lower:
                return priority
    
    return Priority.MEDIUM  # По умолчанию


def classify_ticket(text: str, language: str = None) -> ClassifyResponse:
    """
    Главная функция классификации
    Принимает текст обращения, возвращает классификацию
    
    MOCK версия - работает на ключевых словах
    TODO: Заменить на вызов OpenAI/Anthropic API
    """
    
    # Определяем язык если не передан
    if not language:
        language = detect_language(text)
    
    text_lower = text.lower()
    
    # Ищем совпадения в базе знаний
    matched_kb = None
    for keyword, kb_entry in KNOWLEDGE_BASE.items():
        if keyword in text_lower:
            matched_kb = kb_entry
            break
    
    # Определяем отдел
    if matched_kb:
        department = matched_kb["department"]
        suggested_response = matched_kb["response"]
        auto_resolvable = matched_kb["auto_resolve"] and suggested_response is not None
    else:
        department = Department.GENERAL
        suggested_response = None
        auto_resolvable = False
    
    # Определяем приоритет
    priority = determine_priority(text)
    
    # Генерируем краткое резюме (в реальности это сделает LLM)
    summary = f"Обращение на {'казахском' if language == 'kz' else 'русском'}. "
    summary += f"Отдел: {department.value}. "
    if auto_resolvable:
        summary += "Типовой вопрос - есть готовый ответ."
    else:
        summary += "Требует обработки специалистом."
    
    return ClassifyResponse(
        department=department,
        priority=priority,
        summary=summary,
        suggested_response=suggested_response,
        confidence=0.85 if matched_kb else 0.6,  # Mock confidence
        auto_resolvable=auto_resolvable
    )
