from http import HTTPStatus

from fastapi import APIRouter, HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from recall.database import T_Session
from recall.models.models import ChecklistItem, Task
from recall.schemas import (
    ChecklistItemBase,
    ChecklistItemSchema,
    ChecklistItemUpdate,
)
from recall.security import T_CurrentUser

router = APIRouter(prefix='/checklist', tags=['checklist'])


@router.get('/task/{task_id}', response_model=list[ChecklistItemSchema])
async def CheckListItemGet(
    task_id: int,
    session: T_Session,
    current_user: T_CurrentUser,
):

    db_task = await session.get(Task, task_id)

    if not db_task or db_task.user_id != current_user.id:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Task not found'
        )

    db_items = (
        await session.scalars(
            select(ChecklistItem)
            .where(ChecklistItem.task_id == task_id)
            .order_by(ChecklistItem.position)
        )
    ).all()

    return db_items


@router.post(
    '/', status_code=HTTPStatus.CREATED, response_model=ChecklistItemSchema
)
async def CheckListItemCreate(
    item: ChecklistItemBase,
    session: T_Session,
    current_user: T_CurrentUser,
):

    db_task = await session.get(Task, item.task_id)

    if not db_task or db_task.user_id != current_user.id:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Task not found'
        )

    db_last_position = await session.scalar(
        select(func.max(ChecklistItem.position)).where(
            ChecklistItem.task_id == item.task_id
        )
    )

    position = (db_last_position or 0) + 1

    db_item = ChecklistItem(
        text=item.text,
        done=item.done,
        position=position,
        task_id=item.task_id,
    )

    session.add(db_item)

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT, detail='Item already exists'
        )

    await session.refresh(db_item)

    return db_item


@router.patch('/{item_id}', response_model=ChecklistItemSchema)
async def CheckListItemUpdate(
    item_id: int,
    item: ChecklistItemUpdate,
    session: T_Session,
    current_user: T_CurrentUser,
):
    db_item = await session.get(ChecklistItem, item_id)

    if not db_item:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Item not found'
        )

    db_task = await session.get(Task, db_item.task_id)

    if db_task.user_id != current_user.id:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Item not found'
        )

    for key, value in item.model_dump(exclude_unset=True).items():
        setattr(db_item, key, value)

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT, detail='Item already exists'
        )

    await session.refresh(db_item)

    return db_item


@router.delete('/{item_id}')
async def ChecklistItemDelete(
    item_id: int,
    session: T_Session,
    current_user: T_CurrentUser,
):
    db_item = await session.get(ChecklistItem, item_id)

    if not db_item:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Item not found'
        )

    db_task = await session.get(Task, db_item.task_id)

    if db_task.user_id != current_user.id:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Item not found'
        )

    await session.delete(db_item)
    await session.commit()

    return {'message': 'Item deleted'}
