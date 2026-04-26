from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.config.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, nullable=False)
    name = Column(String(200), nullable=False)
    email = Column(String(200), nullable=False, unique=True)
    password = Column(String(255), nullable=False)

    chats = relationship("ChatHistory", back_populates="user", cascade="all, delete")
    printers = relationship("Printer",back_populates="user", cascade="all,delete")