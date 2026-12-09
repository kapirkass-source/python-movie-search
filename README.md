# Movie Search

## Project overview / О проекте

A Python command-line application for searching movies in the Sakila MySQL database and analyzing search history stored in MongoDB.

**Skills demonstrated:** Python modular architecture, parameterized SQL queries, JOINs and views, pagination, MongoDB aggregation pipelines, input validation, exception handling, and interactive terminal UI.

**Tech stack:** Python · MySQL · MongoDB · PyMySQL · PyMongo · Rich · InquirerPy

## Application Demo / Демонстрация приложения

### Main menu / Главное меню

Interactive navigation through search and analytics features.

![Main menu / Главное меню](movie_search_screenshots/1.png)

### Keyword search / Поиск по названию

Partial title search: eight results for the keyword run.

![Keyword search / Поиск по названию](movie_search_screenshots/2.png)

### Genre and year search / Поиск по жанру и годам

Family movies released between 2000 and 2025.

![Genre and year search / Поиск по жанру и годам](movie_search_screenshots/3.png)

### Pagination / Постраничный вывод

Action movies: navigation from results 1–10 to 11–20.

![Pagination / Постраничный вывод](movie_search_screenshots/4.png)

### Popular queries / Популярные запросы

Top five search queries ranked by frequency using MongoDB aggregation.

![Popular queries / Популярные запросы](movie_search_screenshots/5.png)

### Recent unique queries / Последние уникальные запросы

Five recent distinct queries with result counts and timestamps.

![Recent unique queries / Последние уникальные запросы](movie_search_screenshots/6.png)

## Quick start (EN)

1. Install Python 3.9+, MySQL with the Sakila database, and configure access to MongoDB.
2. Run `python -m pip install -r requirements.txt`.
3. Copy the two configuration templates to `config_mysql.py` and `config_mongodb.py` and supply your own connection settings. MySQL requires read and view creation/replacement privileges; MongoDB requires collection read/write access.
4. Run `python main.py`.

Never commit real credentials. Local configuration files are excluded via `.gitignore`.

## Подробная документация (RU)

Консольное приложение для поиска фильмов в базе данных **Sakila (MySQL)**.  
Информация о выполненных поисковых запросах сохраняется в **MongoDB**.

## Возможности приложения

- поиск фильмов по части названия;
- поиск по жанру и диапазону годов выпуска;
- постраничный вывод результатов по 10 фильмов;
- переход к следующей и предыдущей странице;
- сохранение истории поисковых запросов;
- вывод пяти самых популярных запросов;
- вывод пяти последних уникальных запросов;
- отображение количества найденных фильмов, топа уникальных запросов и времени поиска.

## Используемые технологии

- **Python** — основной язык разработки;
- **MySQL / PyMySQL** — получение информации о фильмах;
- **MongoDB / PyMongo** — хранение и анализ истории запросов;
- **Rich** — оформление заголовков, сообщений и таблиц;
- **InquirerPy** — интерактивное меню, ввод данных и навигация.

## Структура проекта

### `main.py`

Точка входа в приложение. Устанавливает подключения к MySQL и MongoDB, после чего запускает главное меню.

### `menu.py`

Содержит главное меню и перенаправляет пользователя к выбранной функции: поиску фильмов, просмотру популярных или последних запросов.

### `console_ui.py`

Отвечает за внешний вид консольного приложения: заголовок, информационные сообщения, предупреждения, ошибки, таблицы с фильмами и историей запросов, а также выбор действия при постраничном просмотре.

### `searching_keyword.py`

Выполняет поиск фильмов по ключевому слову в названии, подсчитывает количество результатов и управляет постраничным выводом.

### `searching_category.py`

Получает список жанров и доступный диапазон годов, проверяет введённые данные и выполняет поиск фильмов по жанру и годам выпуска.

### `mongodb.py`

Сохраняет историю поиска в MongoDB и содержит агрегирующие запросы для получения пяти популярных и пяти последних уникальных поисковых запросов.

### `config_mysql.py`

Хранит словарь `MYSQL_CONFIG` с параметрами подключения к MySQL. Функций в файле нет.

### `config_mongodb.py`

Хранит адрес подключения, название базы данных и коллекции MongoDB. Функций в файле нет.

