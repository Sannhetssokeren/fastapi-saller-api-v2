# crud.py

from sqlalchemy.orm import Session
from models import Saller
from schemas import SallerCreate, SallerUpdate

def get_saller(db: Session, saller_id: int):
    """
    Получить продавца по ID.
    """
    return db.query(Saller).filter(Saller.id == saller_id).first()

def get_all_sallers(db: Session):
    """
    Получить всех продавцов.
    """
    return db.query(Saller).all()

def create_saller(db: Session, saller: SallerCreate):
    """
    Создать нового продавца.
    """
    db_saller = Saller(**saller.dict())
    db.add(db_saller)
    db.commit()
    db.refresh(db_saller)
    return db_saller

def update_saller(db: Session, saller_id: int, saller_update: SallerUpdate):
    """
    Обновить продавца по ID.
    """
    saller = db.query(Saller).filter(Saller.id == saller_id).first()
    if not saller:
        return None # Или поднять исключение

    update_data = saller_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(saller, field, value)

    db.commit()
    db.refresh(saller)
    return saller

def delete_saller(db: Session, saller_id: int):
    """
    Удалить продавца по ID.
    """
    saller = db.query(Saller).filter(Saller.id == saller_id).first()
    if not saller:
        return None # Или поднять исключение

    db.delete(saller)
    db.commit()
    return saller