# Система оценки рисков поставщиков

Веб-приложение для анализа и оценки рисков поставщиков государственных закупок с использованием AI.

## 🚀 Возможности

- **Семантический поиск** поставщиков на основе естественного языка
- **AI-анализ рисков** с использованием GPT-4o-mini
- **8 категорий рисков**: демпинг, просрочки, отклонения, завышение цен, аффилированность, опыт, критические флаги, нестабильность цен
- **Современный UI** с использованием Vue 3 и PrimeVue
- **REST API** на базе FastAPI с автоматической документацией

## 📋 Требования

- Python 3.10+
- Node.js 18+
- OpenAI API ключ

## 🛠️ Установка

### Backend (FastAPI)

1. Перейдите в папку backend:
```powershell
cd backend
```

2. Создайте виртуальное окружение и активируйте его:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Установите зависимости:
```powershell
pip install -r requirements.txt
```

4. Создайте файл `.env` из шаблона:
```powershell
Copy-Item .env.example .env
```

5. Откройте `.env` и укажите ваш OpenAI API ключ:
```
OPENAI_API_KEY=sk-your-api-key-here
DATA_DIR=../для сайта
```

### Frontend (Vue 3)

1. Перейдите в папку frontend:
```powershell
cd ..\frontend
```

2. Установите зависимости:
```powershell
npm install
```

## 🚀 Запуск

### Запуск Backend

```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend будет доступен по адресу: http://localhost:8000
API документация: http://localhost:8000/docs

### Запуск Frontend

В новом терминале:
```powershell
cd frontend
npm run dev
```

Frontend будет доступен по адресу: http://localhost:5173

## 📁 Структура проекта

```
supplier-risk-app/
├── backend/
│   ├── app/
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── search_service.py    # Семантический поиск
│   │   │   ├── ai_service.py        # AI анализ
│   │   │   └── risk_calculator.py   # Расчет рисков
│   │   ├── __init__.py
│   │   ├── config.py                # Конфигурация
│   │   ├── models.py                # Pydantic модели
│   │   └── main.py                  # FastAPI приложение
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── SearchBar.vue        # Поиск поставщиков
│   │   │   └── SupplierCard.vue     # Карточка поставщика
│   │   ├── services/
│   │   │   └── api.js               # API клиент
│   │   ├── App.vue                  # Главный компонент
│   │   ├── main.js                  # Точка входа
│   │   └── style.css                # Глобальные стили
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
└── README.md
```

## 🔌 API Endpoints

### `POST /api/search`
Поиск поставщиков по запросу

**Request:**
```json
{
  "query": "строительные материалы",
  "top_k": 5
}
```

**Response:**
```json
{
  "bins": ["123456789012", "987654321098"],
  "count": 2
}
```

### `GET /api/supplier/{bin}`
Получить подробную информацию о поставщике

**Response:**
```json
{
  "supplier_info": {
    "bin": "123456789012",
    "name_rus": "ТОО Пример",
    "dumping_ratio": 0.3,
    ...
  },
  "risks": {
    "dumping": {
      "score": 0.5,
      "description": "Средний уровень демпинга",
      "level": "medium"
    },
    ...
  },
  "ai_assessment": "AI анализ текст...",
  "overall_risk_level": "medium"
}
```

## 🎨 Технологии

### Backend
- **FastAPI** - современный веб-фреймворк
- **SentenceTransformers** - семантический поиск
- **OpenAI API** - генерация AI анализа
- **Pandas/NumPy** - обработка данных
- **Pydantic** - валидация данных

### Frontend
- **Vue 3** - прогрессивный JavaScript фреймворк
- **Vite** - сборщик приложения
- **PrimeVue** - UI компоненты
- **Tailwind CSS** - утилитарные стили
- **Axios** - HTTP клиент

## 💡 Использование

1. Откройте приложение в браузере (http://localhost:5173)
2. Введите поисковый запрос (например, "строительные материалы")
3. Выберите количество результатов (1-20)
4. Нажмите "Найти"
5. Выберите поставщика из списка результатов
6. Просмотрите детальный анализ рисков и AI-оценку

## ⚠️ Важные замечания

- Убедитесь, что файлы `tenders_index.npz` и `supplier.csv` находятся в папке `../для сайта`
- OpenAI API ключ должен быть валидным и иметь доступ к модели `gpt-4o-mini`
- При первом запуске backend загрузит модель SentenceTransformer (~500MB)
- API запросы к OpenAI тарифицируются согласно их pricing

## 🐛 Решение проблем

### Backend не запускается
- Проверьте, что виртуальное окружение активировано
- Убедитесь, что все зависимости установлены
- Проверьте наличие файла `.env` с правильным API ключом

### Frontend не подключается к Backend
- Убедитесь, что backend запущен на порту 8000
- Проверьте настройки CORS в `app/main.py`
- Проверьте переменную `VITE_API_URL` в `.env`

### Ошибки при поиске
- Убедитесь, что файлы данных (`tenders_index.npz`, `supplier.csv`) доступны
- Проверьте путь `DATA_DIR` в `.env`

## 📝 Лицензия

MIT

