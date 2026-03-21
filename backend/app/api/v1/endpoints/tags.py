from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.users import CurrentUser
from app.core.database import get_db
from app.models.tag import Tag
from app.schemas.tag import TagCreate, TagListResponse, TagResponse, TagUpdate

router = APIRouter()


@router.get("", response_model=TagListResponse)
def list_tags(current_user: CurrentUser, db: Session = Depends(get_db)) -> TagListResponse:
    tags = db.scalars(
        select(Tag)
        .where(Tag.user_id == current_user.id)
        .order_by(Tag.created_at.desc())
    ).all()
    items = [TagResponse.model_validate(tag) for tag in tags]
    return TagListResponse(items=items, total=len(items))


@router.post("", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
def create_tag(
    payload: TagCreate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
) -> TagResponse:
    tag = Tag(
        user_id=current_user.id,
        name=payload.name,
        color=payload.color,
    )
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return TagResponse.model_validate(tag)


@router.put("/{tag_id}", response_model=TagResponse)
def update_tag(
    tag_id: int,
    payload: TagUpdate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
) -> TagResponse:
    tag = db.scalar(
        select(Tag).where(
            Tag.id == tag_id,
            Tag.user_id == current_user.id,
        )
    )
    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="标签不存在")

    tag.name = payload.name
    tag.color = payload.color
    db.commit()
    db.refresh(tag)
    return TagResponse.model_validate(tag)


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(
    tag_id: int,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
) -> None:
    tag = db.scalar(
        select(Tag).where(
            Tag.id == tag_id,
            Tag.user_id == current_user.id,
        )
    )
    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="标签不存在")

    db.delete(tag)
    db.commit()
