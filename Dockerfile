FROM python:3.12-slim
WORKDIR /code
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
RUN mkdir -p /data
# Por defecto (hosting en la nube, un solo contenedor): API + sincronizador juntos.
# En docker compose estos comandos se sustituyen por los de cada servicio.
CMD ["sh", "-c", "python app/sync.py & uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