## Структура функций и их взаимосвязи

Стрелка `A → B` означает: **функция A вызывает функцию B**.

### Общая последовательность работы

```mermaid
flowchart TD
    A["main()"] --> B["create_films_view()"]
    A --> C["menu()"]
    C --> D["run_keyword_search()"]
    C --> E["run_category_search()"]
    C --> F["show_popular_queries()"]
    C --> G["show_recent_unique_queries()"]
```

На диаграммах отдельных файлов под названием каждой импортированной функции указан файл-источник. Если такой подписи нет, функция создана непосредственно в рассматриваемом файле.

### `main.py`

```mermaid
flowchart TD
    A["main()"] --> B["create_films_view()"]
    A --> C["menu()<br/><span style='color:#2563EB'>menu.py</span>"]
    A --> D["show_error()<br/><span style='color:#2563EB'>console_ui.py</span>"]
```

| Функция | Назначение |
| --- | --- |
| `create_films_view()` | Создаёт или обновляет SQL-представление с фильмами, жанрами и годами. |
| `main()` | Подключается к MySQL и MongoDB, создаёт представление и запускает меню. |

`main()` — управляющая функция файла. Она использует `create_films_view()`, `menu()` и `show_error()`.

### `menu.py`

```mermaid
flowchart TD
    A["menu()"] --> B["show_app_title()<br/><span style='color:#2563EB'>console_ui.py</span>"]
    A --> C["run_keyword_search()<br/><span style='color:#2563EB'>searching_keyword.py</span>"]
    A --> D["run_category_search()<br/><span style='color:#2563EB'>searching_category.py</span>"]
    A --> E["show_popular_queries()<br/><span style='color:#2563EB'>mongodb.py</span>"]
    A --> F["show_recent_unique_queries()<br/><span style='color:#2563EB'>mongodb.py</span>"]
    A --> G["show_success()<br/><span style='color:#2563EB'>console_ui.py</span>"]
```

В файле создана одна функция — `menu()`. Она получает выбор пользователя и вызывает нужную функцию из другого модуля.

### `searching_keyword.py`

```mermaid
flowchart TD
    A["run_keyword_search()"] --> B["count_keyword_results()"]
    A --> C["search_by_keyword()"]
    A --> D["save_search_query()<br/><span style='color:#2563EB'>mongodb.py</span>"]
    A --> E["show_warning()<br/><span style='color:#2563EB'>console_ui.py</span>"]
    A --> F["show_movies()<br/><span style='color:#2563EB'>console_ui.py</span>"]
    A --> G["select_page_action()<br/><span style='color:#2563EB'>console_ui.py</span>"]
```

| Функция | Назначение |
| --- | --- |
| `search_by_keyword()` | Получает из MySQL до 10 фильмов и определяет наличие следующей страницы. |
| `count_keyword_results()` | Подсчитывает общее количество найденных фильмов. |
| `run_keyword_search()` | Запрашивает название, сохраняет запрос и управляет выводом страниц. |

`run_keyword_search()` — управляющая функция. Она объединяет работу двух функций этого файла и функций из `mongodb.py` и `console_ui.py`.

### `searching_category.py`

```mermaid
flowchart TD
    A["run_category_search()"] --> B["get_categories()"]
    A --> C["get_year_range()"]
    A --> D["request_year()"]
    D --> E["validate_year()<br/>внутри request_year()"]
    A --> F["count_category_results()"]
    A --> G["search_by_category_and_year()"]
    A --> H["save_search_query()<br/><span style='color:#2563EB'>mongodb.py</span>"]
    A --> I["show_info(), show_error(), show_warning()<br/><span style='color:#2563EB'>console_ui.py</span>"]
    A --> J["show_movies()<br/><span style='color:#2563EB'>console_ui.py</span>"]
    A --> K["select_page_action()<br/><span style='color:#2563EB'>console_ui.py</span>"]
```

| Функция | Назначение |
| --- | --- |
| `get_categories()` | Получает из MySQL список жанров. |
| `get_year_range()` | Получает минимальный и максимальный годы выпуска. |
| `search_by_category_and_year()` | Выполняет поиск по жанру и диапазону годов. |
| `count_category_results()` | Подсчитывает общее количество найденных фильмов. |
| `request_year()` | Запрашивает и проверяет введённый год. |
| `validate_year()` | Внутренняя функция `request_year()`, которая возвращает результат проверки: `True` или `False`. |
| `run_category_search()` | Управляет всем процессом поиска по жанру и годам. |

