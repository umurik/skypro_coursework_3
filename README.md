# Самолеты в воздушном пространстве стран

## Описание:

Проект 3 курсовой: программа получает данные о самолетах, которые сейчас находятся в воздухе над выбранными странами, и складывает их в PostgreSQL. Координаты стран берутся с nominatim.openstreetmap.org (параметр `boundingbox`), сами самолеты — с opensky-network.org через библиотеку `requests`.
Для работы с базой используется `psycopg2`, для чтения данных — класс `DBManager`.

Проект 3 — развитие проекта 2: из него взяты `src/api.py` и `src/aeroplane.py` (добавлены поле `icao24` и сохранение `bounding_box`), а вместо сохранения в JSON и консольных фильтров появились загрузка в PostgreSQL и запросы через `DBManager`.

## Структура

- `src/api.py` — абстрактный класс `AbstractAPI` и его наследник `AeroplanesAPI` для работы с nominatim и opensky.
- `src/aeroplane.py` — класс `Aeroplane` с валидацией атрибутов и сравнением самолетов по скорости.
- `src/config.py` — класс `DBConfig`, читает настройки подключения из `.env`.
- `src/db_creator.py` — класс `DBCreator`, создает базу данных и таблицы.
- `src/db_loader.py` — класс `DBLoader`, заполняет таблицы странами и самолетами.
- `src/db_manager.py` — абстрактный класс `AbstractDBManager` и `DBManager` с запросами на чтение.
- `main.py` — точка входа: собирает данные, загружает в БД и печатает результаты.

## Запуск

Для начала нужно создать роль в PostgreSQL (саму базу программа создаст сама):

```
CREATE ROLE aeroplanes_user LOGIN PASSWORD 'aeroplanes_password';
```

Потом:

```
poetry install
cp .env.example .env
poetry run python main.py
```

В `.env` укажите параметры подключения. `DB_USER` и `DB_PASSWORD` — роль для приложения, `DB_ADMIN_USER` и `DB_ADMIN_PASSWORD` — администратор, от имени которого создается база (если администратору не нужен пароль, оставьте `DB_ADMIN_PASSWORD` пустым).

Программа опрашивает 10 стран: Германию, Испанию, Италию, Польшу, Швейцарию, Нидерланды, Австрию, Бельгию, Чехию и Данию. Между запросами делается пауза, чтобы не упереться в лимит OpenSky. Потом она спрашивает подстроку для поиска по позывному (по умолчанию `ACA`) и печатает результаты всех методов `DBManager`.

## Таблицы

- `countries` — страны: `id`, `name`, `south`, `north`, `west`, `east` (границы из `boundingbox`).
- `aeroplanes` — самолеты: `id`, `icao24`, `callsign`, `origin_country`, `velocity` (м/с), `altitude` (м), `on_ground`, `country_id` (страна, над которой находится самолет).

## Методы DBManager

- `get_countries_and_aeroplanes_count()` — все страны и количество самолетов в их воздушном пространстве (`LEFT JOIN`, страны без самолетов тоже попадают в список).
- `get_all_aeroplanes()` — все самолеты вместе с названием страны.
- `get_avg_speed()` — средняя скорость по всем самолетам.
- `get_aeroplanes_with_higher_speed()` — самолеты со скоростью выше средней.
- `get_aeroplanes_with_keyword(keyword)` — самолеты, в позывном которых есть подстрока (без учета регистра).

## Тесты

```
poetry run pytest --cov=src --cov-report=term-missing
```

Покрытие ~97%.
