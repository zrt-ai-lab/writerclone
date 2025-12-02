from pydantic import BaseModel
from typing import Optional, Dict, Any

class TemplateBase(BaseModel):
    name: str
    description: Optional[str] = None
    scene: str
    structure: Optional[str] = None  # 排版指令或Markdown结构
    parameters: Optional[Dict[str, Any]] = {}

class TemplateCreate(TemplateBase):
    pass

class TemplateUpdate(TemplateBase):
    name: Optional[str] = None
    scene: Optional[str] = None

class Template(TemplateBase):
    id: int
    user_id: Optional[int]

    class Config:
        from_attributes = True

class FormatRequest(BaseModel):
    content: str
    template_id: Optional[int] = None
    custom_instruction: Optional[str] = None # 如果没有选模板，可以临时写排版要求

class RefineRequest(BaseModel):
    content: str
    instruction: str
    style_id: Optional[int] = None
    style_profile: Optional[Dict[str, Any]] = None
