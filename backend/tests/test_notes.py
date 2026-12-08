from http import HTTPStatus

from backend.tests.conftest import NOTES_URL


def note_payload(**overrides):
    data = {
        'title': 'Resumo de grafos',
        'content': 'BFS usa fila, DFS usa pilha.',
    }
    data.update(overrides)
    return data


def criar_nota(client, auth, **overrides):
    return client.post(
        f'{NOTES_URL}/', headers=auth, json=note_payload(**overrides)
    )


# ---------- Criar ----------


def test_create_note_sem_subject(client, auth):
    response = criar_nota(client, auth)

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['subject_id'] is None


def test_create_note_com_subject(client, auth, subject):
    response = criar_nota(client, auth, subject_id=subject.id)

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['subject_id'] == subject.id


def test_create_note_subject_inexistente(client, auth):
    response = criar_nota(client, auth, subject_id=999)

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_create_note_subject_de_outra_usuaria(client, auth, other_subject):
    response = criar_nota(client, auth, subject_id=other_subject.id)

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_create_note_titulo_repetido(client, auth):
    criar_nota(client, auth)
    response = criar_nota(client, auth)

    assert response.status_code == HTTPStatus.CONFLICT


# ---------- Listar e buscar ----------


def test_list_notes(client, auth):
    criar_nota(client, auth)

    response = client.get(f'{NOTES_URL}/', headers=auth)

    assert response.status_code == HTTPStatus.OK
    assert len(response.json()) == 1


def test_list_notes_nao_mostra_de_outra_usuaria(client, auth, other_auth):
    criar_nota(client, other_auth)

    response = client.get(f'{NOTES_URL}/', headers=auth)

    assert response.json() == []


def test_get_note(client, auth):
    note_id = criar_nota(client, auth).json()['id']

    response = client.get(f'{NOTES_URL}/{note_id}', headers=auth)

    assert response.status_code == HTTPStatus.OK
    assert response.json()['title'] == 'Resumo de grafos'


def test_get_note_de_outra_usuaria(client, auth, other_auth):
    note_id = criar_nota(client, other_auth).json()['id']

    response = client.get(f'{NOTES_URL}/{note_id}', headers=auth)

    assert response.status_code == HTTPStatus.NOT_FOUND


# ---------- Atualizar ----------


def test_update_note(client, auth):
    note_id = criar_nota(client, auth).json()['id']

    response = client.put(
        f'{NOTES_URL}/{note_id}',
        headers=auth,
        json=note_payload(title='Novo título', content='Novo conteúdo'),
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['title'] == 'Novo título'


def test_update_note_remove_subject(client, auth, subject):
    note_id = criar_nota(client, auth, subject_id=subject.id).json()['id']

    response = client.put(
        f'{NOTES_URL}/{note_id}',
        headers=auth,
        json=note_payload(subject_id=None),
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['subject_id'] is None


def test_update_note_subject_de_outra_usuaria(client, auth, other_subject):
    note_id = criar_nota(client, auth).json()['id']

    response = client.put(
        f'{NOTES_URL}/{note_id}',
        headers=auth,
        json=note_payload(subject_id=other_subject.id),
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_update_note_de_outra_usuaria(client, auth, other_auth):
    note_id = criar_nota(client, other_auth).json()['id']

    response = client.put(
        f'{NOTES_URL}/{note_id}', headers=auth, json=note_payload()
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


# ---------- Apagar ----------


def test_delete_note(client, auth):
    note_id = criar_nota(client, auth).json()['id']

    response = client.delete(f'{NOTES_URL}/{note_id}', headers=auth)

    assert response.status_code == HTTPStatus.OK

    response = client.get(f'{NOTES_URL}/{note_id}', headers=auth)
    assert response.status_code == HTTPStatus.NOT_FOUND


def test_delete_note_de_outra_usuaria(client, auth, other_auth):
    note_id = criar_nota(client, other_auth).json()['id']

    response = client.delete(f'{NOTES_URL}/{note_id}', headers=auth)

    assert response.status_code == HTTPStatus.NOT_FOUND
