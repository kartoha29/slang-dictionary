FROM python:3.13-slim
WORKDIR /app
ENV HOST=0.0.0.0 DICTIONARY_DB=/data/dictionary.db PYTHONUNBUFFERED=1
COPY app.py seed.json ./
EXPOSE 8000
CMD ["python", "app.py"]
