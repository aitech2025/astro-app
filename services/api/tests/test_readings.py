"""Saved profiles and readings, on a real PostgreSQL database. Every test is rolled back."""
import re
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.orm import Session

from app.core.auth import AccountContext, get_current_account
from app.core.config import settings
from app.db.models import BirthProfile, Person, Reading, User, VedicProfile, Workspace
from app.db.session import engine, get_db
from app.main import app

BODY = {"display_name": "Sample", "relationship": "self", "birth_date": "1990-01-01",
        "local_birth_time": "12:00", "time_precision": "exact",
        "place": {"label": "Hyderabad", "latitude": 17.38, "longitude": 78.46, "iana_timezone": "Asia/Kolkata"}}


@pytest.fixture
def db():
    with engine.connect() as connection:
        outer = connection.begin()
        with Session(connection, autoflush=False, expire_on_commit=False,
                     join_transaction_mode="create_savepoint") as session:
            yield session
        outer.rollback()


def account(db):
    tag = uuid4().hex
    user = User(auth_subject=tag, email=f"{tag}@example.test")
    db.add(user)
    db.flush()
    workspace = Workspace(owner_user_id=user.id, name="Test")
    db.add(workspace)
    db.commit()
    return AccountContext(user, workspace)


@pytest.fixture
def client(db, monkeypatch):
    monkeypatch.setattr(settings, "allow_draft_rules", True)
    current = {"account": account(db)}
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_current_account] = lambda: current["account"]
    test_client = TestClient(app, base_url="http://test/api/v1")
    test_client.sign_in_as = lambda other: current.update(account=other)
    yield test_client
    app.dependency_overrides.clear()


def save(client, **changes):
    reply = client.post("birth-profiles", json=BODY | changes)
    assert reply.status_code == 201, reply.text
    return reply.json()


def test_a_reading_is_saved_once_and_reopens_unchanged(client):
    profile = save(client)
    first = client.post(f"birth-profiles/{profile['id']}/readings")
    again = client.post(f"birth-profiles/{profile['id']}/readings")
    assert (first.status_code, again.status_code) == (201, 200)
    assert first.json() == again.json() == client.get(f"readings/{first.json()['id']}").json()
    listed = client.get("readings").json()
    assert [(r["id"], r["display_name"]) for r in listed] == [(first.json()["id"], "Sample")]
    assert [o["topic"] for o in listed[0]["outcomes"]] == ["career", "money", "home", "learning", "others"]


def test_editing_birth_details_leaves_old_readings_alone(client):
    profile = save(client)
    old = client.post(f"birth-profiles/{profile['id']}/readings").json()
    edited = client.patch(f"birth-profiles/{profile['id']}", json=BODY | {"local_birth_time": "18:30"})
    assert edited.status_code == 200
    new = client.post(f"birth-profiles/{profile['id']}/readings").json()
    assert new["id"] != old["id"] and new["birth"]["local_birth_time"] == "18:30:00"
    assert client.get(f"readings/{old['id']}").json() == old


def test_unknown_birth_time_is_saved_as_unknown(client):
    profile = save(client, local_birth_time=None, time_precision="unknown")
    reading = client.post(f"birth-profiles/{profile['id']}/readings").json()
    assert reading["birth"]["local_birth_time"] is None
    assert reading["result"]["birth_time_known"] is False


def test_draft_rules_stay_off_in_saved_readings(client, monkeypatch):
    monkeypatch.setattr(settings, "allow_draft_rules", False)
    profile = save(client)
    reading = client.post(f"birth-profiles/{profile['id']}/readings").json()
    assert reading["result"]["predictions_available"] is False and reading["result"]["areas"] == []


def test_a_reading_comes_from_the_saved_vedic_profile_and_keeps_its_evidence(client, db):
    profile = save(client)
    reading = client.post(f"birth-profiles/{profile['id']}/readings").json()
    stored = db.scalar(select(Reading.result).where(Reading.id == UUID(reading["id"])))
    calculated = vedic(client, profile)
    assert calculated.status_code == 200
    assert stored["calculation"] == {"vedic_profile_id": calculated.json()["id"],
                                     "output_hash": calculated.json()["result"]["output_hash"]}
    assert [s["system"] for s in stored["predictions"][0]["systems"]] == ["parashari", "kp", "prashna"]
    assert stored["predictions"][0]["systems"][0]["findings"][0]["source"]["locator"]


