from http import HTTPStatus

from pathlib import Path

from recall.routers import checklist, note, tag, task
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from recall.routers import user


app = FastAPI()

Path('media').mkdir(exist_ok=True)
app.mount('/media', StaticFiles(directory='media'), name='media')

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        'http://localhost:5173',
        'http://127.0.0.1:5173',
    ],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(user.router)
app.include_router(tag.router)
app.include_router(task.router)
app.include_router(note.router)
app.include_router(checklist.router)


@app.get('/health', status_code=HTTPStatus.OK)
def health_check():
    return {'status': 'ok'}
