from http import HTTPStatus

from backend.tests.conftest import CHECKLIST_URL, TASKS_URL


def criar_item(client, auth, task_id, text='Ler o capítulo 3'):
    return client.post(
        f'{CHECKLIST_URL}/',
        headers=auth,
        json={'text': text, 'task_id': task_id},
    )


# ---------- Criar ----------


def test_create_item(client, auth, task):
    response = criar_item(client, auth, task.id)

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['text'] == 'Ler o capítulo 3'
    assert response.json()['done'] is False


def test_create_item_primeira_posicao_e_1(client, auth, task):
    response = criar_item(client, auth, task.id)

    assert response.json()['position'] == 1


def test_create_item_posicoes_em_sequencia(client, auth, task):
    posicoes = [
        criar_item(client, auth, task.id, text=f'Item {i}').json()['position']
        for i in range(3)
    ]

    assert posicoes == [1, 2, 3]


def test_create_item_posicao_e_por_tarefa(client, auth, task, subject):
    outra_task = client.post(
        f'{TASKS_URL}/',
        headers=auth,
        json={'name': 'Outra', 'text': 'x', 'subject_id': subject.id},
    ).json()

    criar_item(client, auth, task.id, text='A')
    criar_item(client, auth, task.id, text='B')
    response = criar_item(client, auth, outra_task['id'], text='C')

    assert response.json()['position'] == 1


def test_create_item_texto_repetido(client, auth, task):
    criar_item(client, auth, task.id)
    response = criar_item(client, auth, task.id)

    assert response.status_code == HTTPStatus.CONFLICT


def test_create_item_task_inexistente(client, auth):
    response = criar_item(client, auth, 999)

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_create_item_em_task_de_outra_usuaria(client, auth, other_task):
    response = criar_item(client, auth, other_task.id)

    assert response.status_code == HTTPStatus.NOT_FOUND


# ---------- Apagar ----------


def test_delete_item(client, auth, task):
    item_id = criar_item(client, auth, task.id).json()['id']

    response = client.delete(f'{CHECKLIST_URL}/{item_id}', headers=auth)

    assert response.status_code == HTTPStatus.OK


def test_delete_item_inexistente(client, auth):
    response = client.delete(f'{CHECKLIST_URL}/999', headers=auth)

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_delete_item_de_outra_usuaria(client, auth, other_auth, other_task):
    item_id = criar_item(client, other_auth, other_task.id).json()['id']

    response = client.delete(f'{CHECKLIST_URL}/{item_id}', headers=auth)

    assert response.status_code == HTTPStatus.NOT_FOUND
