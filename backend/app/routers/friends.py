from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.auth import get_current_user_id
from app.database import get_db
from app.models.friends import Friendship
from app.models.users import User
from app.schemas.friends import FriendRequestCreate, FriendRequestOut, UserPublic

router = APIRouter(tags=["friends"])

Db = Annotated[Session, Depends(get_db)]
CurrentUserId = Annotated[int, Depends(get_current_user_id)]


def find_friendship(db: Session, a: int, b: int) -> Friendship | None:
    """Poišče povezavo med uporabnikoma, ne glede na to, kdo jo je poslal."""
    return db.scalar(
        select(Friendship).where(
            or_(
                and_(Friendship.requester_id == a, Friendship.addressee_id == b),
                and_(Friendship.requester_id == b, Friendship.addressee_id == a),
            )
        )
    )


def get_friend_ids(db: Session, user_id: int) -> list[int]:
    """Vrne id-je potrjenih prijateljev (uporabi jo lahko tudi feed)."""
    friendships = db.scalars(
        select(Friendship).where(
            Friendship.status == "accepted",
            or_(
                Friendship.requester_id == user_id,
                Friendship.addressee_id == user_id,
            ),
        )
    )
    return [
        f.addressee_id if f.requester_id == user_id else f.requester_id
        for f in friendships
    ]


@router.get("/users/search", response_model=list[UserPublic])
def search_users(
    q: Annotated[str, Query(min_length=2, max_length=50)],
    user_id: CurrentUserId,
    db: Db,
):
    return db.scalars(
        select(User)
        .where(User.username.contains(q, autoescape=True), User.id != user_id)
        .order_by(User.username)
        .limit(20)
    ).all()


@router.get("/friends", response_model=list[UserPublic])
def list_friends(user_id: CurrentUserId, db: Db):
    return db.scalars(
        select(User)
        .where(User.id.in_(get_friend_ids(db, user_id)))
        .order_by(User.username)
    ).all()


@router.delete("/friends/{friend_id}", status_code=204)
def remove_friend(friend_id: int, user_id: CurrentUserId, db: Db):
    friendship = find_friendship(db, user_id, friend_id)
    if friendship is None or friendship.status != "accepted":
        raise HTTPException(404, "Prijatelj ne obstaja")
    db.delete(friendship)
    db.commit()


@router.get("/friends/requests", response_model=list[FriendRequestOut])
def list_requests(user_id: CurrentUserId, db: Db):
    rows = db.execute(
        select(Friendship, User)
        .join(User, User.id == Friendship.requester_id)
        .where(Friendship.addressee_id == user_id, Friendship.status == "pending")
        .order_by(Friendship.id)
    )
    return [
        FriendRequestOut(
            id=friendship.id,
            user=UserPublic.model_validate(sender),
            created_at=friendship.created_at,
        )
        for friendship, sender in rows
    ]


@router.post("/friends/requests", status_code=201)
def send_request(data: FriendRequestCreate, user_id: CurrentUserId, db: Db):
    if data.user_id == user_id:
        raise HTTPException(400, "Prošnje ne moreš poslati sebi")
    if db.get(User, data.user_id) is None:
        raise HTTPException(404, "Uporabnik ne obstaja")
    if find_friendship(db, user_id, data.user_id):
        raise HTTPException(409, "Prošnja ali prijateljstvo že obstaja")

    friendship = Friendship(requester_id=user_id, addressee_id=data.user_id)
    db.add(friendship)
    db.commit()
    return {"id": friendship.id, "status": friendship.status}


@router.post("/friends/requests/{request_id}/accept")
def accept_request(request_id: int, user_id: CurrentUserId, db: Db):
    friendship = db.get(Friendship, request_id)
    # sprejme lahko samo prejemnik prošnje
    if (
        friendship is None
        or friendship.addressee_id != user_id
        or friendship.status != "pending"
    ):
        raise HTTPException(404, "Prošnja ne obstaja")
    friendship.status = "accepted"
    db.commit()
    return {"id": friendship.id, "status": friendship.status}


@router.delete("/friends/requests/{request_id}", status_code=204)
def delete_request(request_id: int, user_id: CurrentUserId, db: Db):
    friendship = db.get(Friendship, request_id)
    # prejemnik prošnjo zavrne, pošiljatelj pa jo prekliče
    if (
        friendship is None
        or user_id not in (friendship.requester_id, friendship.addressee_id)
        or friendship.status != "pending"
    ):
        raise HTTPException(404, "Prošnja ne obstaja")
    db.delete(friendship)
    db.commit()
