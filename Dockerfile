# IMAGEN CORREGIDA (Con las barras y los dos puntos bien puestos)
FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy

WORKDIR /app

COPY . .

RUN pip install -r requirements.txt

RUN playwright install chromium
RUN playwright install-deps

CMD ["python", "-u", "wallabot.py"]