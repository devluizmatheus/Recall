from http import HTTPStatus

from fastapi import FastAPI

from recall.routers import user


app = FastAPI()
app.include_router(user.router)


@app.get('/health', status_code=HTTPStatus.OK)
def health_check():
    return {'status': 'ok'}
