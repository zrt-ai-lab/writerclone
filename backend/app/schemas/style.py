from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

class StyleBase(BaseModel):
    name: str = "默认风格"
    profile_data: dict[str, Any]

class StyleCreate(StyleBase):
    pass

class StyleUpdate(BaseModel):
    name: Optional[str] = None
    profile_data: Optional[dict[str, Any]] = None

class StyleResponse(StyleBase):
    id: int
    created_at: Optional[datetime]
    
    class Config:
        from_attributes = True
