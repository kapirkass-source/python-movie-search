from InquirerPy import inquirer

from console_ui import (
    select_page_action,
    show_error,
    show_info,
    show_movies,
    show_warning,
)
from mongodb import save_search_query


def get_categories(connection) -> list[str]:
    """
    Возвращает список всех жанров фильмов.

    Аргументы:
        connection: подключение к базе данных MySQL.
    """
    query = """
        SELECT DISTINCT category
        FROM `300126_vodolazska_fp_films`
        ORDER BY category;
    """

    with connection.cursor() as cursor:
        cursor.execute(query)
        # fetchall() получает все строки, которые вернул текущий SQL-запрос.
        categories = cursor.fetchall()

    # Извлекаем название жанра из каждого кортежа
    # и возвращаем список строк.
    return [
        category[0]
        for category in categories
    ]


def get_year_range(
    connection,
) -> tuple[int, int]:
    """
    Возвращает минимальный и максимальный
    год выпуска фильмов.

    Аргументы:
        connection: подключение к базе данных MySQL.
    """
    query = """
        SELECT
            MIN(release_year),
            MAX(release_year)
        FROM `300126_vodolazska_fp_films`;
    """

    with connection.cursor() as cursor:
        cursor.execute(query)
        # Получаем одну строку результата и распаковываем кортеж.
        min_year, max_year = cursor.fetchone()

    return min_year, max_year


def search_by_category_and_year(
    connection,
    category: str,
    start_year: int,
    end_year: int,
    # Используем 0, если аргумент offset не передан.
    offset: int = 0,
) -> tuple[list, bool]:
    """
    Возвращает до 10 фильмов выбранного жанра
    и диапазона годов.

    Аргументы:
        connection — подключение к базе данных MySQL.
        category — выбранный жанр фильма.
        start_year — начальный год диапазона.
        end_year — конечный год диапазона.
        offset — это переменная Python, значение которой передаётся в 
            placeholder %s в SQL-запросе

    Функция возвращает кортеж из двух элементов:
    list — список найденных фильмов;
    bool — логическое значение, существуют ли фильмы для следующей страницы.
    """
    query = """
        SELECT title
        FROM `300126_vodolazska_fp_films`
        WHERE category = %s
            AND release_year BETWEEN %s AND %s
        ORDER BY title
        LIMIT 11 OFFSET %s;
    """

    with connection.cursor() as cursor:
        cursor.execute(
            query,
            (
                category,
                start_year,
                end_year,
                offset,
            ),
        )
        # fetchall() получает все строки, которые вернул текущий SQL-запрос.
        films = cursor.fetchall()

    # Если запрос вернул 11 строк, следующая страница существует.
    has_more = len(films) > 10
    
    return films[:10], has_more


def count_category_results(
    connection,
    category: str,
    start_year: int,
    end_year: int,
) -> int:
    """
    Возвращает общее количество фильмов
    выбранного жанра и диапазона годов.

    Аргументы:
        connection — подключение к базе данных MySQL.
        category — выбранный жанр фильма.
        start_year — начальный год диапазона.
        end_year — конечный год диапазона.
    """
    query = """
        SELECT COUNT(*)
        FROM `300126_vodolazska_fp_films`
        WHERE category = %s
            AND release_year BETWEEN %s AND %s;
    """

    with connection.cursor() as cursor:
        cursor.execute(
            query,
            (
                category,
                start_year,
                end_year,
            ),
        )
        # Извлекаем количество найденных фильмов из кортежа.
        results_count = cursor.fetchone()[0]
              
    return results_count


def request_year(
    message: str,
    min_year: int,
    max_year: int,
    allow_empty: bool = False,
) -> str:
    """
    Запрашивает год и проверяет введённое значение.

    Аргументы:
        message: текст, показываемый пользователю перед вводом.
        min_year: минимальный допустимый год.
        max_year: максимальный допустимый год.
        allow_empty: разрешает пустой ввод, если равен True.
    
    Возвращает:
        Введённый год или пустую строку.
    """

    def validate_year(value: str) -> bool:
        """
        Проверяет пустой ввод, формат и допустимый диапазон года.
        """
        value = value.strip()

        if allow_empty and value == "":
            return True

        return (
            value.isdigit()
            and min_year <= int(value) <= max_year
        )

    return inquirer.text(
        # Слева — параметр inquirer.text(),
        # справа — параметр функции request_year().
        message=message,
        validate=validate_year,
        # invalid_message выводится, если validate_year() вернёт False.
        invalid_message=(
            f"Enter an integer from "
            f"{min_year} to {max_year}."
        ),
        qmark="📅",
    ).execute().strip()


