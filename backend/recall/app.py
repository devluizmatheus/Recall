from http import HTTPStatus

from recall.routers import checklist, note, tag, task
from fastapi import FastAPI

from recall.routers import user

app = FastAPI()
app.include_router(user.router)
app.include_router(tag.router)
app.include_router(task.router)
app.include_router(note.router)
app.include_router(checklist.router)


@app.get('/health', status_code=HTTPStatus.OK)
def health_check():
    return {'status': 'ok'}
