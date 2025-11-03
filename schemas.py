# schemas.py

from pydantic import BaseModel
from typing import Optional

class SallerBase(BaseModel):
    name: str
    contact_info: Optional[str] = None

class SallerCreate(SallerBase):
    pass

class SallerUpdate(BaseModel):
    name: Optional[str] = None
    contact_info: Optional[str] = None

class SallerResponse(SallerBase):
    id: int

    class Config:
        from_attributes = True