from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserPublic(BaseModel):  # kar o uporabniku vidijo drugi
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str


class FriendRequestCreate(BaseModel):  # komu pošiljaš prošnjo
    user_id: int


class FriendRequestOut(BaseModel):  # prejeta prošnja
    id: int
    user: UserPublic
    created_at: datetime
