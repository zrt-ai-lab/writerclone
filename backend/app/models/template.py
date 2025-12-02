from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base

class Template(Base):
    __tablename__ = "templates"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True) # Null for system templates
    name = Column(String(255), index=True)
    description = Column(String(1024), nullable=True)
    scene = Column(String(100)) # e.g. "公众号", "朋友圈"
    structure = Column(Text, nullable=True) # The prompt structure or instruction
    parameters = Column(JSON) # Default parameters: { "mood": "professional", "length": "long", ... }
    
    user = relationship("User", back_populates="templates")
