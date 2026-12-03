import hashlib
import json
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol
from uuid import UUID

from src.application.events.absorb_reminders import AbsorbExternalRemindersUseCase
from src.application.events.dtos import AbsorbExternalRemindersCommand


class WebhookIdempotencyStatus(StrEnum):
    CLAIMED = "claimed"
    DUPLICATE = "duplicate"
    CONFLICT = "conflict"


class InboundWebhookIdempotencyRepository(Protocol):
    def claim(
        self,
        user_id: UUID,
        idempotency_key: str,
        request_hash: str,
    ) -> WebhookIdempotencyStatus: ...


@dataclass(frozen=True)
class ProcessExternalEventWebhookCommand:
    user_id: UUID
    event_id: str
    external_event_id: str | None
    reminder_minutes: list[int]
    idempotency_key: str


class ProcessExternalEventWebhookUseCase:
    def __init__(
        self,
        idempotency_repository: InboundWebhookIdempotencyRepository,
        absorb_reminders: AbsorbExternalRemindersUseCase,
    ) -> None:
        self._idempotency_repository = idempotency_repository
        self._absorb_reminders = absorb_reminders

    def execute(
        self,
        command: ProcessExternalEventWebhookCommand,
    ) -> WebhookIdempotencyStatus:
        request_payload = json.dumps(
            {
                "event_id": command.event_id,
                "external_event_id": command.external_event_id,
                "reminder_minutes": command.reminder_minutes,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        request_hash = hashlib.sha256(request_payload.encode("utf-8")).hexdigest()
        result = self._idempotency_repository.claim(
            command.user_id,
            command.idempotency_key,
            request_hash,
        )
        if result is not WebhookIdempotencyStatus.CLAIMED:
            return result

        self._absorb_reminders.execute(
            AbsorbExternalRemindersCommand(
                event_id=command.event_id,
                reminder_minutes=command.reminder_minutes,
            )
        )
        return result
