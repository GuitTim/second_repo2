import httpx
import pytest
import pytest_asyncio

from models.events import Event


@pytest_asyncio.fixture(scope="function")
async def mock_event(default_client: httpx.AsyncClient) -> Event:
    new_event = Event(
        title="Тестовое событие FastAPI",
        image="https://linktomyimage.com/image.png",
        description="Автоматизированное тестирование CRUD-операций",
        tags=["python", "fastapi", "pytest"],
        location="Онлайн",
    )
    await Event.insert_one(new_event)
    yield new_event
    await new_event.delete()


@pytest.mark.asyncio
async def test_get_events(default_client: httpx.AsyncClient, mock_event: Event) -> None:
    response = await default_client.get("/event/")

    assert response.status_code == 200
    assert any(item["_id"] == str(mock_event.id) for item in response.json())


@pytest.mark.asyncio
async def test_get_event(default_client: httpx.AsyncClient, mock_event: Event) -> None:
    url = f"/event/{str(mock_event.id)}"
    response = await default_client.get(url)

    assert response.status_code == 200
    assert response.json()["title"] == mock_event.title


@pytest.mark.asyncio
async def test_post_event(default_client: httpx.AsyncClient) -> None:
    payload = {
        "title": "Новое событие из pytest",
        "image": "https://linktomyimage.com/image.png",
        "description": "Проверка эндпоинта POST /event/new",
        "tags": ["pytest", "httpx"],
        "location": "Аудитория 305",
    }
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
    }
    response = await default_client.post("/event/new", json=payload, headers=headers)

    assert response.status_code == 200
    assert response.json() == {"message": "Событие успешно создано"}


@pytest.mark.asyncio
async def test_update_event(default_client: httpx.AsyncClient, mock_event: Event) -> None:
    test_payload = {
        "title": "Обновлённое событие FastAPI",
    }
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
    }
    url = f"/event/{str(mock_event.id)}"
    response = await default_client.put(url, json=test_payload, headers=headers)

    assert response.status_code == 200
    assert response.json()["title"] == test_payload["title"]


@pytest.mark.asyncio
async def test_delete_event(default_client: httpx.AsyncClient, mock_event: Event) -> None:
    url = f"/event/{str(mock_event.id)}"
    response = await default_client.delete(url)

    assert response.status_code == 200
    assert response.json() == {"message": "Событие успешно удалено"}


@pytest.mark.asyncio
async def test_get_event_not_found(default_client: httpx.AsyncClient, mock_event: Event) -> None:
    await mock_event.delete()
    url = f"/event/{str(mock_event.id)}"
    response = await default_client.get(url)

    assert response.status_code == 404
    assert response.json() == {"detail": "Событие с указанным ID не найдено"}