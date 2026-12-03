def auth_headers(client, name="A User", email="a@example.com", password="password123"):
    register = client.post("/api/auth/register", json={"name": name, "email": email, "password": password})
    assert register.status_code == 201
    login = client.post("/api/auth/login", json={"email": email, "password": password})
    token = login.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_registration_login_and_duplicate(client):
    payload = {"name": "Test User", "email": "test@example.com", "password": "password123"}
    assert client.post("/api/auth/register", json=payload).status_code == 201
    assert client.post("/api/auth/register", json=payload).status_code == 409
    assert client.post("/api/auth/login", json={"email": payload["email"], "password": payload["password"]}).status_code == 200


def test_project_visibility_and_owner_update(client):
    owner = auth_headers(client, "Owner", "owner@example.com")
    member = auth_headers(client, "Member", "member@example.com")
    outsider = auth_headers(client, "Outsider", "outsider@example.com")

    project = client.post("/api/projects", headers=owner, json={"name": "Web Project", "description": "Test"}).json()["data"]
    member_user = client.get("/api/auth/me", headers=member).json()["data"]
    assert client.post(f"/api/projects/{project['id']}/members", headers=owner, json={"user_id": member_user["id"]}).status_code == 201

    assert client.get(f"/api/projects/{project['id']}", headers=member).status_code == 200
    assert client.get(f"/api/projects/{project['id']}", headers=outsider).status_code == 403
    assert client.put(f"/api/projects/{project['id']}", headers=owner, json={"name": "Updated"}).status_code == 200
    assert client.put(f"/api/projects/{project['id']}", headers=member, json={"name": "Forbidden"}).status_code == 403


def test_task_policies_search_and_completion(client):
    owner = auth_headers(client, "Owner", "owner2@example.com")
    member = auth_headers(client, "Member", "member2@example.com")
    outsider = auth_headers(client, "Outsider", "outsider2@example.com")

    project = client.post("/api/projects", headers=owner, json={"name": "Task Project", "description": ""}).json()["data"]
    member_user = client.get("/api/auth/me", headers=member).json()["data"]
    client.post(f"/api/projects/{project['id']}/members", headers=owner, json={"user_id": member_user["id"]})

    assert client.post(f"/api/projects/{project['id']}/tasks", headers=outsider, json={"title": "No"}).status_code == 403
    created = client.post(f"/api/projects/{project['id']}/tasks", headers=member, json={
        "title": "Finish backend",
        "description": "Complete API implementation",
        "assignee_id": member_user["id"],
        "priority": "High",
    })
    assert created.status_code == 201
    task = created.json()["data"]

    assert client.patch(f"/api/tasks/{task['id']}", headers=member, json={"status": "Completed"}).status_code == 200
    assert client.delete(f"/api/tasks/{task['id']}", headers=owner).status_code == 403
    assert client.get("/api/tasks", headers=owner, params={"search": "backend", "priority": "High"}).status_code == 200


def test_completion_requires_assignee(client):
    owner = auth_headers(client, "Owner", "owner3@example.com")
    project = client.post("/api/projects", headers=owner, json={"name": "Completion Project"}).json()["data"]
    task = client.post(f"/api/projects/{project['id']}/tasks", headers=owner, json={"title": "Incomplete", "description": "Ready"}).json()["data"]
    assert client.patch(f"/api/tasks/{task['id']}", headers=owner, json={"status": "Completed"}).status_code == 403


def test_task_update_can_clear_assignee_and_due_date(client):
    owner = auth_headers(client, "Owner", "owner4@example.com")
    member = auth_headers(client, "Member", "member4@example.com")
    project = client.post("/api/projects", headers=owner, json={"name": "Editable Tasks"}).json()["data"]
    member_user = client.get("/api/auth/me", headers=member).json()["data"]
    client.post(f"/api/projects/{project['id']}/members", headers=owner, json={"user_id": member_user["id"]})
    task = client.post(
        f"/api/projects/{project['id']}/tasks",
        headers=owner,
        json={
            "title": "Task to edit",
            "description": "Update this task",
            "assignee_id": member_user["id"],
            "due_date": "2026-12-10T18:00:00Z",
        },
    ).json()["data"]

    response = client.patch(
        f"/api/tasks/{task['id']}",
        headers=member,
        json={"assignee_id": None, "due_date": None},
    )

    assert response.status_code == 200
    assert response.json()["data"]["assignee"] is None
    assert response.json()["data"]["due_date"] is None
