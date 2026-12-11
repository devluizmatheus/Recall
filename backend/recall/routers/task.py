from datetime import UTC, date, datetime, time, timedelta
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from recall.database import T_Session
from recall.models.models import Tag, Task
from recall.schemas import TaskBase, TaskSchema, TaskWithChecklist
from recall.security import T_CurrentUser

router = APIRouter(prefix='/task', tags=['task'])


@router.get('/', response_model=list[TaskWithChecklist])
async def TaskList(
    session: T_Session,
    current_user: T_CurrentUser,
    start: date | None = None,
    end: date | None = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1)] = 100,
):
    query = (
        select(Task)
        .options(selectinload(Task.checklist_items))
        .where(Task.user_id == current_user.id)
    )

    if start:
        query = query.where(Task.day >= start)

    if end:
        query = query.where(Task.day <= end)

    return (
        await session.scalars(
            query.order_by(
                Task.day.asc().nulls_last(),
                Task.start_at.asc().nulls_first(),
            ).offset(offset).limit(limit)
        )
    ).all()


@router.get('/{task_id}', response_model=TaskSchema)
async def TaskGet(
    task_id: int, session: T_Session, current_user: T_CurrentUser
):
    db_task = await session.get(Task, task_id)

    if not db_task or db_task.user_id != current_user.id:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Task not found'
        )

    return db_task


@router.post('/', status_code=HTTPStatus.CREATED, response_model=TaskSchema)
async def TaskCreate(
    task: TaskBase, session: T_Session, current_user: T_CurrentUser
):

    if task.tag_id is not None:
        db_tag = await session.get(Tag, task.tag_id)

        if not db_tag or db_tag.user_id != current_user.id:
            raise HTTPException(
                status_code=HTTPStatus.NOT_FOUND, detail='Tag not found'
            )

    db_task = Task(
        name=task.name,
        text=task.text,
        day=task.day,
        start_at=task.start_at,
        end_at=task.end_at,
        priority=task.priority,
        status=task.status,
        tag_id=task.tag_id,
        user_id=current_user.id,
    )

    session.add(db_task)

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT, detail='Task already exists'
        )

    await session.refresh(db_task)

    return db_task


@router.put('/{task_id}', response_model=TaskSchema)
async def TaskUpdate(
    task_id: int,
    task: TaskBase,
    session: T_Session,
    current_user: T_CurrentUser,
):
    db_task = await session.get(Task, task_id)

    if not db_task or db_task.user_id != current_user.id:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Task not found'
        )

    if task.tag_id is not None:
        db_tag = await session.get(Tag, task.tag_id)

        if not db_tag or db_tag.user_id != current_user.id:
            raise HTTPException(
                status_code=HTTPStatus.NOT_FOUND, detail='Tag not found'
            )

    try:
        db_task.name = task.name
        db_task.text = task.text
        db_task.day = task.day
        db_task.start_at = task.start_at
        db_task.end_at = task.end_at
        db_task.priority = task.priority
        db_task.status = task.status
        db_task.tag_id = task.tag_id

        await session.commit()
        await session.refresh(db_task)

        return db_task

    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT, detail='Task already exists'
        )


@router.delete('/{task_id}')
async def TaskDelete(
    task_id: int, session: T_Session, current_user: T_CurrentUser
):

    db_task = await session.get(
        Task, task_id, options=[selectinload(Task.checklist_items)]
    )

    if not db_task or db_task.user_id != current_user.id:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Task not found'
        )

    await session.delete(db_task)
    await session.commit()

    return {'message': 'Task deleted'}
