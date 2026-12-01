FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ /app/

# Seit 0.35 (Backend-Review C, Entscheid Carsten 24.11.2026): eigener Benutzer statt root. Feste Nummer 10001, damit
# das Einspiel-Skript die Ordner data/, import/, backup/, geheim/ auf dem Server passend zuordnen kann.
RUN useradd --uid 10001 --create-home --shell /usr/sbin/nologin soccer
USER 10001

EXPOSE 8501

# Seit 0.15.1: start.py startet Streamlit wie bisher und dazu den Vorlade-Helfer (app/vorladen.py)
CMD ["python", "start.py", "--server.address=0.0.0.0", "--server.port=8501"]

