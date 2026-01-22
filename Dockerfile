# Usamos una imagen oficial de Playwright (ya trae los navegadores y Python)
FROM mcr.microsoft.complaywrightpythonv1.40.0-jammy

# Creamos la carpeta de trabajo
WORKDIR app

# Copiamos tus archivos al servidor
COPY . .

# Instalamos las librerías
RUN pip install -r requirements.txt

# Instalamos las dependencias del navegador
RUN playwright install chromium
RUN playwright install-deps

# Ejecutamos el bot (sin buffering para ver los logs al momento)
CMD [python, -u, wallabot.py]