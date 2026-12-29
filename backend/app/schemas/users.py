from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):  # registracija
    email: EmailStr
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=72)


class UserLogin(BaseModel):  # prijava
    email: EmailStr
    password: str


class UserOut(BaseModel):  # odgovor API-ja, brez gesla
    model_config = ConfigDict(from_attributes=True)  # bere iz modela User

    id: int
    email: EmailStr
    username: str
    height_cm: float | None
    weight_kg: float | None
    goal: str | None


class UserUpdate(BaseModel):  # urejanje profila, vse neobvezno
    height_cm: float | None = Field(default=None, gt=0)
    weight_kg: float | None = Field(default=None, gt=0)
    goal: str | None = Field(default=None, max_length=255)




class Token(BaseModel):  # odgovor po prijavi
    access_token: str
    token_type: str = "bearer"
