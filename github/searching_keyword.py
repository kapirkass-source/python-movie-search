from InquirerPy import inquirer

from console_ui import (
    select_page_action,
    show_movies,
    show_warning,
)
from mongodb import save_search_query


def search_by_keyword(
    connection,
    keyword: str,
    # Используем 0, если аргумент offset не передан.
    offset: int = 0,
) -> tuple[list, bool]:
    """
    Возвращает до 10 фильмов и сообщает,
    существует ли следующая страница.

    Аргументы:
        connection: подключение к базе данных MySQL.
        keyword: часть названия фильма для поиска.
        offset: количество строк, пропускаемых SQL-запросом.

    Возвращает:
        Кортеж из списка найденных фильмов и логического
        значения, указывающего на наличие следующей страницы.
    """
    query = """
        SELECT
            title
        FROM `300126_vodolazska_fp_films`
        WHERE LOWER(title) LIKE LOWER(%s)
        ORDER BY title
        LIMIT 11 OFFSET %s;
    """

    with connection.cursor() as cursor:
        cursor.execute(
            query,
            (f"%{keyword}%", offset),
        )
        # fetchall() получает все строки, которые вернул SQL-запрос.
        films = cursor.fetchall()

    # Если запрос вернул 11 строк, следующая страница существует.
    has_more = len(films) > 10

    # Возвращаем не больше 10 фильмов и признак следующей страницы.
    return films[:10], has_more


def count_keyword_results(
    connection,
    keyword: str,
) -> int:
    """
    Возвращает общее количество фильмов,
    найденных по части названия.

    Аргументы:
        connection: подключение к базе данных MySQL.
        keyword: часть названия фильма для поиска.

    Возвращает:
        Общее количество найденных фильмов.
    """
    query = """
        SELECT COUNT(*)
        FROM `300126_vodolazska_fp_films`
        WHERE LOWER(title) LIKE LOWER(%s);
    """

    with connection.cursor() as cursor:
        cursor.execute(
            query,
            (f"%{keyword}%",),
        )
        # Извлекаем количество найденных фильмов из кортежа.
        results_count = cursor.fetchone()[0]
      
    return results_count


# Главная управляющая функция файла.
def run_keyword_search(
    connection,
    collection,
) -> None:
    """
    Запускает поиск фильмов по части названия.

    Аргументы:
        connection: подключение к базе данных MySQL.
        collection: коллекция MongoDB для сохранения запросов.
    """
    # Метод inquirer.text() позволяет ввести произвольный текст,
    # а strip() удаляет пробелы по краям строки.
    keyword = inquirer.text(
        message=(
            "Enter the movie title "
            "(leave empty to return):"
        ),
        qmark="🔎",
    ).execute().strip()

    if keyword == "":
        return

    # Получаем общее количество фильмов, найденных по запросу.
    results_count = count_keyword_results(
        connection,
        keyword,
    )

    # Сохраняем поисковый запрос в коллекцию MongoDB.
    save_search_query(
        collection,
        search_type="movie_title",
        search_parameters={
            "movie_title": keyword.lower(),
        },
        results_count=results_count,
    )

    # Начинаем вывод с первой страницы.
    offset = 0

    # Повторяем поиск после каждого перехода между страницами.
    while True:
        films, has_more = search_by_keyword(
            connection,
            keyword,
            offset,
        )

        if not films:
            show_warning("No suitable films found.")
            return

        show_movies(
            films,
            offset,
            title=f'Results for "{keyword}"',
        )

        # Определяем доступность следующей и предыдущей страниц.
        action = select_page_action(
            has_more=has_more,
            has_previous=offset > 0,
        )

        # Изменяем количество строк, пропускаемых SQL-запросом.
        if action == "next":
            offset += 10
        elif action == "previous":
            offset -= 10
        else:
            return