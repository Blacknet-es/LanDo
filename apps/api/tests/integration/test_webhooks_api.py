import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine, select
from sqlmodel.pool import StaticPool

from src.config import settings
from src.infrastructure.db.models import (
    EventOutboxModel,
    EventReminderModel,
    InboundWebhookIdempotencyModel,
    UserLocationModel,
)
from src.infrastructure.db.session import get_session
from src.main import app
from src.presentation.http.dependencies import get_location_trigger_use_case
from src.routers import webhooks
from src.security.auth import create_access_token
from tests.auth_utils import create_test_user, get_test_user_id


def test_settings_load_webhook_secret_from_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("WEBHOOK_SECRET", "configured-secret")

    configured = settings.__class__(_env_file=None)

    assert configured.webhook_secret == "configured-secret"


@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(name="client")
def client_fixture(session: Session):
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_location_trigger_requires_configured_secret(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "webhook_secret", "test-secret")
    response = client.post(
        "/api/v1/webhooks/location-trigger",
        json={
            "user_id": "018e345a-2095-4ffc-8d86-b1cc41be954d",
            "location_id": "loc-parents-house",
            "trigger_type": "LOCATION_ENTER",
        },
        headers={"X-LanDo-Webhook-Secret": "wrong-secret"},
    )

    assert response.status_code == 401


