from http import HTTPStatus

from backend.tests.conftest import TASKS_URL, USERS_URL


def user_payload(**overrides):
    data = {
        'name': 'Maria',
        'email': 'maria@test.com',
        'password': 'Senha@123',
        'password_confirm': 'Senha@123',
    }
    data.update(overrides)
    return data


def test_create_user(client):
    response = client.post(f'{USERS_URL}/', json=user_payload())

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['email'] == 'maria@test.com'
    assert 'password' not in response.json()
    assert 'password_confirm' not in response.json()


def test_create_user_email_ja_existe(client, user):
    response = client.post(
        f'{USERS_URL}/', json=user_payload(email=user.email)
    )

    assert response.status_code == HTTPStatus.CONFLICT


def test_create_user_senha_curta(client):
    response = client.post(
        f'{USERS_URL}/',
        json=user_payload(password='Ab@1', password_confirm='Ab@1'),
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


def test_create_user_senha_sem_caractere_especial(client):
    response = client.post(
        f'{USERS_URL}/',
        json=user_payload(password='Senha1234', password_confirm='Senha1234'),
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


def test_create_user_senha_sem_numero(client):
    response = client.post(
        f'{USERS_URL}/',
        json=user_payload(password='Senha@abc', password_confirm='Senha@abc'),
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


def test_create_user_senha_sem_maiuscula(client):
    response = client.post(
        f'{USERS_URL}/',
        json=user_payload(password='senha@123', password_confirm='senha@123'),
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


def test_create_user_senhas_diferentes(client):
    response = client.post(
        f'{USERS_URL}/',
        json=user_payload(password_confirm='Outra@123'),
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


def test_create_user_email_invalido(client):
    response = client.post(
        f'{USERS_URL}/', json=user_payload(email='nao-e-email')
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


def test_login(client, user):
    response = client.post(
        f'{USERS_URL}/token',
        data={'username': user.email, 'password': user.clean_password},
    )

    assert response.status_code == HTTPStatus.OK
    assert 'access_token' in response.json()
    assert response.json()['token_type'] == 'bearer'


def test_login_senha_errada(client, user):
    response = client.post(
        f'{USERS_URL}/token',
        data={'username': user.email, 'password': 'Errada@123'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_login_email_inexistente(client):
    response = client.post(
        f'{USERS_URL}/token',
        data={'username': 'ninguem@test.com', 'password': 'Senha@123'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_rota_protegida_sem_token(client):
    response = client.get(f'{TASKS_URL}/')

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_rota_protegida_com_token_invalido(client):
    response = client.get(
        f'{TASKS_URL}/', headers={'Authorization': 'Bearer token-falso'}
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
