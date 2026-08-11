from typing import Any
from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import declarative_base

@as_declarative()
class Base:
    id: Any
    __name__: str
    
    # Automatically generate __tablename__ based on class name
    @declared_attr
    def __tablename__(cls) -> str:
        return cls.__name__.lower()
