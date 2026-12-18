from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    """Публичная регистрация: роль всегда EMPLOYEE, выбрать её нельзя."""
    login: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=72)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    login: str
    role: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
