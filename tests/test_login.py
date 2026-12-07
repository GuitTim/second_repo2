import httpx
import pytest


@pytest.mark.asyncio
async def test_sign_new_user(default_client: httpx.AsyncClient) -> None:
    payload = {
        "email": "testuser@packt.com",
        "password": "testpassword",
        "events": [],
    }
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
    }
    response = await default_client.post("/user/signup", json=payload, headers=headers)

    assert response.status_code == 200
    assert response.json() == {"message": "Пользователь успешно зарегистрирован"}


@pytest.mark.asyncio
async def test_sign_duplicate_user(default_client: httpx.AsyncClient) -> None:
    payload = {
        "email": "testuser@packt.com",
        "password": "testpassword",
        "events": [],
    }
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
    }
    response = await default_client.post("/user/signup", json=payload, headers=headers)

    assert response.status_code == 409
    assert response.json() == {"detail": "Пользователь с таким email уже существует"}


@pytest.mark.asyncio
async def test_sign_user_in(default_client: httpx.AsyncClient) -> None:
    payload = {
        "email": "testuser@packt.com",
        "password": "testpassword",
    }
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
    }
    response = await default_client.post("/user/signin", json=payload, headers=headers)

    assert response.status_code == 200
    assert response.json() == {"message": "Вход выполнен успешно"}


@pytest.mark.asyncio
async def test_sign_user_in_wrong_password(default_client: httpx.AsyncClient) -> None:
    payload = {
        "email": "testuser@packt.com",
        "password": "wrong_password",
    }
    response = await default_client.post("/user/signin", json=payload)

    assert response.status_code == 401
    assert response.json() == {"detail": "Переданы неверные учётные данные"}


@pytest.mark.asyncio
async def test_sign_user_in_not_found(default_client: httpx.AsyncClient) -> None:
    payload = {
        "email": "notfound@packt.com",
        "password": "testpassword",
    }
    response = await default_client.post("/user/signin", json=payload)

    assert response.status_code == 404
    assert response.json() == {"detail": "Пользователь с таким email не найден"}