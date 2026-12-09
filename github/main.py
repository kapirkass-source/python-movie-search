import pymysql

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from config_mysql import MYSQL_CONFIG
from config_mongodb import (
    MONGODB_COLLECTION,
    MONGODB_DATABASE,
    MONGODB_URI,
)
from console_ui import show_error
from menu import menu


def create_films_view(connection) -> None:
    """
    Создаёт или обновляет представление с фильмами,
    жанрами и годами выпуска.

     Аргументы:
        connection: подключение к базе данных MySQL.
    """
    query = """
        CREATE OR REPLACE VIEW
            `300126_vodolazska_fp_films` AS
        SELECT
            f.film_id,
            f.title,
            f.description,
            f.release_year,
            c.category_id,
            c.name AS category
        FROM film AS f
        JOIN film_category AS fc
            ON f.film_id = fc.film_id
        JOIN category AS c
            ON fc.category_id = c.category_id;
    """

    with connection.cursor() as cursor:
        cursor.execute(query)


def main() -> None:
    """
    Главная функция, запускающая приложение.
    """
    try:
        with pymysql.connect(**MYSQL_CONFIG) as connection:
            create_films_view(connection)

            with MongoClient(MONGODB_URI) as mongo_connection:
                # Команда ping проверяет доступность сервера MongoDB
                mongo_connection.admin.command("ping")

                database = mongo_connection[MONGODB_DATABASE]
                collection = database[MONGODB_COLLECTION]

                menu(connection, collection)

    except pymysql.MySQLError as error:
        show_error(f"MySQL connection error: {error}")
    except PyMongoError as error:
        show_error(f"MongoDB connection error: {error}")
    # Одним блоком обрабатываются два вида прерывания:
    # KeyboardInterrupt — пользователь нажал Ctrl + C;
    # EOFError — программа неожиданно перестала получать ввод.
    except (KeyboardInterrupt, EOFError):
        show_error("The program was interrupted.")


# Запускаем main() только при прямом запуске этого файла,
# но не при его импорте в другой модуль.

if __name__ == "__main__":
    main()

# __main__ - имя, присвоенное Python главному файлу 
#            (этот файл является точкой запуска программы)
# __name__ - имя собственной переменной каждого файла, присвоенное Python 
#            (переменная, которая сообщает файлу, под каким именем Python сейчас его выполняет).