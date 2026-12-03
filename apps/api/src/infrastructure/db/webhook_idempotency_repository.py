import hmac
from uuid import UUID, uuid4

from sqlalchemy.dialects.postgresql import insert as postgresql_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlmodel import Session, select

from src.application.webhooks.process_external_event import (
    InboundWebhookIdempotencyRepository,
    WebhookIdempotencyStatus,
)
from src.infrastructure.db.models import InboundWebhookIdempotencyModel


class SqlModelInboundWebhookIdempotencyRepository(InboundWebhookIdempotencyRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def claim(
        self,
        user_id: UUID,
        idempotency_key: str,
        request_hash: str,
    ) -> WebhookIdempotencyStatus:
        model = InboundWebhookIdempotencyModel
        values = {
            "id": uuid4(),
            "user_id": user_id,
            "idempotency_key": idempotency_key,
            "request_hash": request_hash,
        }
        dialect_name = self._session.get_bind().dialect.name
        if dialect_name == "postgresql":
            statement = postgresql_insert(model).values(**values)
        elif dialect_name == "sqlite":
            statement = sqlite_insert(model).values(**values)
        else:
            raise RuntimeError(
                f"Webhook idempotency is not supported for database dialect '{dialect_name}'"
            )

        statement = statement.on_conflict_do_nothing(
            index_elements=[model.user_id, model.idempotency_key]
        ).returning(model.id)
        if self._session.execute(statement).scalar_one_or_none() is not None:
            return WebhookIdempotencyStatus.CLAIMED

        existing = self._session.exec(
            select(model).where(
                model.user_id == user_id,
                model.idempotency_key == idempotency_key,
            )
        ).one_or_none()
        if existing is None:
            raise RuntimeError("Conflicting webhook idempotency record could not be read")
        if hmac.compare_digest(existing.request_hash, request_hash):
            return WebhookIdempotencyStatus.DUPLICATE
        return WebhookIdempotencyStatus.CONFLICT
