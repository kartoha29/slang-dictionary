# Словарь с примерами употребления

API американского сленга и сокращений. В начале доступны ngl, brb, ikr, tbh и tysm.
Каждая запись содержит выражение, расшифровку, перевод и пример.
Python 3.13 и SQLite из стандартной библиотеки. Код и документация подготовлены с помощью ChatGPT.

| Запрос | Действие |
| --- | --- |
| GET /entries | Показать словарь |
| GET /entries/ngl | Найти слово без учёта регистра |
| POST /entries | Добавить запись |

## Локальный запуск

```powershell
python app.py
```

Открой http://localhost:8000/entries/ngl. Сервер создаст SQLite-файл data/dictionary.db.
В другом терминале можно добавить запись.

```powershell
$entry = @{ term = 'imo'; meaning = 'in my opinion'; translation = 'по-моему'; example = 'imo this song is great' }
Invoke-RestMethod http://localhost:8000/entries -Method Post -ContentType 'application/json; charset=utf-8' -Body ([System.Text.Encoding]::UTF8.GetBytes(($entry | ConvertTo-Json)))
```

Для тестов запусти `python -m unittest -v`. Они используют отдельные временные базы.

## Docker

Запусти Docker Desktop и выполни команды из корня проекта.

```powershell
docker build -t slang-dictionary .
docker run --rm -p 127.0.0.1:8000:8000 -v slang-data:/data slang-dictionary
```

Если обычный сервер уже запущен на том же порту, сначала останови его через Ctrl+C.
Проверь http://localhost:8000/entries/ngl. Том slang-data сохраняет SQLite между запусками контейнера.

## Настройка GitHub

1. Создай публичный репозиторий slang-dictionary с основной веткой main. Загрузи содержимое папки проекта, включая скрытую папку .github.
2. В Settings → Pages выбери GitHub Actions в поле Source. Если первая публикация уже завершилась до включения Pages, запусти workflow Publish вручную из ветки main.
3. Открой пробный Pull Request в main и проверь workflow Tests. После слияния в Actions проверь, что задания docs и image в workflow Publish прошли.
4. На странице пакета в GitHub Packages открой Package settings, измени видимость на Public. Замени OWNER на имя владельца репозитория в нижнем регистре и проверь скачивание без входа в GHCR.

   ```powershell
   docker --config (New-Item -ItemType Directory -Path (Join-Path ([System.IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString()))).FullName pull ghcr.io/OWNER/slang-dictionary:latest
   ```

5. Возьми ссылку на Swagger из Settings → Pages и укажи её в поле Website раздела About. Pages публикует документацию. Для отправки запросов к API требуется запущенный сервер.

[Документация GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) · [Документация GHCR](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)