`run_category_search()` — главная управляющая функция файла.  
`validate_year()` существует только внутри `request_year()` и вызывается библиотекой InquirerPy при проверке ввода.

### `mongodb.py`

```mermaid
flowchart TD
    A["show_popular_queries()"] --> B["get_popular_queries()"]
    A --> C["show_popular_queries_table()<br/><span style='color:#2563EB'>console_ui.py</span>"]
    A --> D["show_warning()<br/><span style='color:#2563EB'>console_ui.py</span>"]
    E["show_recent_unique_queries()"] --> F["get_recent_unique_queries()"]
    E --> G["show_recent_queries_table()<br/><span style='color:#2563EB'>console_ui.py</span>"]
    E --> D
    H["save_search_query()"]
```

| Функция | Назначение |
| --- | --- |
| `save_search_query()` | Сохраняет параметры запроса, количество результатов и время в MongoDB. |
| `get_popular_queries()` | Получает пять самых популярных запросов. |
| `get_recent_unique_queries()` | Получает пять последних уникальных запросов. |
| `show_popular_queries()` | Получает популярные запросы и передаёт их в таблицу. |
| `show_recent_unique_queries()` | Получает последние запросы и передаёт их в таблицу. |

В этом файле функции разделены на два уровня:

- `get_...()` получает данные из MongoDB;
- `show_...()` управляет получением и выводом данных.

### `console_ui.py`

```mermaid
flowchart TD
    A["console_ui.py"] --> B["Сообщения"]
    A --> C["Таблицы"]
    A --> D["Навигация"]
    B --> E["show_app_title(), show_info(), show_error()"]
    B --> F["show_success(), show_warning()"]
    C --> G["show_movies()"]
    C --> H["show_popular_queries_table()"]
    C --> I["show_recent_queries_table()"]
    D --> J["select_page_action()"]
```

| Функция | Назначение |
| --- | --- |
| `show_app_title()` | Выводит название приложения в рамке. |
| `show_info()` | Выводит информационное сообщение. |
| `show_error()` | Выводит сообщение об ошибке. |
| `show_success()` | Выводит сообщение об успешном действии. |
| `show_warning()` | Выводит предупреждение. |
| `show_movies()` | Формирует таблицу найденных фильмов. |
| `select_page_action()` | Формирует меню перехода между страницами. |
| `show_popular_queries_table()` | Формирует таблицу популярных запросов. |
| `show_recent_queries_table()` | Формирует таблицу последних уникальных запросов. |

Функции этого файла не управляют поиском и не обращаются к базам данных. Они получают готовые данные и отвечают только за интерфейс.

### Файлы конфигурации

```mermaid
flowchart LR
    A["config_mysql.py"] --> B["MYSQL_CONFIG"]
    C["config_mongodb.py"] --> D["MONGODB_URI"]
    C --> E["MONGODB_DATABASE"]
    C --> F["MONGODB_COLLECTION"]
```

В конфигурационных файлах нет функций: они содержат значения, которые импортирует `main.py`.

## Запуск приложения

```bash
python main.py
```

### Подготовка окружения

1. Установите Python 3.9 или новее, MySQL с базой Sakila и MongoDB.
2. Установите зависимости: `python -m pip install -r requirements.txt`.
3. Скопируйте `config_mysql.example.py` в `config_mysql.py`, а `config_mongodb.example.py` — в `config_mongodb.py`.
4. Укажите собственные параметры подключения. MySQL-пользователю нужны права чтения таблиц и создания/замены представления; MongoDB-пользователю — права чтения и записи коллекции.
5. Запустите `python main.py`.

Реальные конфигурационные файлы исключены из Git через `.gitignore`. Не публикуйте пароли.

## Результат

Проект объединяет работу с реляционной и нереляционной базами данных, SQL-запросы, MongoDB Aggregation Pipeline, валидацию пользовательского ввода и создание удобного интерактивного интерфейса в консоли.
