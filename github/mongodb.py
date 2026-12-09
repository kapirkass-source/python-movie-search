from datetime import datetime, timezone

from console_ui import (
    show_popular_queries_table,
    show_recent_queries_table,
    show_warning,
)


def save_search_query(
    collection,
    search_type: str,
    search_parameters: dict,
    results_count: int,
) -> None:
    """
    Сохраняет поисковый запрос в MongoDB.

     Аргументы:
        collection: коллекция MongoDB.
        search_type: тип выполненного поиска.
        search_parameters: параметры поискового запроса.
        results_count: общее количество найденных фильмов.
    """
    # Формируем документ с параметрами и результатами поиска.
    document = {
        "search_type": search_type,
        "search_by": search_parameters,
        "results_count": results_count,
        # Сохраняем дату и время выполнения запроса в UTC.
        "created_at": datetime.now(timezone.utc),
    }
    
    # Добавляем документ в коллекцию MongoDB.
    collection.insert_one(document)


def get_popular_queries(collection) -> list:
    """
     Возвращает пять самых популярных поисковых запросов.

    Аргументы:
        collection: коллекция MongoDB.

    Возвращает:
        Список из пяти наиболее часто выполнявшихся запросов.
    """
    pipeline = [
        # Группируем одинаковые запросы по типу
        # и параметрам поиска.
        {
            "$group": {
                "_id": {
                    "search_type": "$search_type",
                    "search_by": "$search_by",
                },
                # Подсчитываем количество запросов в каждой группе.
                "search_count": {
                    "$sum": 1,
                },
            }
        },
        # Сортируем группы по количеству запросов
        # в порядке убывания.
        {
            "$sort": {
                "search_count": -1,
            }
        },
        # Оставляем первые пять популярных запросов.
        {
            "$limit": 5,
        },
    ]

    # Выполняем pipeline и преобразуем курсор MongoDB в список.
    return list(
        collection.aggregate(pipeline)
    )


def show_popular_queries(collection) -> None:
    """
    Получает и выводит пять популярных запросов.

    Аргументы:
        collection: коллекция MongoDB.
    """
    # Получаем пять популярных запросов из MongoDB.
    popular_queries = get_popular_queries(
        collection
    )

    # Если список пуст, выводим предупреждение.
    if not popular_queries:
        show_warning(
            "There are no saved search queries."
        )
        return

    # Передаём полученные запросы в функцию вывода таблицы.
    show_popular_queries_table(
        popular_queries
    )

    
def get_recent_unique_queries(
    collection,
) -> list:
    """
    Возвращает пять последних уникальных поисковых запросов.

    Аргументы:
        collection: коллекция MongoDB.

    Возвращает:
        Список из пяти последних уникальных запросов.
    """
    pipeline = [
        # Сортируем документы в порядке убывания,
        # чтобы $first получил данные последнего запроса.
        {
            "$sort": {
                "created_at": -1,
            }
        },
        # Объединяем одинаковые запросы по типу
        # и параметрам поиска.
        {
            "$group": {
                "_id": {
                    "search_type": "$search_type",
                    "search_by": "$search_by",
                },
                # Получаем количество результатов из последнего запроса.
                "results_count": {
                    "$first": "$results_count",
                },
                # Получаем дату последнего выполнения запроса.
                "last_searched_at": {
                    "$first": "$created_at",
                },
            }
        },
        # Сортируем уникальные запросы по времени
        # последнего выполнения.
        {
            "$sort": {
                "last_searched_at": -1,
            }
        },
        # Оставляем пять последних уникальных запросов.
        {
            "$limit": 5,
        },
    ]

    # Выполняем pipeline и преобразуем курсор MongoDB в список.
    return list(
        collection.aggregate(pipeline)
    )


def show_recent_unique_queries(
    collection,
) -> None:
    """
    Получает и выводит пять последних уникальных запросов.

    Аргументы:
        collection: коллекция MongoDB.
    """
    # Получаем последние уникальные запросы из MongoDB.
    recent_queries = get_recent_unique_queries(
        collection
    )

    # Если список пуст, выводим предупреждение.
    if not recent_queries:
        show_warning(
            "There are no saved search queries."
        )
        return

    # Передаём полученные запросы в функцию вывода таблицы.
    show_recent_queries_table(
        recent_queries
    )


