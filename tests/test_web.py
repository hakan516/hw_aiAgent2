from campus_support.app import create_app


VALID_FORM = {
    "student_name": "Kemal Yildiz",
    "email": "kemal@example.edu",
    "department": "Physics",
    "reported_category": "classroom_tech",
    "location": "Science Hall 201",
    "description": "The projector stopped working today during class and HDMI shows no laptop signal.",
    "urgency": "high",
}


def test_student_can_submit_ticket_and_staff_can_update_status(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "web.sqlite3"))
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    app = create_app(testing=True)
    client = app.test_client()

    response = client.post("/tickets", data=VALID_FORM, follow_redirects=True)

    assert response.status_code == 200
    assert b"Classroom Technology" in response.data
    assert b"Suggested quick fix" in response.data

    queue = client.get("/staff?priority=High")
    assert queue.status_code == 200
    assert b"Kemal Yildiz" in queue.data

    update = client.post("/staff/tickets/1/status", data={"status": "resolved"}, follow_redirects=True)
    assert update.status_code == 200
    assert b"Resolved" in update.data


def test_invalid_form_returns_validation_errors(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "invalid.sqlite3"))
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    app = create_app(testing=True)
    client = app.test_client()

    response = client.post(
        "/tickets",
        data={
            "student_name": "",
            "email": "bad-email",
            "department": "IT",
            "reported_category": "login_access",
            "description": "Too short",
            "urgency": "normal",
        },
    )

    assert response.status_code == 400
    assert b"Student name is required." in response.data
    assert b"Email address must be valid." in response.data
