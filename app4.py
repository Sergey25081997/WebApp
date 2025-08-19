from fastapi import FastAPI, status, HTTPException  # Импорты FastAPI, статусов и HTTP исключений
from pydantic import BaseModel  # Импорт базовой модели для описания данных
import json  # Работа с JSON файлами


# Определяем Pydantic модель User для валидации и описания структуры данных пользователя
class User(BaseModel):
    username: str  # Логин пользователя
    fullname: str  # Полное имя пользователя
    age: int       # Возраст пользователя


app = FastAPI()  # Создаем экземпляр приложения FastAPI


def _get_users() -> list[dict]:
    """
    Вспомогательная функция для загрузки списка пользователей из файла users.json.

    Возвращает:
        list[dict]: список пользователей в виде словарей
    """
    with open("users.json", "r", encoding="utf-8") as f:
        return json.load(f)


def write_users(users: list[dict]):
    """
    Записывает список пользователей в файл users.json.

    Args:
        users (list[dict]): список пользователей для записи
    """
    with open("users.json", "w", encoding="utf-8") as f:
        json.dump(users, f)


def get_pydantic_users() -> list[User]:
    """
    Преобразует список словарей пользователей в список объектов User Pydantic.

    Возвращает:
        list[User]: список пользователей в виде Pydantic моделей
    """
    users = _get_users()
    return [
        User(**user)  # Распаковываем словарь в поля модели User
        for user in users
    ]


def get_usernames() -> set[str]:
    """
    Получает множество всех текущих username из файла.

    Возвращает:
        set[str]: уникальные имена пользователей
    """
    users = _get_users()
    return {user["username"] for user in users}


def write_new_user(u: User):
    """
    Добавляет нового пользователя в файл users.json.

    Args:
        u (User): объект пользователя для записи
    """
    data = _get_users()
    data.append(u.model_dump())  # Преобразуем Pydantic модель в словарь
    with open("users.json", "w", encoding="utf-8") as f:
        json.dump(data, f)


@app.delete("/users/{username}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(username: str):
    """
    Удаляет пользователя по username из файла users.json.

    Args:
        username (str): имя пользователя для удаления

    Возвращает:
        None при успешном удалении (HTTP 204 No Content)

    Выбрасывает:
        HTTPException 404 если пользователь не найден
    """
    users = _get_users()
    # Фильтруем список пользователей, исключая пользователя с заданным username
    users_filtered = [user for user in users if user["username"] != username]

    if len(users_filtered) == len(users):
        # Если длина не поменялась — пользователь не найден
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "User not found"}
        )

    # Записываем обновленный список без удаленного пользователя
    write_users(users_filtered)
    return None


@app.post("/users", status_code=status.HTTP_201_CREATED)
async def create_user(user_data: User) -> User:
    """
    Создает нового пользователя, если username уникален.

    Args:
        user_data (User): данные нового пользователя из запроса

    Возвращает:
        User: созданный пользователь

    Выбрасывает:
        HTTPException 400, если username уже занят
    """
    usernames = get_usernames()
    if user_data.username in usernames:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "Username is taken"}
        )
    write_new_user(user_data)  # Сохраняем нового пользователя в файл
    return user_data


@app.get("/users", status_code=status.HTTP_200_OK)
async def get_all_users() -> list[User]:
    """
    Возвращает список всех зарегистрированных пользователей.

    Возвращает:
        list[User]: список пользователей
    """
    return get_pydantic_users()


"""
Краткое описание работы кода:

1. Используется Pydantic модель User для типизации и валидации данных.
2. Пользователи читаются и записываются из/в файл users.json.
3. При создании нового пользователя проверяется уникальность username и возвращается 400 ошибка, если имя занято.
4. Возвращается список пользователей с типизацией.
5. При удалении пользователя:
   - Считывается список всех пользователей.
   - Создается новый список без пользователя с заданным username.
   - Если пользователь не найден — возвращается ошибка 404.
   - Иначе обновленный список записывается обратно и возвращается статус 204 No Content.
"""



    
