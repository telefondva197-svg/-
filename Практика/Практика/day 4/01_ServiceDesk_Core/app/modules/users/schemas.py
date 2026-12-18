from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field
class UserCreate(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=160)
class UserLogin(BaseModel):
    email: str
    password: str
class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str
    role: Literal["client", "agent", "admin"]
    is_active: bool
class TokenRead(BaseModel):
    access_token: str
    token_type: str = "bearer"
