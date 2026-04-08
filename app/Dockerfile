FROM python:3.11-slim

LABEL maintainer="DAVID05R" \
      description="Ejercicio 3 - API Flask multi-servicio con PostgreSQL y Redis" \
      version="1.0.0"

WORKDIR /app

# Copiar dependencias primero para aprovechar caché de capas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# Crear usuario no-root
RUN useradd --no-create-home --shell /bin/false appuser
USER appuser

EXPOSE 5000

ENV FLASK_APP=app.py \
    FLASK_RUN_HOST=0.0.0.0

CMD ["flask", "run"]
