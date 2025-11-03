# models.py

from sqlalchemy import Column, Integer, String
from database_config import Base

class AbstractBaseModel(Base):
    """
    Абстрактный базовый класс для всех моделей.
    """
    __abstract__ = True
    id = Column(Integer, primary_key=True, index=True)

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
            else:
                pass

    def __repr__(self):
        return f"<{self.__class__.__name__}(id={self.id})>"

class Saller(AbstractBaseModel):
    """
    Модель таблицы продавцов.
    """
    __tablename__ = "sallers"

    name = Column(String, index=True)
    contact_info = Column(String)

    def __repr__(self):
        return f"<Saller(name='{self.name}', contact_info='{self.contact_info}')>"