def test_no_reply_names_a_method(client):
    profile = save(client)
    replies = [client.post(f"birth-profiles/{profile['id']}/readings"), vedic(client, profile), client.get("readings"),
               client.get(f"birth-profiles/{profile['id']}/vedic-profiles")]
    replies.append(client.get(f"vedic-profiles/{replies[1].json()['id']}/transits"))
    for reply in replies:
        assert not re.search(r"par[aā][sś]h?[aā]r|\bKP\b|krishnamurti|pra[sś]h?na|jataka", reply.text, re.I)


def test_another_account_sees_nothing(client, db):
    profile = save(client)
    reading = client.post(f"birth-profiles/{profile['id']}/readings").json()
    client.sign_in_as(account(db))
    assert client.get("readings").json() == client.get("birth-profiles").json() == []
    replies = [client.get(f"readings/{reading['id']}"), client.delete(f"birth-profiles/{profile['id']}"),
               client.patch(f"birth-profiles/{profile['id']}", json=BODY),
               client.post(f"birth-profiles/{profile['id']}/readings")]
    assert [r.status_code for r in replies] == [404] * 4


def test_deleting_a_profile_deletes_everything_about_the_person(client, db):
    profile = save(client)
    client.post(f"birth-profiles/{profile['id']}/readings")
    assert client.delete(f"birth-profiles/{profile['id']}").status_code == 204
    person = UUID(profile["person_id"])
    assert db.scalar(select(Person.id).where(Person.id == person)) is None
    for table in (BirthProfile, Reading):
        assert db.scalar(select(table.id).where(table.person_id == person)) is None


def test_the_database_refuses_to_change_a_reading(client, db):
    profile = save(client)
    client.post(f"birth-profiles/{profile['id']}/readings")
    with pytest.raises(DBAPIError, match="cannot be changed"), db.begin_nested():
        db.execute(text("UPDATE readings SET engine_version = 'x' WHERE person_id = :p"),
                   {"p": profile["person_id"]})


def test_the_database_refuses_a_reading_in_another_workspace(client, db):
    profile = save(client)
    other = account(db)
    with pytest.raises(IntegrityError), db.begin_nested():
        db.add(Reading(workspace_id=other.workspace.id, person_id=UUID(profile["person_id"]),
                       birth_snapshot={}, result={}, engine_version="x", content_hash="x"))
        db.flush()


def test_only_one_profile_is_the_account_holders(client):
    own = save(client)
    assert client.post("birth-profiles", json=BODY).status_code == 409
    friend = save(client, relationship="friend")
    assert client.patch(f"birth-profiles/{own['id']}", json=BODY).status_code == 200
    assert client.patch(f"birth-profiles/{friend['id']}", json=BODY).status_code == 409


@pytest.mark.parametrize("changes", [
    {"birth_date": "2020-01-01"}, {"birth_date": "2999-01-01"}, {"birth_date": "1850-01-01"},
    {"place": BODY["place"] | {"latitude": 80}}, {"relationship": "boss"}])
def test_details_that_cannot_give_a_reading_are_not_saved(client, changes):
    assert client.post("birth-profiles", json=BODY | changes).status_code == 422
    assert client.get("birth-profiles").json() == []


# Vedic profiles

def vedic(client, profile):
    return client.post(f"birth-profiles/{profile['id']}/vedic-profile")


def test_a_vedic_profile_is_calculated_once_and_reopens_unchanged(client):
    profile = save(client)
    first, again = vedic(client, profile), vedic(client, profile)
    assert (first.status_code, again.status_code) == (201, 200), first.text
    assert first.json() == again.json() == client.get(f"vedic-profiles/{first.json()['id']}").json()
    assert first.json()["current_periods"][0]["level"] == "Mahadasha"
    assert "Sample" not in first.text


