import pytest

import app as app_module


@pytest.fixture
def client():
    app_module.tasks.clear()
    app_module.next_id = 1
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_list_empty(client):
    assert client.get("/tasks").get_json() == []


def test_create_task(client):
    res = client.post("/tasks", json={"title": "Apprendre Jenkins"})
    assert res.status_code == 201
    assert res.get_json() == {"id": 1, "title": "Apprendre Jenkins", "done": False}


def test_create_task_without_title(client):
    res = client.post("/tasks", json={})
    assert res.status_code == 400


def test_complete_task(client):
    client.post("/tasks", json={"title": "Écrire un Jenkinsfile"})
    res = client.put("/tasks/1/done")
    assert res.status_code == 200
    assert res.get_json()["done"] is True


def test_complete_unknown_task(client):
    assert client.put("/tasks/99/done").status_code == 404


def test_metrics_endpoint(client):
    client.get("/health")
    res = client.get("/metrics")
    assert res.status_code == 200
    assert b"flask_http_request_total" in res.data


# Exercice 2 : décommente ce test pour faire échouer le pipeline,
# observe le résultat dans Jenkins, puis corrige-le.
# def test_volontairement_faux(client):
#     assert client.get("/health").status_code == 500
