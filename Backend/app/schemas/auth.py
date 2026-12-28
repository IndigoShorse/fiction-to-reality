from pydantic import BaseModel, ConfigDict, Field, field_validator


class Registration(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: str = Field(min_length=3, max_length=64)
    password: str = Field(min_length=8, max_length=128)
    @field_validator("username", mode="before")
    @classmethod
    def clean_username(cls, value: str) -> str:
        if not isinstance(value, str):
            raise ValueError("Invalid username")
        normalized = value.strip().casefold()
        if not all(char.isalnum() or char in "_-" for char in normalized):
            raise ValueError("Username may contain letters, numbers, underscores and hyphens")
        return normalized


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    username: str
    role: str
