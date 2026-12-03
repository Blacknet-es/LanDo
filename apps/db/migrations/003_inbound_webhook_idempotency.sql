BEGIN;

CREATE TABLE inbound_webhook_idempotency (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id),
    idempotency_key VARCHAR(255) NOT NULL,
    request_hash VARCHAR(64) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_inbound_webhook_idempotency_user_key
        UNIQUE (user_id, idempotency_key)
);

INSERT INTO schema_migrations (version)
VALUES ('003_inbound_webhook_idempotency');

COMMIT;
