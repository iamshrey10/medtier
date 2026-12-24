from collections.abc import Iterator
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient

from app.dependencies import get_now
from app.domain.safety.text import MAX_TEXT_LENGTH
from app.main import app

client = TestClient(app)
PHX = ZoneInfo("America/Phoenix")
MON_10AM = datetime(2026, 12, 21, 10, 0, tzinfo=PHX)
SAT_10AM = datetime(2026, 12, 26, 10, 0, tzinfo=PHX)


def at(moment: datetime) -> None:
    app.dependency_overrides[get_now] = lambda: moment


@pytest.fixture(autouse=True)
def monday_morning() -> Iterator[None]:
    at(MON_10AM)
    yield
    app.dependency_overrides.clear()


def test_chest_pain_is_an_emergency() -> None:
    response = client.post("/v1/route", json={"text": "I have crushing chest pain"})
    body = response.json()
    assert response.status_code == 200
    assert body["emergency"] is True
    assert body["primary"] == "911"
    assert body["rule_ids"]
    assert body["care"] is None


def test_no_red_flag_is_not_an_emergency() -> None:
    response = client.post("/v1/route", json={"text": "mild sore throat since yesterday"})
    body = response.json()
    assert (body["emergency"], body["primary"], body["actions"], body["rule_ids"]) == (
        False,
        None,
        [],
        [],
    )
    # Nothing tapped and no AI yet, so it sends the student to someone who can read it.
    assert body["care"]["level"] == "asu_clinic"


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


def test_red_flag_wins_over_mild_symptoms() -> None:
    body = client.post(
        "/v1/route", json={"text": "chest pain", "symptoms": ["cough"], "worse": False}
    ).json()
    assert body["emergency"] is True
    assert body["care"] is None


def test_fever_alone_is_pharmacist() -> None:
    care = client.post("/v1/route", json={"symptoms": ["fever"]}).json()["care"]
    assert care["level"] == "pharmacist"
    assert care["facts"] == []


def test_clinic_result_carries_sourced_facts() -> None:
    care = client.post("/v1/route", json={"symptoms": ["fever", "sore_throat"]}).json()["care"]
    assert care["level"] == "asu_clinic"
    by_key = {f["key"]: f for f in care["facts"]}
    assert by_key["asu_health_services_phone"]["value"]["number"] == "480-965-3349"
    assert by_key["ship_copay_asu_health_services"]["value"]["amount_usd"] == 15
    for fact in care["facts"]:
        assert fact["source_url"].startswith("https://")
        assert fact["last_verified_at"]


def test_getting_worse_on_saturday_is_urgent_care() -> None:
    at(SAT_10AM)
    care = client.post("/v1/route", json={"symptoms": ["cough"], "worse": True}).json()["care"]
    assert care["level"] == "urgent_care"
    assert [f["key"] for f in care["facts"]] == ["ship_copay_urgent_care"]


def test_no_copay_without_the_asu_plan() -> None:
    at(SAT_10AM)
    body = {"symptoms": ["cough"], "worse": True, "insurance": "none"}
    assert client.post("/v1/route", json=body).json()["care"]["facts"] == []


@pytest.mark.parametrize(
    "body",
    [{"symptoms": ["rash"]}, {"days": -1}, {"days": 366}, {"insurance": "medicare"}],
)
def test_bad_care_inputs_are_rejected(body: dict[str, object]) -> None:
    assert client.post("/v1/route", json=body).status_code == 422


def test_cors_allows_the_web_app() -> None:
    response = client.options(
        "/v1/route",
        headers={"Origin": "http://localhost:3000", "Access-Control-Request-Method": "POST"},
    )
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_cors_blocks_other_sites() -> None:
    response = client.post("/v1/route", json={}, headers={"Origin": "https://evil.example"})
    assert "access-control-allow-origin" not in response.headers
