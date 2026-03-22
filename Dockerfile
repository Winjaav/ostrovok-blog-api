# Использование легковестной версии Python 3.11
FROM python:3.11-slim

# Установка системных зависимостей для работы с PostgreSQL (psycopg2)
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Установка рабочей директории в контейнере
WORKDIR /app

# Подключение библиотек и установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование остального кода приложения в контейнер
COPY . .

# Установка переменной окружения для отключения буферизации вывода Python
ENV PYTHONUNBUFFERED=1

# Команда для запуска приложения
# localhost:8000/
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]