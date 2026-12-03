import logging
import secrets
from collections.abc import Callable
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field, field_validator

from src.application.webhooks.process_external_event import (
    ProcessExternalEventWebhookCommand,
    ProcessExternalEventWebhookUseCase,
    WebhookIdempotencyStatus,
)
from src.application.webhooks.process_location_trigger import (
    ProcessLocationTriggerUseCase,
    WebhookLocationNotFound,
    WebhookUserNotFound,
)
from src.config import settings
from src.domain.events.exceptions import EventNotFoundException
from src.domain.events.value_objects import TriggerType
from src.presentation.http.dependencies import (
    get_location_trigger_use_case,
    get_process_external_event_webhook_use_case_factory,
)

router = APIRouter()
logger = logging.getLogger(__name__)


def verify_webhook_secret(
    lando_secret: str | None = Header(default=None, alias="X-LanDo-Webhook-Secret"),
    legacy_secret: str | None = Header(default=None, alias="X-Webhook-Secret"),
) -> None:
    configured_secret = settings.webhook_secret
    if not configured_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Webhook secret is not configured",
        )
    provided_secret = lando_secret if lando_secret is not None else legacy_secret
    if provided_secret is None or not secrets.compare_digest(
        provided_secret.encode("utf-8"), configured_secret.encode("utf-8")
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid webhook secret",
        )


class LocationTriggerRequest(BaseModel):
    user_id: UUID
    location_id: str = Field(min_length=1)
    trigger_type: TriggerType

    @field_validator("location_id")
    @classmethod
    def identifiers_must_not_be_blank(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Identifier must not be blank")
        return normalized


class ExternalEventRequest(BaseModel):
    user_id: UUID
    event_id: str = Field(min_length=1, max_length=255)
    external_event_id: str | None = Field(default=None, min_length=1, max_length=255)
    reminder_minutes: list[int] = Field(default_factory=list)

    @field_validator("event_id", "external_event_id")
    @classmethod
    def identifiers_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        if not normalized:
            raise ValueError("Identifier must not be blank")
        return normalized


class WebhookResponse(BaseModel):
    message: str


@router.post("/location-trigger", response_model=WebhookResponse)
def location_trigger(
    payload: LocationTriggerRequest,
    _: None = Depends(verify_webhook_secret),
    use_case: ProcessLocationTriggerUseCase = Depends(get_location_trigger_use_case),
) -> WebhookResponse:
    try:
        use_case.execute(payload.user_id, payload.location_id)
        return WebhookResponse(message="Location trigger received")
    except WebhookUserNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except WebhookLocationNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception(
            "Failed to process location trigger for user %s and location %s",
            payload.user_id,
            payload.location_id,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process location trigger",
        ) from exc


@router.post("/external-event", response_model=WebhookResponse)
def external_event(
    event_data: ExternalEventRequest,
    idempotency_key: str | None = Header(
        default=None,
        alias="Idempotency-Key",
        max_length=255,
    ),
    _: None = Depends(verify_webhook_secret),
    use_case_factory: Callable[[UUID], ProcessExternalEventWebhookUseCase] = Depends(
        get_process_external_event_webhook_use_case_factory
    ),
) -> WebhookResponse:
    provided_key = idempotency_key
    if provided_key is None:
        provided_key = event_data.external_event_id or event_data.event_id
    idempotency_key = provided_key.strip()
    if not idempotency_key:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Idempotency-Key must not be blank",
        )

    use_case = use_case_factory(event_data.user_id)
    command = ProcessExternalEventWebhookCommand(
        user_id=event_data.user_id,
        event_id=event_data.event_id,
        external_event_id=event_data.external_event_id,
        reminder_minutes=event_data.reminder_minutes,
        idempotency_key=idempotency_key,
    )
    try:
        result = use_case.execute(command)
    except EventNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        logger.exception(
            "Failed to process external event webhook for user %s and event %s",
            event_data.user_id,
            event_data.event_id,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process external event",
        ) from exc

    if result is WebhookIdempotencyStatus.CONFLICT:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Idempotency-Key was already used with a different payload",
        )

    return WebhookResponse(message="External event absorbed")
