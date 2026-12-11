from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from recall.database import T_Session
from recall.models.models import Note, Tag
from recall.schemas import NoteBase, NoteSchema
from recall.security import T_CurrentUser

router = APIRouter(prefix='/notes', tags=['notes'])


@router.get('/', response_model=list[NoteSchema])
async def NoteList(
    session: T_Session,
    current_user: T_CurrentUser,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1)] = 100,
):

    db_note = (
        await session.scalars(
            select(Note)
            .where(Note.user_id == current_user.id)
            .offset(offset)
            .limit(limit)
        )
    ).all()

    return db_note


@router.get('/{note_id}', response_model=NoteSchema)
async def NoteGet(
    note_id: int, session: T_Session, current_user: T_CurrentUser
):
    db_note = await session.get(Note, note_id)

    if not db_note or db_note.user_id != current_user.id:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Note not found'
        )

    return db_note


@router.post('/', status_code=HTTPStatus.CREATED, response_model=NoteSchema)
async def NoteCreate(
    note: NoteBase, session: T_Session, current_user: T_CurrentUser
):

    if note.tag_id is not None:
        db_tag = await session.get(Tag, note.tag_id)

        if not db_tag or db_tag.user_id != current_user.id:
            raise HTTPException(
                status_code=HTTPStatus.NOT_FOUND, detail='Tag not found'
            )

    db_note = Note(
        title=note.title,
        content=note.content,
        user_id=current_user.id,
        tag_id=note.tag_id,
    )

    session.add(db_note)

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT, detail='Note already exists'
        )

    await session.refresh(db_note)

    return db_note


@router.put('/{note_id}', response_model=NoteSchema)
async def NoteUpdate(
    note_id: int,
    note: NoteBase,
    session: T_Session,
    current_user: T_CurrentUser,
):
    db_note = await session.get(Note, note_id)

    if not db_note or db_note.user_id != current_user.id:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Note not found'
        )

    if note.tag_id is not None:
        db_tag = await session.get(Tag, note.tag_id)

        if not db_tag or db_tag.user_id != current_user.id:
            raise HTTPException(
                status_code=HTTPStatus.NOT_FOUND, detail='Tag not found'
            )

    try:
        db_note.title = note.title
        db_note.content = note.content
        db_note.tag_id = note.tag_id

        await session.commit()
        await session.refresh(db_note)

        return db_note

    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT, detail='Note already exists'
        )


@router.delete('/{note_id}')
async def NoteDelete(
    note_id: int, session: T_Session, current_user: T_CurrentUser
):

    db_note = await session.get(Note, note_id)

    if not db_note or db_note.user_id != current_user.id:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Note not found'
        )

    await session.delete(db_note)
    await session.commit()

    return {'message': 'Note deleted'}