# Главная управляющая функция файла.
def run_category_search(
    connection,
    collection,
) -> None:
    """
    Запускает поиск по жанру и диапазону годов.

    Аргументы:
        connection — подключение к базе данных MySQL.
        collection — коллекция MongoDB для сохранения запросов.
    """
    
    # Вызываем get_categories() и сохраняем список жанров
    # в переменной categories.
    categories = get_categories(connection)

    # Вызываем функцию get_year_range() и 
    # распаковываем кортеж, сохраняя в переменные 
    # минимальный и максимальный годы соответственно
    min_year, max_year = get_year_range(connection)

    selected_category = inquirer.select(
        message="Select a genre:",
        choices=[
            # Списковое включение преобразует список строк
            # в список словарей. Для каждого жанра создаётся:
                # name — текст, который видит пользователь;
                # value — значение, которое получает программа.
            # Оператор * распаковывает словари во внешний
            # список choices.
            *[
                {
                    "name": f"{number}. {category}",
                    "value": category,
                }
                for number, category in enumerate(
                    categories,
                    start=1,
                )
            ],
            {
                "name": "Return to the main menu",
                "value": None,
            },
        ],
        pointer="❯",
        qmark="🎭",
        cycle=True,
    ).execute()

    if selected_category is None:
        return

    show_info(
        f"Available release years: "
        f"{min_year}–{max_year}."
    )

    start_year_input = request_year(
        message=(
            "Enter the start year "
            "or a specific year:"
        ),
        min_year=min_year,
        max_year=max_year,
    )

    start_year = int(start_year_input)

    end_year_input = request_year(
        message=(
            "Enter the end year "
            "(leave empty for the specific year):"
        ),
        min_year=min_year,
        max_year=max_year,
        allow_empty=True,
    )

    if end_year_input == "":
        end_year = start_year
    else:
        end_year = int(end_year_input)

    if start_year > end_year:
        show_error(
            "The start year cannot be greater "
            "than the end year."
        )
        return

    # Вызываем count_category_results(), получаем общее
    # количество найденных фильмов и сохраняем его
    # в переменной results_count.
    results_count = count_category_results(
        connection,
        selected_category,
        start_year,
        end_year,
    )

    # Сохраняем запрос в коллекцию MongoDB
    save_search_query(
        collection,
        search_type="genre_and_year",
        search_parameters={
            "genre": selected_category,
            "start_year": start_year,
            "end_year": end_year,
        },
        results_count=results_count,
    )

    offset = 0

    # Запускаем цикл для передвижения по страницам
    while True:
        # Вызываем search_by_category_and_year() и
        # распаковываем кортеж в переменные films и has_more.
        films, has_more = search_by_category_and_year(
            connection,
            selected_category,
            start_year,
            end_year,
            offset,
        )

        if not films:
            # Если список пуст, вызываем show_warning()
            # и возвращаемся в главное меню.
            show_warning(
                "No movies were found matching "
                "the specified parameters."
            )
            return

        # Для непустого списка вызываем show_movies().
        show_movies(
            films,
            offset,
            title=(
                f"{selected_category}: "
                f"{start_year}–{end_year}"
            ),
        )

        # Вызываем select_page_action(), которая предлагает
        # доступные действия для навигации и возврата в меню.
        action = select_page_action(
            has_more=has_more,
            has_previous=offset > 0,
        )

        # В зависимости от того, что вернула функция,
        # увеличиваем или уменьшаем offset.
        # Значение offset передаётся в placeholder %s
        # SQL-запроса.
        if action == "next":
            offset += 10
        elif action == "previous":
            offset -= 10
        else:
            return