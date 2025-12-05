# 🤖 KomekLine - AI HelpDesk для Kazakhtelecom

**Қазақша | Русский** - Поддержка двух языков

AI-powered система поддержки для автоматизации обработки заявок. Полная замена 1-й линии поддержки с помощью искусственного интеллекта.

## ✨ Возможности

- 🔄 **Автоматическая классификация** - AI определяет отдел, приоритет и тип проблемы
- 🇰🇿 **Двуязычность** - Поддержка казахского и русского языков
- ⚡ **Мгновенные ответы** - Типовые вопросы решаются без участия человека
- 📊 **Аналитика** - Дашборд с метриками эффективности AI
- 🎯 **Цель** - 50%+ заявок закрывать автоматически

## 🚀 Быстрый старт

### 1. Backend (FastAPI)

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

API будет доступен на: `http://localhost:8000`

### 2. Frontend

Просто откройте `frontend/index.html` в браузере

Или через Live Server в VS Code

## 📁 Структура проекта

```
KomekLine/
├── backend/
│   ├── main.py           # FastAPI приложение
│   ├── models.py         # Pydantic модели
│   ├── classifier.py     # AI классификатор
│   └── requirements.txt
├── frontend/
│   ├── index.html        # Форма создания тикета
│   ├── dashboard.html    # Аналитика
│   ├── style.css         # Стили
│   └── app.js            # JavaScript
└── README.md
```

## 🛠 Технологии

- **Backend**: Python, FastAPI
- **Frontend**: HTML, CSS, JavaScript
- **AI**: Mock classifier (будет заменен на OpenAI/Anthropic API)

## 📈 Roadmap

- [ ] Интеграция с OpenAI/Anthropic API
- [ ] Telegram Bot
- [ ] PostgreSQL
- [ ] RAG с базой знаний

---

**Hackathon ITFEST 2024** | Team KomekLine