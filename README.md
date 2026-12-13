ЛР6. API словаря американского сленга

Сервер на Python и SQLite. Показывает список, ищет сокращения и добавляет записи с переводом и примером.

```powershell
docker build -t slang-dictionary .
docker run --rm -p 127.0.0.1:8000:8000 -v slang-data:/data slang-dictionary
```

API доступен на `http://127.0.0.1:8000/entries
