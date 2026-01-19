FROM python:3.11-slim

WORKDIR /app

# Installa dipendenze di sistema
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copia requirements e installa dipendenze Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia codice applicazione
COPY . .

# Espone porta Flask
EXPOSE 5000

# Variabili di ambiente predefinite
ENV FLASK_APP=run.py
ENV FLASK_HOST=0.0.0.0
ENV FLASK_PORT=5000

# Comando di avvio
CMD ["python", "run.py"]
