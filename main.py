# main.py

from fastapi import FastAPI, HTTPException, Depends, status, BackgroundTasks
from sqlalchemy.orm import Session
import redis
import json
import asyncio
from contextlib import asynccontextmanager

from database_config import get_db, engine
from models import Base
from schemas import SallerCreate, SallerUpdate, SallerResponse
from crud import get_saller, get_all_sallers, create_saller, update_saller, delete_saller
from background_tasks import collect_and_send_statistics, start_scheduler, stop_scheduler

# --- Инициализация Redis ---
redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

# --- Управление жизненным циклом приложения (для запуска/остановки планировщика) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Запуск планировщика при старте приложения
    start_scheduler()
    yield
    # Остановка планировщика при выключении приложения
    stop_scheduler()

# --- Создание FastAPI приложения с lifespan ---
app = FastAPI(
    title="Saller API",
    description="API для управления продавцами с кэшированием и фоновыми задачами.",
    lifespan=lifespan
)

# Создаем таблицы при запуске (если их нет)
@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

# --- Функции для кэширования ---
def cache_get(key: str):
    cached_data = redis_client.get(key)
    if cached_data:
        return json.loads(cached_data)
    return None

def cache_set(key: str, data: dict, expiration: int = 300): # 5 минут
    redis_client.setex(key, expiration, json.dumps(data))

# --- МЕТОД 1: Получение всех продавцов /sallers (с кэшированием) ---
@app.get("/sallers", response_model=list[SallerResponse], status_code=status.HTTP_200_OK)
def read_all_sallers_cached(db: Session = Depends(get_db)):
    """
    Возвращает список всех продавцов (с кэшированием).
    """
    cache_key = "all_sallers"
    cached_result = cache_get(cache_key)
    if cached_result is not None:
        # Возвращаем кэшированный результат
        return [SallerResponse(**item) for item in cached_result]

    # Если в кэше нет, получаем из БД
    sallers = get_all_sallers(db)
    # Преобразуем в словари для сериализации в JSON
    result_dicts = [saller.__dict__ for saller in sallers]
    # Кэшируем результат
    cache_set(cache_key, result_dicts)
    return sallers

# --- МЕТОД 2: Обновление одного продавца /sallers/{id}/update (инвалидация кэша) ---
@app.put("/sallers/{saller_id}/update", response_model=SallerResponse, status_code=status.HTTP_200_OK)
def update_saller_cached(saller_id: int, saller_update: SallerUpdate, db: Session = Depends(get_db)):
    """
    Обновляет продавца по его ID (инвалидирует кэш).
    """
    saller = update_saller(db, saller_id, saller_update)
    if not saller:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Продавец с id {saller_id} не найден")

    # Инвалидируем кэш для всех продавцов, так как список изменился
    redis_client.delete("all_sallers")

    return saller

# --- МЕТОД 3: Получение продавца по id /sallers/{id}/ (с кэшированием) ---
@app.get("/sallers/{saller_id}/", response_model=SallerResponse, status_code=status.HTTP_200_OK)
def read_saller_cached(saller_id: int, db: Session = Depends(get_db)):
    """
    Возвращает продавца по его ID (с кэшированием).
    """
    cache_key = f"saller_{saller_id}"
    cached_result = cache_get(cache_key)
    if cached_result is not None:
        # Возвращаем кэшированный результат
        return SallerResponse(**cached_result)

    # Если в кэше нет, получаем из БД
    saller = get_saller(db, saller_id)
    if not saller:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Продавец с id {saller_id} не найден")

    # Кэшируем результат
    cache_set(cache_key, saller.__dict__)
    return saller

# --- НОВЫЙ МЕТОД: Запуск задачи отправки статистики /statistics/ ---
@app.post("/statistics/", status_code=status.HTTP_202_ACCEPTED)
async def request_statistics(email: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Принимает email пользователя и запускает фоновую задачу
    по сбору и отправке статистики.
    """
    # Проверим, что email валиден (упрощенная проверка)
    if "@" not in email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Неверный формат email")

    # Добавляем задачу в фон
    background_tasks.add_task(collect_and_send_statistics, db, email)

    return {"message": f"Запрошена отправка статистики на {email}. Задача поставлена в очередь."}

# --- Дополнительно: Создание продавца (для тестирования, инвалидация кэша) ---
@app.post("/sallers", response_model=SallerResponse, status_code=status.HTTP_201_CREATED)
def create_saller_cached(saller: SallerCreate, db: Session = Depends(get_db)):
    """
    Создает нового продавца (инвалидирует кэш).
    """
    db_saller = create_saller(db, saller)

    # Инвалидируем кэш для всех продавцов, так как список изменился
    redis_client.delete("all_sallers")

    return db_saller

# --- Дополнительно: Удаление продавца (для тестирования, инвалидация кэша) ---
@app.delete("/sallers/{saller_id}/", status_code=status.HTTP_204_NO_CONTENT)
def delete_saller_cached(saller_id: int, db: Session = Depends(get_db)):
    """
    Удаляет продавца по его ID (инвалидирует кэш).
    """
    deleted_saller = delete_saller(db, saller_id)
    if not deleted_saller:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Продавец с id {saller_id} не найден")

    # Инвалидируем кэш для всех продавцов и конкретного продавца
    redis_client.delete("all_sallers", f"saller_{saller_id}")

    return # 204 No Content