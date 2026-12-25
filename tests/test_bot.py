import os
import tempfile

os.environ["DB_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from backend.main import app  # noqa: E402
from backend.services import assistant  # noqa: E402


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("ADMIN_TOKEN", raising=False)
    with TestClient(app) as c:
        yield c


def ask(client, query, session_id=None):
    session_id = session_id or client.post("/api/sessions").json()["id"]
    return client.post("/api/chat", json={"session_id": session_id, "query": query}).json()


@pytest.mark.parametrize(
    "question, expected",
    [
        ("I want a refund", "30 days"),
        ("how do i reset my password", "Forgot password"),
        ("Where can I track my order?", "tracking link"),
        ("can I pay with UPI", "UPI"),
        ("how long does delivery take", "3 to 5 working days"),
    ],
)
def test_offline_mode_finds_the_right_faq(client, question, expected):
    reply = ask(client, question)
    assert expected in reply["reply"]
    assert reply["escalated"] is False


def test_unknown_question_goes_to_a_person(client):
    assert ask(client, "Do you sell elephants in Antarctica?") == {"reply": assistant.HANDOVER, "escalated": True}


def test_greeting(client):
    assert ask(client, "Hello!")["escalated"] is False


def test_history_is_saved_in_order(client):
    sid = client.post("/api/sessions").json()["id"]
    ask(client, "hi", sid)
    ask(client, "refund please", sid)
    roles = [m["role"] for m in client.get(f"/api/sessions/{sid}/messages").json()]
    assert roles == ["user", "assistant", "user", "assistant"]


def test_unknown_session(client):
    assert client.post("/api/chat", json={"session_id": 9999, "query": "hi"}).status_code == 404


def test_gemini_reply_uses_faqs_and_history(client, monkeypatch):
    seen = {}
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setattr(assistant, "_ask_gemini", lambda p: seen.update(prompt=p) or "You have 30 days.")
    sid = client.post("/api/sessions").json()["id"]
    ask(client, "hello", sid)
    assert ask(client, "refund?", sid) == {"reply": "You have 30 days.", "escalated": False}
    assert "full refund within 30 days" in seen["prompt"]
    assert "How can I help you today?" in seen["prompt"]


def test_gemini_handover(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setattr(assistant, "_ask_gemini", lambda p: assistant.HANDOVER_TAG)
    assert ask(client, "refund?")["escalated"] is True


def test_gemini_failure_falls_back_and_hides_the_error(client, monkeypatch):
    def broken(_):
        raise RuntimeError("quota exceeded for key abc")

    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setattr(assistant, "_ask_gemini", broken)
    reply = ask(client, "refund?")
    assert "30 days" in reply["reply"]
    assert "quota" not in reply["reply"]


def test_add_upload_and_delete_faq(client):
    faq = client.post("/api/faqs", json={"question": "Do you ship to Nepal?", "answer": "Yes, in 7 days."}).json()
    assert ask(client, "ship to nepal?")["reply"] == "Yes, in 7 days."
    assert client.delete(f"/api/faqs/{faq['id']}").status_code == 204

    csv_file = {"file": ("faqs.csv", "question,answer\nGift cards?,Yes we do.\n")}
    assert client.post("/api/faqs/upload", files=csv_file).json() == {"added": 1}


@pytest.mark.parametrize(
    "name, body, code",
    [
        ("a.txt", "x", 415),
        ("a.json", "{not json", 422),
        ("a.json", '{"question": "not a list"}', 422),
        ("a.json", '[{"question": "ok", "answer": "ok"}, {"question": "no answer"}]', 422),
    ],
)
def test_bad_upload_adds_nothing(client, name, body, code):
    before = len(client.get("/api/faqs").json())
    assert client.post("/api/faqs/upload", files={"file": (name, body)}).status_code == code
    assert len(client.get("/api/faqs").json()) == before


def test_admin_token_protects_changes(client, monkeypatch):
    monkeypatch.setenv("ADMIN_TOKEN", "s3cret")
    body = {"question": "q", "answer": "a"}
    assert client.post("/api/faqs", json=body).status_code == 401
    assert client.post("/api/faqs", json=body, headers={"X-Admin-Token": "s3cret"}).status_code == 201
    assert client.get("/api/faqs").status_code == 200
