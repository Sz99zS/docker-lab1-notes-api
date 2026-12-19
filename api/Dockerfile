# Базовий образ із Python
FROM python:3.12-slim

# Робоча папка всередині контейнера
WORKDIR /app

# Спочатку залежності (цей шар кешується, поки requirements.txt не зміниться)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Код додатку
COPY app.py .

# Значення за замовчуванням; run.sh перевизначає їх через -e
ENV DB_HOST=notes-db \
    DB_PORT=5432 \
    RUN_PLACE=container

EXPOSE 5000
CMD ["python", "app.py"]
