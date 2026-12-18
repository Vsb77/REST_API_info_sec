from app.models.incident import Incident, IncidentStatus, Priority
from app.models.priority_history import PriorityHistory


def test_create_incident_authenticated(client, employee_token):
    response = client.post("/incidents", headers={"Authorization": f"Bearer {employee_token}"},
        json={"title": "Попытка brute-force SSH", "description": "Зафиксировано 500 неудачных попыток входа за 10 минут", "priority": "HIGH"})
    assert response.status_code == 201
    assert response.json()["status"] == "NEW"

def test_create_incident_without_token(client):
    response = client.post("/incidents", json={"title": "Тест", "description": "Описание для тестового инцидента", "priority": "LOW"})
    assert response.status_code == 401

def test_list_incidents_with_filter(client, employee_token, db_session, employee_user):
    incident = Incident(title="Тест", description="Описание для теста фильтрации",
                        status=IncidentStatus.NEW, priority=Priority.MEDIUM, reporter_id=employee_user.id)
    db_session.add(incident); db_session.commit()
    response = client.get("/incidents?status=NEW&limit=10", headers={"Authorization": f"Bearer {employee_token}"})
    assert response.status_code == 200
    assert response.json()["total"] >= 1

def test_get_incident_by_id(client, employee_token, db_session, employee_user):
    incident = Incident(title="Инцидент для чтения", description="Описание для теста чтения",
                        status=IncidentStatus.NEW, priority=Priority.LOW, reporter_id=employee_user.id)
    db_session.add(incident); db_session.commit(); db_session.refresh(incident)
    response = client.get(f"/incidents/{incident.id}", headers={"Authorization": f"Bearer {employee_token}"})
    assert response.status_code == 200
    assert response.json()["id"] == incident.id

def test_update_priority_with_history(client, analyst_token, db_session, analyst_user):
    incident = Incident(title="Инцидент для обновления", description="Описание для теста обновления",
                        status=IncidentStatus.NEW, priority=Priority.LOW, reporter_id=analyst_user.id)
    db_session.add(incident); db_session.commit(); db_session.refresh(incident)
    response = client.patch(f"/incidents/{incident.id}", headers={"Authorization": f"Bearer {analyst_token}"},
                            json={"priority": "CRITICAL"})
    assert response.status_code == 200
    assert response.json()["priority"] == "CRITICAL"
    history_response = client.get(f"/incidents/{incident.id}/history", headers={"Authorization": f"Bearer {analyst_token}"})
    assert len(history_response.json()) == 1

def test_employee_cannot_update_status(client, employee_token, db_session, employee_user):
    incident = Incident(title="Инцидент для проверки доступа", description="Описание для теста разграничения прав",
                        status=IncidentStatus.NEW, priority=Priority.MEDIUM, reporter_id=employee_user.id)
    db_session.add(incident); db_session.commit(); db_session.refresh(incident)
    response = client.patch(f"/incidents/{incident.id}", headers={"Authorization": f"Bearer {employee_token}"},
                            json={"status": "IN_PROGRESS"})
    assert response.status_code == 403

def test_invalid_status_transition(client, analyst_token, db_session, analyst_user):
    incident = Incident(title="Инцидент для теста переходов", description="Описание для теста недопустимого перехода",
                        status=IncidentStatus.NEW, priority=Priority.MEDIUM, reporter_id=analyst_user.id)
    db_session.add(incident); db_session.commit(); db_session.refresh(incident)
    response = client.patch(f"/incidents/{incident.id}", headers={"Authorization": f"Bearer {analyst_token}"},
                            json={"status": "CLOSED"})
    assert response.status_code == 409

def test_delete_incident_by_analyst(client, analyst_token, db_session, analyst_user):
    incident = Incident(title="Инцидент для удаления", description="Описание для теста удаления",
                        status=IncidentStatus.NEW, priority=Priority.LOW, reporter_id=analyst_user.id)
    db_session.add(incident); db_session.commit(); db_session.refresh(incident)
    response = client.delete(f"/incidents/{incident.id}", headers={"Authorization": f"Bearer {analyst_token}"})
    assert response.status_code == 204
    get_response = client.get(f"/incidents/{incident.id}", headers={"Authorization": f"Bearer {analyst_token}"})
    assert get_response.status_code == 404

def test_get_priority_history(client, analyst_token, db_session, analyst_user):
    incident = Incident(title="Инцидент с историей", description="Описание для теста истории",
                        status=IncidentStatus.NEW, priority=Priority.MEDIUM, reporter_id=analyst_user.id)
    db_session.add(incident); db_session.commit(); db_session.refresh(incident)
    history = PriorityHistory(incident_id=incident.id, old_priority=Priority.LOW,
                              new_priority=Priority.MEDIUM, changed_by_id=analyst_user.id)
    db_session.add(history); db_session.commit()
    response = client.get(f"/incidents/{incident.id}/history", headers={"Authorization": f"Bearer {analyst_token}"})
    assert response.status_code == 200
    assert len(response.json()) == 1

def test_get_nonexistent_incident(client, employee_token):
    response = client.get("/incidents/99999", headers={"Authorization": f"Bearer {employee_token}"})
    assert response.status_code == 404
