FROM python:3.12-alpine
WORKDIR /app
COPY server.py index.html /app/
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
CMD ["python", "/app/server.py"]
