from pydantic import BaseModel, Field

class UserRegisterRequest(BaseModel):
    user_id: str | None = None
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8)

class UserLoginRequest(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    user_id: str
    username: str
    role: str

