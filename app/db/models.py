from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    auth_token = Column(String)
    is_subscribed = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    profile = relationship("UserProfile", back_populates="user", uselist=False)

class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    skills_json = Column(Text) # JSON string of skills
    experience_text = Column(Text)
    parsed_cv_version = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="profile")

class JobListing(Base):
    __tablename__ = "job_listings"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String, unique=True, index=True) # External ID from API
    title = Column(String)
    company = Column(String)
    location = Column(String)
    description_text = Column(Text)
    skills_raw = Column(Text) # Keywords extracted
    url = Column(String)
    remote = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
