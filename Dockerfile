# 1. Imagen base oficial de Python sobre Linux Debian ligero
FROM python:3.12-slim

# 2. Carpeta de trabajo dentro del contenedor Linux
WORKDIR /code

# 3. Copiamos e instalamos dependencias primero (aprovecha la caché de capas de Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copiamos el código de la aplicación
COPY ./app ./app

# 5. Documentamos el puerto en el que escuchará Uvicorn
EXPOSE 8000

# 6. Comando de arranque: --host 0.0.0.0 es obligatorio para aceptar tráfico fuera del contenedor
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]