import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from recall.app import app
from recall.database import get_session
from recall.models.models import Subject, Task, User, table_registry
from recall.security import get_password_hash

# Ajuste aqui se os prefixos das suas rotas forem diferentes
USERS_URL = '/users'
SUBJECTS_URL = '/subjects'
TASKS_URL = '/task'
NOTES_URL = '/notes'
CHECKLIST_URL = '/checklist'


@pytest.fixture
def session():
    engine = create_engine(
        'sqlite:///:memory:',
        connect_args={'check_same_thread': False},
        poolclass=StaticPool,
    )
    table_registry.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

    table_registry.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


def _create_user(session, name, email, password):
    user = User(
        name=name,
        email=email,
        password=get_password_hash(password),
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    user.clean_password = password
    return user


def _login(client, user):
    response = client.post(
        f'{USERS_URL}/token',
        data={'username': user.email, 'password': user.clean_password},
    )
    return response.json()['access_token']


@pytest.fixture
def user(session):
    return _create_user(session, 'Teste', 'teste@test.com', 'Senha@123')


@pytest.fixture
def other_user(session):
    return _create_user(session, 'Outra', 'outra@test.com', 'Senha@456')


@pytest.fixture
def token(client, user):
    return _login(client, user)


@pytest.fixture
def other_token(client, other_user):
    return _login(client, other_user)


@pytest.fixture
def auth(token):
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def other_auth(other_token):
    return {'Authorization': f'Bearer {other_token}'}


@pytest.fixture
def subject(session, user):
    subject = Subject(name='Grafos', user_id=user.id)
    session.add(subject)
    session.commit()
    session.refresh(subject)
    return subject


@pytest.fixture
def other_subject(session, other_user):
    subject = Subject(name='Autômatos', user_id=other_user.id)
    session.add(subject)
    session.commit()
    session.refresh(subject)
    return subject


@pytest.fixture
def task(session, user, subject):
    task = Task(
        name='Lista de grafos',
        text='Fazer as questões 1 a 10',
        user_id=user.id,
        subject_id=subject.id,
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@pytest.fixture
def other_task(session, other_user, other_subject):
    task = Task(
        name='Lista de autômatos',
        text='Questões da prova',
        user_id=other_user.id,
        subject_id=other_subject.id,
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    return task
