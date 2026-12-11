from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from recall.database import T_Session
from recall.models.models import Tag
from recall.schemas import TagBase, TagSchema
from recall.security import T_CurrentUser

router = APIRouter(prefix='/tags', tags=['tags'])


@router.get('/', response_model=list[TagSchema])
async def TagList(
    session: T_Session,
    current_user: T_CurrentUser,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1)] = 100,
):
    db_tags = (
        await session.scalars(
            select(Tag)
            .where(Tag.user_id == current_user.id)
            .offset(offset)
            .limit(limit)
        )
    ).all()

    return db_tags


@router.post('/', status_code=HTTPStatus.CREATED, response_model=TagSchema)
async def TagCreate(
    tags: TagBase,
    session: T_Session,
    current_user: T_CurrentUser,
):

    db_tags = Tag(
        name=tags.name, color=tags.color, user_id=current_user.id
    )

    session.add(db_tags)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT, detail='tags already exists'
        )

    await session.refresh(db_tags)

    return db_tags


@router.put('/{tag_id}', response_model=TagSchema)
async def TagUpdate(
    tag_id: int,
    tag: TagBase,
    session: T_Session,
    current_user: T_CurrentUser,
):
    db_tag = await session.scalar(
        select(Tag).where(
            Tag.id == tag_id,
            Tag.user_id == current_user.id,
        )
    )

    if not db_tag:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Tag not found'
        )

    try:
        db_tag.name = tag.name
        db_tag.color = tag.color

        await session.commit()
        await session.refresh(db_tag)

        return db_tag

    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT, detail='Tag already exists'
        )


@router.delete('/{tags_id}')
async def TagDelete(
    tags_id: int, session: T_Session, current_user: T_CurrentUser
):
    db_tags = await session.scalar(
        select(Tag).where(
            Tag.id == tags_id,
            Tag.user_id == current_user.id,
        )
    )

    if not db_tags:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='tags not found'
        )

    await session.delete(db_tags)
    await session.commit()

    return {'message': 'tags deleted'}
