from datetime import UTC, datetime, timedelta
from http import HTTPStatus

from backend.tests.conftest import CHECKLIST_URL, TASKS_URL


def task_payload(subject_id, **overrides):
    data = {
        'name': 'Estudar grafos',
        'text': 'Revisar BFS e DFS',
        'due_date': '2026-12-04T18:00:00-03:00',
        'subject_id': subject_id,
    }
    data.update(overrides)
    return data


def iso(dt):
    return dt.isoformat()


# ---------- Criar ----------


def test_create_task(client, auth, subject):
    response = client.post(
        f'{TASKS_URL}/', headers=auth, json=task_payload(subject.id)
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['name'] == 'Estudar grafos'
    assert response.json()['status'] == 'pending'
    assert response.json()['priority'] == 'low'


def test_create_task_sem_due_date(client, auth, subject):
    response = client.post(
        f'{TASKS_URL}/',
        headers=auth,
        json=task_payload(subject.id, due_date=None),
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['due_date'] is None
    assert response.json()['is_overdue'] is False


def test_create_task_due_date_salvo_em_utc(client, auth, subject):
    response = client.post(
        f'{TASKS_URL}/', headers=auth, json=task_payload(subject.id)
    )

    # 18h em Fortaleza (UTC-3) = 21h em UTC
    due = datetime.fromisoformat(response.json()['due_date'])
    assert due.hour == 21


def test_create_task_status_invalido(client, auth, subject):
    response = client.post(
        f'{TASKS_URL}/',
        headers=auth,
        json=task_payload(subject.id, status='feito'),
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


def test_create_task_nome_repetido(client, auth, subject, task):
    response = client.post(
        f'{TASKS_URL}/',
        headers=auth,
        json=task_payload(subject.id, name=task.name),
    )

    assert response.status_code == HTTPStatus.CONFLICT


def test_create_task_subject_inexistente(client, auth):
    response = client.post(
        f'{TASKS_URL}/', headers=auth, json=task_payload(999)
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_create_task_com_subject_de_outra_usuaria(client, auth, other_subject):
    response = client.post(
        f'{TASKS_URL}/', headers=auth, json=task_payload(other_subject.id)
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


# ---------- is_overdue ----------


def test_task_atrasada(client, auth, subject):
    passado = datetime.now(UTC) - timedelta(days=1)
    response = client.post(
        f'{TASKS_URL}/',
        headers=auth,
        json=task_payload(subject.id, due_date=iso(passado)),
    )

    assert response.json()['is_overdue'] is True


def test_task_no_prazo(client, auth, subject):
    futuro = datetime.now(UTC) + timedelta(days=1)
    response = client.post(
        f'{TASKS_URL}/',
        headers=auth,
        json=task_payload(subject.id, due_date=iso(futuro)),
    )

    assert response.json()['is_overdue'] is False


def test_task_concluida_nao_fica_atrasada(client, auth, subject):
    passado = datetime.now(UTC) - timedelta(days=1)
    response = client.post(
        f'{TASKS_URL}/',
        headers=auth,
        json=task_payload(subject.id, due_date=iso(passado), status='done'),
    )

    assert response.json()['is_overdue'] is False


# ---------- Listar ----------


def test_list_tasks(client, auth, task):
    response = client.get(f'{TASKS_URL}/', headers=auth)

    assert response.status_code == HTTPStatus.OK
    assert len(response.json()) == 1
    assert response.json()[0]['checklist_items'] == []


def test_list_tasks_nao_mostra_de_outra_usuaria(client, auth, other_task):
    response = client.get(f'{TASKS_URL}/', headers=auth)

    assert response.json() == []


def test_list_tasks_filtro_da_semana(client, auth, subject):
    datas = {
        'Semana passada': '2026-11-25T10:00:00-03:00',
        'Esta semana': '2026-12-02T10:00:00-03:00',
        'Semana que vem': '2026-12-09T10:00:00-03:00',
    }
    for nome, due in datas.items():
        client.post(
            f'{TASKS_URL}/',
            headers=auth,
            json=task_payload(subject.id, name=nome, due_date=due),
        )

    response = client.get(
        f'{TASKS_URL}/?start=2026-11-30&end=2026-12-06', headers=auth
    )

    nomes = [t['name'] for t in response.json()]
    assert nomes == ['Esta semana']


def test_list_tasks_filtro_inclui_domingo_inteiro(client, auth, subject):
    client.post(
        f'{TASKS_URL}/',
        headers=auth,
        json=task_payload(
            subject.id, name='Domingo à tarde', due_date='2026-12-06T15:00:00Z'
        ),
    )

    response = client.get(
        f'{TASKS_URL}/?start=2026-11-30&end=2026-12-06', headers=auth
    )

    assert len(response.json()) == 1


def test_list_tasks_sem_filtro_mostra_todas(client, auth, subject):
    for i, due in enumerate([
        '2026-11-25T10:00:00-03:00',
        '2026-12-09T10:00:00-03:00',
        None,
    ]):
        client.post(
            f'{TASKS_URL}/',
            headers=auth,
            json=task_payload(subject.id, name=f'Tarefa {i}', due_date=due),
        )

    response = client.get(f'{TASKS_URL}/', headers=auth)

    assert len(response.json()) == 3


def test_list_tasks_com_checklist_em_ordem(client, auth, task):
    for texto in ['Primeiro', 'Segundo', 'Terceiro']:
        client.post(
            f'{CHECKLIST_URL}/',
            headers=auth,
            json={'text': texto, 'task_id': task.id},
        )

    response = client.get(f'{TASKS_URL}/', headers=auth)

    itens = response.json()[0]['checklist_items']
    assert [i['text'] for i in itens] == ['Primeiro', 'Segundo', 'Terceiro']


def test_list_tasks_limit(client, auth, subject):
    for i in range(5):
        client.post(
            f'{TASKS_URL}/',
            headers=auth,
            json=task_payload(subject.id, name=f'Tarefa {i}'),
        )

    response = client.get(f'{TASKS_URL}/?limit=2', headers=auth)

    assert len(response.json()) == 2


# ---------- Buscar ----------


def test_get_task(client, auth, task):
    response = client.get(f'{TASKS_URL}/{task.id}', headers=auth)

    assert response.status_code == HTTPStatus.OK
    assert response.json()['id'] == task.id


def test_get_task_inexistente(client, auth):
    response = client.get(f'{TASKS_URL}/999', headers=auth)

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_get_task_de_outra_usuaria(client, auth, other_task):
    response = client.get(f'{TASKS_URL}/{other_task.id}', headers=auth)

    assert response.status_code == HTTPStatus.NOT_FOUND


# ---------- Atualizar ----------


def test_update_task(client, auth, task, subject):
    response = client.put(
        f'{TASKS_URL}/{task.id}',
        headers=auth,
        json=task_payload(
            subject.id, name='Novo nome', status='in_progress', priority='high'
        ),
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['name'] == 'Novo nome'
    assert response.json()['status'] == 'in_progress'
    assert response.json()['priority'] == 'high'


def test_update_task_de_outra_usuaria(client, auth, other_task, subject):
    response = client.put(
        f'{TASKS_URL}/{other_task.id}',
        headers=auth,
        json=task_payload(subject.id),
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_update_task_para_subject_de_outra_usuaria(
    client, auth, task, other_subject
):
    response = client.put(
        f'{TASKS_URL}/{task.id}',
        headers=auth,
        json=task_payload(other_subject.id),
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_update_task_nome_repetido(client, auth, task, subject):
    outra = client.post(
        f'{TASKS_URL}/',
        headers=auth,
        json=task_payload(subject.id, name='Outra tarefa'),
    ).json()

    response = client.put(
        f'{TASKS_URL}/{outra["id"]}',
        headers=auth,
        json=task_payload(subject.id, name=task.name),
    )

    assert response.status_code == HTTPStatus.CONFLICT


# ---------- Apagar ----------


def test_delete_task(client, auth, task):
    response = client.delete(f'{TASKS_URL}/{task.id}', headers=auth)

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'Task deleted'}

    response = client.get(f'{TASKS_URL}/{task.id}', headers=auth)
    assert response.status_code == HTTPStatus.NOT_FOUND


def test_delete_task_apaga_checklist_junto(client, auth, task, session):
    from recall.models.models import ChecklistItem

    client.post(
        f'{CHECKLIST_URL}/',
        headers=auth,
        json={'text': 'Item', 'task_id': task.id},
    )

    client.delete(f'{TASKS_URL}/{task.id}', headers=auth)

    restantes = session.query(ChecklistItem).filter_by(task_id=task.id).all()
    assert restantes == []


def test_delete_task_de_outra_usuaria(client, auth, other_task):
    response = client.delete(f'{TASKS_URL}/{other_task.id}', headers=auth)

    assert response.status_code == HTTPStatus.NOT_FOUND
