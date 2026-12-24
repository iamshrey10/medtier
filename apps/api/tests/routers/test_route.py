from fastapi.testclient import TestClient

from app.domain.safety.text import MAX_TEXT_LENGTH
from app.main import app

client = TestClient(app)


def test_chest_pain_is_an_emergency() -> None:
    response = client.post("/v1/route", json={"text": "I have crushing chest pain"})
    body = response.json()
    assert response.status_code == 200
    assert body["emergency"] is True
    assert body["primary"] == "911"
    assert body["rule_ids"]


def test_no_red_flag_is_not_an_emergency() -> None:
    response = client.post("/v1/route", json={"text": "mild sore throat since yesterday"})
    assert response.json() == {"emergency": False, "primary": None, "actions": [], "rule_ids": []}


def test_empty_request_is_allowed() -> None:
    assert client.post("/v1/route", json={}).json()["emergency"] is False


def test_answer_yes_fires_its_rule() -> None:
    response = client.post("/v1/route", json={"text": "", "answers": {"RF-01": "not_sure"}})
    assert response.json()["rule_ids"] == ["RF-01"]


def test_text_at_the_limit_is_accepted() -> None:
    response = client.post("/v1/route", json={"text": "a" * MAX_TEXT_LENGTH})
    assert response.status_code == 200


def test_text_over_the_limit_is_rejected_not_cut() -> None:
    secret = "zebra-canary-" + "a" * MAX_TEXT_LENGTH
    response = client.post("/v1/route", json={"text": secret})
    assert response.status_code == 422
    body = response.json()
    assert body["code"] == "text_too_long"
    assert body["max_length"] == MAX_TEXT_LENGTH
    assert "zebra-canary" not in response.text


def test_over_limit_text_hiding_a_red_flag_is_still_rejected() -> None:
    text = "a" * MAX_TEXT_LENGTH + " chest pain"
    assert client.post("/v1/route", json={"text": text}).status_code == 422


def test_unknown_rule_id_is_rejected() -> None:
    response = client.post("/v1/route", json={"answers": {"RF-99": "yes"}})
    assert response.status_code == 422
    assert response.json() == {"code": "invalid_request", "fields": [["body", "answers"]]}


def test_unknown_field_is_rejected() -> None:
    assert client.post("/v1/route", json={"txt": "x"}).status_code == 422
