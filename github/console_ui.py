from datetime import timezone

from InquirerPy import inquirer
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table


# Console — класс библиотеки Rich для форматированного вывода.
# console — переменная, хранящая созданный объект класса Console.
console = Console()

def show_app_title() -> None:
    """
    Выводит название приложения в рамке,
    размер которой подстраивается под содержимое.
    """
    # Метод print() обрабатывает стили библиотеки Rich.
    console.print(
        # Метод fit() подстраивает размер рамки под содержимое.
        Panel.fit(
            "[bold bright_cyan]🎬 MOVIE SEARCH[/bold bright_cyan]\n"
            "[cyan]Search movies in the Sakila database[/cyan]",
            border_style="grey50",
        )
    )


def show_info(message: str) -> None:
    """
    Выводит информационное сообщение.

    Аргументы:
        message: текс информационного сообщения.
    """
    console.print(
        f"[cyan]ℹ {message}[/cyan]"
    )


def show_success(message: str) -> None:
    """
    Выводит сообщение об успешном действии зеленым цветом.

    Аргументы:
        message: текст сообщения об успешном действии.
    """
    console.print(
        f"[bold green]✓ {message}[/bold green]"
    )


def show_warning(message: str) -> None:
    """
    Выводит предупреждение жёлтым цветом.

    Аргументы:
        message: текст предупреждения.
    """
    console.print(
        f"[yellow]⚠ {message}[/yellow]"
    )


def show_error(message: str) -> None:
    """
    Выводит сообщение об ошибке красным цветом.

    Аргументы:
        message: текст сообщения об ошибке.
    """
    console.print(
        f"[bold red]✗ {message}[/bold red]"
    )


def show_movies(
    films: list,
    offset: int,
    title: str,
) -> None:
    """
    Выводит найденные фильмы в виде таблицы.

    Аргументы:
        films: список найденных фильмов.
        offset: количество пропущенных результатов.
        title: заголовок таблицы.

    Table — класс библиотеки Rich.

    Аргументы класса Table:
    title — заголовок таблицы;
    box — стиль рамки из импортированного модуля box;
    border_style — цвет рамки таблицы;
    header_style — стиль заголовков колонок.

    Методы объекта Table:
    add_column() — добавляет колонку:
        justify — выравнивание данных;
        style — стиль данных;
        no_wrap — запрещает перенос содержимого.

    add_row() — добавляет строку:
        каждый позиционный аргумент соответствует
        отдельной колонке таблицы.
    """
    table = Table(
        title=title,
        # box слева — параметр класса Table
        # box.ROUNDED справа — стиль рамки из модуля box
        box=box.ROUNDED,
        border_style="grey50",
        header_style="bold magenta",
    )

    table.add_column(
        "№",
        justify="right",
        style="cyan",
        no_wrap=True,
    )
    table.add_column(
        "Movie title",
        style="white",
    )

    # Добавляем найденные фильмы в таблицу.
    for number, film in enumerate(
        films,
        start=offset + 1,
    ):
        # SQL-запрос возвращает каждую строку в виде кортежа.
        movie_title = film[0]

        # Аргументы соответствуют колонкам «№» и «Movie title».
        table.add_row(
            str(number),
            movie_title,
        )

    console.print(table)


def select_page_action(
    has_more: bool,
    has_previous: bool,
) -> str:
    """
    Предлагает доступные действия после вывода фильмов.
    
    Аргументы:
        has_more: указывает, существует ли следующая страница.
        has_previous: указывает, существует ли предыдущая страница.
    
    Возвращает:
        Выбранное действие: "next", "previous" или "menu".
    """
    
    choices = []

    if has_more:
        choices.append(
            {
                "name": "Next page →",
                "value": "next",
            }
        )

    if has_previous:
        choices.append(
            {
                "name": "← Previous page",
                "value": "previous",
            }
        )

    choices.append(
        {
            "name": "Return to the main menu",
            "value": "menu",
        }
    )

    return inquirer.select(
        message="What would you like to do?",
        choices=choices,
        pointer="❯",
        qmark="🎬",
        cycle=False,
    ).execute()
    

def show_popular_queries_table(
    popular_queries: list,
) -> None:
    """
    Выводит популярные запросы в виде таблицы.
    
    Аргументы:
        popular_queries: список популярных запросов,
            полученных из MongoDB.
        """

    table = Table(
        title="Five popular search queries",
        box=box.ROUNDED,
        border_style="grey50",
        header_style="bold magenta",
    )

    table.add_column(
        "№",
        justify="right",
        style="cyan",
    )
    table.add_column("Search parameters")
    table.add_column(
        "Searches",
        justify="right",
        style="white",
    )
    
    # Перебираем популярные запросы и присваиваем
    # каждому запросу порядковый номер, начиная с 1.
    for number, item in enumerate(
        popular_queries,
        start=1,
    ):
    
        # В результате группировки поле _id содержит словарь
        # с типом поиска и параметрами поиска.
        search_type = item["_id"]["search_type"]
        search_by = item["_id"]["search_by"]

        if search_type == "movie_title":
            description = (
                f"Movie title: "
                f"{search_by['movie_title']}"
            )
        else:
            description = (
                f"Genre: {search_by['genre']}, "
                f"years: {search_by['start_year']}-"
                f"{search_by['end_year']}"
            )

        table.add_row(
            str(number),  # Соответствует колонке «№».
            description,  # Соответствует колонке «Search parameters».
            str(item["search_count"]),  # Соответствует колонке «Searches».
        )

    console.print(table)


def show_recent_queries_table(
    recent_queries: list,
) -> None:
    """
    Выводит последние уникальные запросы в виде таблицы.
    
    Аргументы:
        recent_queries: список последних уникальных запросов,
            полученных из MongoDB.
    """
    table = Table(
        title="Five recent unique search queries",
        box=box.ROUNDED,
        border_style="grey50",
        header_style="bold magenta",
    )

    table.add_column(
        "№",
        justify="right",
        style="cyan",
    )
    table.add_column(
        "Search parameters",
        style="white",
    )
    table.add_column(
        "Results",
        justify="right",
        style="white",
    )
    table.add_column(
        "Last searched",
        style="white",
    )

    for number, item in enumerate(
        recent_queries,
        start=1,
    ):
        search_type = item["_id"]["search_type"]
        search_by = item["_id"]["search_by"]

        if search_type == "movie_title":
            description = (
                f"Movie title: "
                f"{search_by['movie_title']}"
            )
        else:
            description = (
                f"Genre: {search_by['genre']}, "
                f"years: {search_by['start_year']}-"
                f"{search_by['end_year']}"
            )

        last_searched_at = item[
            "last_searched_at"
        ]
        
        # Если часовой пояс не указан, создаём новый объект
        # datetime и указываем, что время записано в UTC.
        if last_searched_at.tzinfo is None:
            last_searched_at = last_searched_at.replace(
                tzinfo=timezone.utc
            )

        # Метод astimezone() переводит UTC-время в местное время,
        # установленное на компьютере.
        local_time = last_searched_at.astimezone()

        # Метод strftime() преобразует объект datetime
        # в отформатированную строку для таблицы.
        formatted_time = local_time.strftime(
            "%d-%m-%Y %H:%M:%S"
        )

        table.add_row(
            str(number),
            description,
            str(item["results_count"]),
            formatted_time,
        )

    console.print(table)