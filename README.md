# Что посмотреть?

Flask-приложение хранит мнения о фильмах в SQLite и показывает случайное
мнение на главной странице. У каждого мнения есть постоянная ссылка.

## Запуск

Создайте виртуальное окружение и установите зависимости.

```bash
python -m venv .venv
pip install -r requirements.txt
cp .env.example .env
flask db upgrade
flask run
```

Активируйте окружение перед установкой зависимостей. В Windows файл
`.env.example` можно скопировать командой `Copy-Item .env.example .env`.
Укажите случайный `SECRET_KEY` в файле `.env`. Сайт доступен по адресу
http://127.0.0.1:5000/.

## Проверка

```bash
python -m unittest
```

Файл базы данных создаётся в папке `instance`. Для новой миграции после
изменения модели выполните `flask db migrate`, затем `flask db upgrade`.
