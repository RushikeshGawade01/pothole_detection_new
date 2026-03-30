from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)

    potholes = relationship("Pothole", back_populates="user")


class Contractor(Base):
    __tablename__ = "contractors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    active = Column(Boolean, default=True)

    potholes = relationship("Pothole", back_populates="contractor")


class Pothole(Base):
    __tablename__ = "potholes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    image_path = Column(String(255), nullable=False)
    output_image_path = Column(String(255), nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    is_pothole = Column(Boolean, default=False)
    confidence = Column(Float, nullable=True)
    severity = Column(String(20), nullable=True)
    status = Column(String(20), default="NEW")
    assigned_contractor_id = Column(Integer, ForeignKey("contractors.id"), nullable=True)

    user = relationship("User", back_populates="potholes")
    contractor = relationship("Contractor", back_populates="potholes")
