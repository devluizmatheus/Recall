from http import HTTPStatus

from backend.tests.conftest import SUBJECTS_URL


def test_create_subject(client, auth):
    response = client.post(
        f'{SUBJECTS_URL}/',
        headers=auth,
        json={'name': 'Computabilidade', 'color': '#ff5733'},
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['name'] == 'Computabilidade'


def test_create_subject_cor_vira_maiuscula(client, auth):
    response = client.post(
        f'{SUBJECTS_URL}/',
        headers=auth,
        json={'name': 'Computabilidade', 'color': '#ff5733'},
    )

    assert response.json()['color'] == '#FF5733'


def test_create_subject_cor_padrao(client, auth):
    response = client.post(
        f'{SUBJECTS_URL}/', headers=auth, json={'name': 'Computabilidade'}
    )

    assert response.json()['color'] == '#6B7280'


def test_create_subject_cor_invalida(client, auth):
    response = client.post(
        f'{SUBJECTS_URL}/',
        headers=auth,
        json={'name': 'Computabilidade', 'color': 'vermelho'},
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


def test_create_subject_nome_repetido(client, auth, subject):
    response = client.post(
        f'{SUBJECTS_URL}/', headers=auth, json={'name': subject.name}
    )

    assert response.status_code == HTTPStatus.CONFLICT


def test_create_subject_mesmo_nome_outra_usuaria(client, other_auth, subject):
    response = client.post(
        f'{SUBJECTS_URL}/', headers=other_auth, json={'name': subject.name}
    )

    assert response.status_code == HTTPStatus.CREATED


def test_list_subjects(client, auth, subject):
    response = client.get(f'{SUBJECTS_URL}/', headers=auth)

    assert response.status_code == HTTPStatus.OK
    assert len(response.json()) == 1


def test_list_subjects_nao_mostra_de_outra_usuaria(
    client, auth, other_subject
):
    response = client.get(f'{SUBJECTS_URL}/', headers=auth)

    assert response.json() == []


def test_get_subject(client, auth, subject):
    response = client.get(f'{SUBJECTS_URL}/{subject.id}', headers=auth)

    assert response.status_code == HTTPStatus.OK
    assert response.json()['id'] == subject.id


def test_get_subject_inexistente(client, auth):
    response = client.get(f'{SUBJECTS_URL}/999', headers=auth)

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_get_subject_de_outra_usuaria(client, auth, other_subject):
    response = client.get(f'{SUBJECTS_URL}/{other_subject.id}', headers=auth)

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_update_subject(client, auth, subject):
    response = client.put(
        f'{SUBJECTS_URL}/{subject.id}',
        headers=auth,
        json={'name': 'Grafos II', 'color': '#22C55E'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['name'] == 'Grafos II'
    assert response.json()['color'] == '#22C55E'


def test_update_subject_de_outra_usuaria(client, auth, other_subject):
    response = client.put(
        f'{SUBJECTS_URL}/{other_subject.id}',
        headers=auth,
        json={'name': 'Invadido'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_delete_subject(client, auth, subject):
    response = client.delete(f'{SUBJECTS_URL}/{subject.id}', headers=auth)

    assert response.status_code == HTTPStatus.OK

    response = client.get(f'{SUBJECTS_URL}/{subject.id}', headers=auth)
    assert response.status_code == HTTPStatus.NOT_FOUND


def test_delete_subject_de_outra_usuaria(client, auth, other_subject):
    response = client.delete(
        f'{SUBJECTS_URL}/{other_subject.id}', headers=auth
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
