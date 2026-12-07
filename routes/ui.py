from typing import Optional
from beanie import PydanticObjectId
from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from database.connection import Database
from models.events import Event, EventUpdate
from models.users import User

ui_router = APIRouter(tags=["Интерфейс (Jinja2)"])
templates = Jinja2Templates(directory="templates")

event_database = Database(Event)
user_database = Database(User)


@ui_router.get("/events", response_class=HTMLResponse)
async def ui_events_page(request: Request):
    events = await event_database.get_all()
    return templates.TemplateResponse(
        request=request,
        name="events.html",
        context={"events": events},
    )


@ui_router.post("/events/new")
async def ui_create_event(
    title: str = Form(...),
    image: str = Form(...),
    description: str = Form(...),
    tags: str = Form(""),
    location: str = Form(...),
):
    tag_list = [t.strip() for t in tags.split(",") if t.strip()]
    new_event = Event(
        title=title,
        image=image,
        description=description,
        tags=tag_list,
        location=location,
    )
    await event_database.save(new_event)
    return RedirectResponse(url="/ui/events", status_code=303)


@ui_router.get("/events/{id}", response_class=HTMLResponse)
async def ui_event_detail(request: Request, id: PydanticObjectId):
    event = await event_database.get(id)
    if not event:
        return RedirectResponse(url="/ui/events", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="event_detail.html",
        context={"event": event},
    )


@ui_router.post("/events/{id}/update")
async def ui_update_event(
    id: PydanticObjectId,
    title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    location: Optional[str] = Form(None),
):
    update_data = EventUpdate(
        title=title,
        description=description,
        location=location,
    )
    await event_database.update(id, update_data)
    return RedirectResponse(url=f"/ui/events/{id}", status_code=303)


@ui_router.post("/events/{id}/delete")
async def ui_delete_event(id: PydanticObjectId):
    await event_database.delete(id)
    return RedirectResponse(url="/ui/events", status_code=303)


@ui_router.get("/login", response_class=HTMLResponse)
async def ui_login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html", context={})


@ui_router.post("/login", response_class=HTMLResponse)
async def ui_login_submit(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
):
    user_exist = await User.find_one(User.email == email)
    if not user_exist:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": "Пользователь с таким email не найден"},
        )
    if user_exist.password != password:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": "Переданы неверные учётные данные"},
        )
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"message": f"Вход выполнен успешно для {email}"},
    )


@ui_router.get("/signup", response_class=HTMLResponse)
async def ui_signup_page(request: Request):
    return templates.TemplateResponse(request=request, name="signup.html", context={})


@ui_router.post("/signup", response_class=HTMLResponse)
async def ui_signup_submit(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
):
    user_exist = await User.find_one(User.email == email)
    if user_exist:
        return templates.TemplateResponse(
            request=request,
            name="signup.html",
            context={"error": "Пользователь с таким email уже существует"},
        )
    new_user = User(email=email, password=password, events=[])
    await user_database.save(new_user)
    return templates.TemplateResponse(
        request=request,
        name="signup.html",
        context={"message": "Пользователь успешно зарегистрирован"},
    )