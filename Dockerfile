# Використовуємо офіційний легкий образ Python
FROM python:3.11-slim

# Встановлюємо ffmpeg та необхідні системні залежності
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Створюємо робочу директорію
WORKDIR /app

# Копіюємо файл залежностей
COPY requirements.txt .

# Встановлюємо залежності Python
RUN pip install --no-cache-dir -r requirements.txt

# Копіюємо весь код проекту
COPY . .

# Запускаємо бота
CMD ["python", "main.py"]
