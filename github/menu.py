from InquirerPy import inquirer

from console_ui import (
    show_app_title,
    show_success,
)
from mongodb import (
    show_popular_queries,
    show_recent_unique_queries,
)
from searching_category import run_category_search
from searching_keyword import run_keyword_search


def menu(connection, collection) -> None:
    """
    Показывает главное меню приложения и обрабатывает выбор пользователя.

    Аргументы:
        connection: подключение к базе данных MySQL.
        collection: коллекция MongoDB.
    """
    show_app_title()

    # Повторяем показ меню, пока пользователь не выберет выход.
    while True:
        user_choice = inquirer.select(
            message="Select an option:",
            choices=[
                {
                    "name": "Search for a movie by title",
                    "value": "keyword",
                },
                {
                    "name": "Search by genre and year",
                    "value": "category",
                },
                {
                    "name": "Five popular search queries",
                    "value": "popular",
                },
                {
                    "name": "Five recent unique search queries",
                    "value": "recent",
                },
                {
                    "name": "Exit",
                    "value": "exit",
                },
            ],
            pointer="❯",
            qmark="🎬",
            cycle=True,
        ).execute()

        if user_choice == "keyword":
            run_keyword_search(
                connection,
                collection,
            )
        elif user_choice == "category":
            run_category_search(
                connection,
                collection,
            )
        elif user_choice == "popular":
            show_popular_queries(collection)
        elif user_choice == "recent":
            show_recent_unique_queries(collection)
        elif user_choice == "exit":
            show_success("Goodbye!")
            return

# Переменная user_choice - результат вызова метода select(), который создает список выбора.
#     Параменты метода select:
#     message - текст, который пользователь видит над вариантами меню;
#     choices - вариант выбора меню (представлен словарём с двумя ключами:
#         name — что видит пользователь
#         value — что получает программа после выбора);
#     pointer - определяет символ, который показывает текущий выбранный пункт;
#     qmark - задаёт значок перед строкой выбора меню;
#     cycle - отвечает за циклическое перемещение по меню.
#     Метод execute() запускает выполнение настроек меню.