def test_location_trigger_accepts_valid_secret(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, session: Session
) -> None:
    monkeypatch.setattr(settings, "webhook_secret", "test-secret")
    user = create_test_user(session)
    location = UserLocationModel(
        user_id=user.id,
        name="Parents' house",
        latitude=40.0,
        longitude=-3.0,
    )
    session.add(location)
    session.commit()
    response = client.post(
        "/api/v1/webhooks/location-trigger",
        json={
            "user_id": str(user.id),
            "location_id": location.id,
            "trigger_type": "LOCATION_ENTER",
        },
        headers={"X-LanDo-Webhook-Secret": "test-secret"},
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Location trigger received"


def test_location_trigger_accepts_legacy_secret_header(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, session: Session
) -> None:
    monkeypatch.setattr(settings, "webhook_secret", "test-secret")
    user = create_test_user(session)
    location = UserLocationModel(
        user_id=user.id,
        name="Parents' house",
        latitude=40.0,
        longitude=-3.0,
    )
    session.add(location)
    session.commit()
    response = client.post(
        "/api/v1/webhooks/location-trigger",
        json={
            "user_id": str(user.id),
            "location_id": location.id,
            "trigger_type": "LOCATION_EXIT",
        },
        headers={"X-Webhook-Secret": "test-secret"},
    )

    assert response.status_code == 200


def test_location_trigger_cannot_cross_user_boundary(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    session: Session,
) -> None:
    monkeypatch.setattr(settings, "webhook_secret", "test-secret")
    owner = create_test_user(session, "location-owner@example.com")
    other_user = create_test_user(session, "other-location-user@example.com")
    location = UserLocationModel(
        user_id=owner.id,
        name="Private location",
        latitude=40.0,
        longitude=-3.0,
    )
    session.add(location)
    session.commit()

    response = client.post(
        "/api/v1/webhooks/location-trigger",
        json={
            "user_id": str(other_user.id),
            "location_id": location.id,
            "trigger_type": "LOCATION_ENTER",
        },
        headers={"X-LanDo-Webhook-Secret": "test-secret"},
    )

    assert response.status_code == 404


def test_location_trigger_rejects_unknown_trigger_type(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "webhook_secret", "test-secret")
    response = client.post(
        "/api/v1/webhooks/location-trigger",
        json={
            "user_id": "018e345a-2095-4ffc-8d86-b1cc41be954d",
            "location_id": "loc-parents-house",
            "trigger_type": "ENTER",
        },
        headers={"X-LanDo-Webhook-Secret": "test-secret"},
    )

    assert response.status_code == 422


def test_location_trigger_rejects_blank_string_identifiers(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "webhook_secret", "test-secret")
    response = client.post(
        "/api/v1/webhooks/location-trigger",
        json={
            "user_id": " ",
            "location_id": "loc-parents-house",
            "trigger_type": "LOCATION_ENTER",
        },
        headers={"X-LanDo-Webhook-Secret": "test-secret"},
    )

    assert response.status_code == 422


def test_location_trigger_rejects_missing_secret_configuration(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "webhook_secret", "")
    response = client.post(
        "/api/v1/webhooks/location-trigger",
        json={
            "user_id": "018e345a-2095-4ffc-8d86-b1cc41be954d",
            "location_id": "loc-parents-house",
            "trigger_type": "LOCATION_ENTER",
        },
    )

    assert response.status_code == 503


def test_non_ascii_secret_mismatch_returns_unauthorized(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, "webhook_secret", "test-secret")

    with pytest.raises(HTTPException) as exc_info:
        webhooks.verify_webhook_secret("ñ", None)

    assert exc_info.value.status_code == 401


def test_location_trigger_returns_safe_error_on_unexpected_exception(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "webhook_secret", "test-secret")

    class FailingUseCase:
        def execute(self, _user_id, _location_id) -> None:
            raise RuntimeError("location service unavailable")

    client.app.dependency_overrides[get_location_trigger_use_case] = lambda: FailingUseCase()
    response = client.post(
        "/api/v1/webhooks/location-trigger",
        json={
            "user_id": "018e345a-2095-4ffc-8d86-b1cc41be954d",
            "location_id": "loc-parents-house",
            "trigger_type": "LOCATION_ENTER",
        },
        headers={"X-LanDo-Webhook-Secret": "test-secret"},
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Failed to process location trigger"
    assert "location service unavailable" not in response.text


def test_external_event_returns_not_found_for_unknown_event(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, session: Session
) -> None:
    monkeypatch.setattr(settings, "webhook_secret", "test-secret")
    user = create_test_user(session)
    response = client.post(
        "/api/v1/webhooks/external-event",
        json={
            "user_id": str(user.id),
            "event_id": "missing",
            "reminder_minutes": [15],
        },
        headers={"X-LanDo-Webhook-Secret": "test-secret"},
    )

    assert response.status_code == 404


def test_external_event_deduplicates_retries_and_rejects_key_reuse(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    session: Session,
) -> None:
    monkeypatch.setattr(settings, "webhook_secret", "test-secret")
    user_id = get_test_user_id(session)
    created = client.post(
        "/api/v1/events",
        json={
            "title": "External calendar event",
            "start_time": "2026-12-03T12:00:00Z",
            "source": "CALDAV",
        },
        headers={"Authorization": f"Bearer {create_access_token(user_id)}"},
    )
    assert created.status_code == 201
    event_id = created.json()["id"]
    payload = {
        "user_id": str(user_id),
        "event_id": event_id,
        "external_event_id": "calendar-event-123",
        "reminder_minutes": [15, 30],
    }
    headers = {"X-LanDo-Webhook-Secret": "test-secret"}
    outbox_count_before = len(session.exec(select(EventOutboxModel)).all())

    first = client.post("/api/v1/webhooks/external-event", json=payload, headers=headers)
    retry = client.post("/api/v1/webhooks/external-event", json=payload, headers=headers)

    assert first.status_code == 200
    assert retry.status_code == 200
    reminders = session.exec(
        select(EventReminderModel).where(EventReminderModel.event_id == event_id)
    ).all()
    idempotency_rows = session.exec(
        select(InboundWebhookIdempotencyModel).where(
            InboundWebhookIdempotencyModel.user_id == user_id,
            InboundWebhookIdempotencyModel.idempotency_key == "calendar-event-123",
        )
    ).all()
    assert [reminder.minutes_before for reminder in reminders] == [15, 30]
    assert len(idempotency_rows) == 1
    assert len(session.exec(select(EventOutboxModel)).all()) == outbox_count_before

    conflicting_retry = client.post(
        "/api/v1/webhooks/external-event",
        json={**payload, "reminder_minutes": [45]},
        headers=headers,
    )
    assert conflicting_retry.status_code == 409
    assert len(
        session.exec(
            select(EventReminderModel).where(EventReminderModel.event_id == event_id)
        ).all()
    ) == 2


def test_external_event_idempotency_is_scoped_to_user(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    session: Session,
) -> None:
    monkeypatch.setattr(settings, "webhook_secret", "test-secret")
    first_user_id = get_test_user_id(session)
    second_user = create_test_user(session, "other-external-event@example.com")
    first_user_headers = {
        "Authorization": f"Bearer {create_access_token(first_user_id)}",
    }
    second_user_headers = {
        "Authorization": f"Bearer {create_access_token(second_user.id)}",
    }
    first_event = client.post(
        "/api/v1/events",
        json={
            "title": "First user's event",
            "start_time": "2026-12-03T12:00:00Z",
            "source": "CALDAV",
        },
        headers=first_user_headers,
    )
    second_event = client.post(
        "/api/v1/events",
        json={
            "title": "Second user's event",
            "start_time": "2026-12-03T12:00:00Z",
            "source": "CALDAV",
        },
        headers=second_user_headers,
    )
    assert first_event.status_code == 201
    assert second_event.status_code == 201

    headers = {
        "X-LanDo-Webhook-Secret": "test-secret",
        "Idempotency-Key": "shared-provider-event-123",
    }
    first_response = client.post(
        "/api/v1/webhooks/external-event",
        json={
            "user_id": str(first_user_id),
            "event_id": first_event.json()["id"],
            "reminder_minutes": [10],
        },
        headers=headers,
    )
    second_response = client.post(
        "/api/v1/webhooks/external-event",
        json={
            "user_id": str(second_user.id),
            "event_id": second_event.json()["id"],
            "reminder_minutes": [20],
        },
        headers=headers,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    first_reminders = session.exec(
        select(EventReminderModel).where(
            EventReminderModel.event_id == first_event.json()["id"]
        )
    ).all()
    second_reminders = session.exec(
        select(EventReminderModel).where(
            EventReminderModel.event_id == second_event.json()["id"]
        )
    ).all()
    idempotency_rows = session.exec(
        select(InboundWebhookIdempotencyModel).where(
            InboundWebhookIdempotencyModel.idempotency_key == "shared-provider-event-123"
        )
    ).all()
    assert [reminder.minutes_before for reminder in first_reminders] == [10]
    assert [reminder.minutes_before for reminder in second_reminders] == [20]
    assert {row.user_id for row in idempotency_rows} == {first_user_id, second_user.id}