def test_editing_birth_details_recalculates_and_keeps_the_old_version(client):
    profile = save(client)
    old = vedic(client, profile).json()
    client.patch(f"birth-profiles/{profile['id']}", json=BODY | {"local_birth_time": "18:30"})
    new = vedic(client, profile)
    assert new.status_code == 201 and new.json()["birth"]["local_birth_time"] == "18:30:00"
    assert new.json()["result"]["identity"]["ascendant_sign"] != old["result"]["identity"]["ascendant_sign"]
    assert client.get(f"vedic-profiles/{old['id']}").json()["result"] == old["result"]
    versions = client.get(f"birth-profiles/{profile['id']}/vedic-profiles").json()
    assert {v["id"] for v in versions} == {old["id"], new.json()["id"]}


def test_a_new_name_does_not_recalculate(client):
    profile = save(client)
    vedic(client, profile)
    client.patch(f"birth-profiles/{profile['id']}", json=BODY | {"display_name": "Other"})
    assert vedic(client, profile).status_code == 200


def test_drafts_saved_earlier_are_hidden_once_draft_rules_are_off(client, monkeypatch):
    profile = save(client)
    old = vedic(client, profile).json()
    assert old["result"]["yogas"]["findings"]
    monkeypatch.setattr(settings, "allow_draft_rules", False)
    for shown in (client.get(f"vedic-profiles/{old['id']}").json(), vedic(client, profile).json()):
        assert shown["result"]["yogas"]["findings"] is None is shown["result"]["compatibility"]["manglik"]


def test_life_periods_open_level_by_level(client):
    saved = vedic(client, save(client)).json()
    inside = client.get(f"vedic-profiles/{saved['id']}/dashas", params={"path": "Moon/Mercury"}).json()
    assert [p["level"] for p in inside] == ["Pratyantardasha"] * 9 and inside[0]["planet"] == "Mercury"
    assert client.get(f"vedic-profiles/{saved['id']}/dashas", params={"path": "Pluto"}).status_code == 422
    unknown = vedic(client, save(client, relationship="other", local_birth_time=None, time_precision="unknown")).json()
    assert client.get(f"vedic-profiles/{unknown['id']}/dashas").status_code == 422


def test_todays_positions_and_the_yearly_chart_come_from_the_saved_profile(client):
    saved = vedic(client, save(client)).json()
    now = client.get(f"vedic-profiles/{saved['id']}/transits").json()
    assert len(now["planets"]) == 9 and all(p["house"] and p["house_from_moon"] for p in now["planets"])
    year = client.get(f"vedic-profiles/{saved['id']}/years/2026")
    assert year.status_code == 200 and year.json()["completed_age"] == 36
    assert [client.get(f"vedic-profiles/{saved['id']}/years/{y}").status_code for y in (1989, 2052, 9999)] == [422] * 3
    unknown = vedic(client, save(client, relationship="other", local_birth_time=None, time_precision="unknown")).json()
    assert client.get(f"vedic-profiles/{unknown['id']}/years/2026").status_code == 422
    assert {p["house"] for p in client.get(f"vedic-profiles/{unknown['id']}/transits").json()["planets"]} == {None}


def test_another_account_cannot_reach_a_vedic_profile(client, db):
    profile = save(client)
    saved = vedic(client, profile).json()
    client.sign_in_as(account(db))
    replies = [vedic(client, profile), client.get(f"vedic-profiles/{saved['id']}"),
               client.get(f"vedic-profiles/{saved['id']}/dashas"),
               client.get(f"vedic-profiles/{saved['id']}/transits"),
               client.get(f"vedic-profiles/{saved['id']}/years/2026"),
               client.get(f"birth-profiles/{profile['id']}/vedic-profiles")]
    assert [r.status_code for r in replies] == [404] * 6


def test_vedic_profiles_cannot_be_changed_and_go_with_the_person(client, db):
    profile = save(client)
    vedic(client, profile)
    with pytest.raises(DBAPIError, match="cannot be changed"), db.begin_nested():
        db.execute(text("UPDATE vedic_profiles SET engine_version = 'x' WHERE person_id = :p"),
                   {"p": profile["person_id"]})
    assert client.delete(f"birth-profiles/{profile['id']}").status_code == 204
    assert db.scalar(select(VedicProfile.id).where(VedicProfile.person_id == UUID(profile["person_id"]))) is None
