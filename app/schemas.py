
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, EmailStr


class StudentBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone: Optional[str] = None
    age: Optional[int] = Field(default=None, ge=1, le=120)
    course: str = Field(..., min_length=2, max_length=100)
    address: Optional[str] = None


class StudentCreate(StudentBase):
    pass


class StudentUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    age: Optional[int] = Field(default=None, ge=1, le=120)
    course: Optional[str] = Field(default=None, min_length=2, max_length=100)
    address: Optional[str] = None


class StudentResponse(StudentBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
  
