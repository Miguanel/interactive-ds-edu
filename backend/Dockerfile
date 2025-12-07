# backend/Dockerfile
FROM python:3.12-slim

# ── Zmiana katalogu roboczego
WORKDIR /app

# ── Kopiujemy plik z zależnościami i instalujemy je w finalnym obrazie
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Kopiujemy kod aplikacji
COPY backend/app ./app

# ── Port, na którym nasłuchuje FastAPI
EXPOSE 8000

# ── Uruchomienie serwera
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
