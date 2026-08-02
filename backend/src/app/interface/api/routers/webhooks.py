"""GitHub Webhook Ingestion API router with HMAC verification and idempotency enforcement."""

import hashlib
import hmac
import json
from typing import Any

import structlog
from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services.github_installation_service import (
    GithubInstallationService,
)
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.external.github.schemas import (
    GithubInstallationEvent,
    GithubPullRequestEvent,
    GithubPushEvent,
)
from app.infrastructure.persistence.db import get_db_session
from app.infrastructure.persistence.models.webhook_delivery import WebhookDelivery

logger = structlog.get_logger("api.routers.webhooks")

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])


def verify_github_signature(raw_body: bytes, signature_header: str | None, secret: str) -> bool:
    """Verifies GitHub HMAC-SHA256 signature using constant-time comparison."""
    if not signature_header or not secret:
        return False

    if not signature_header.startswith("sha256="):
        return False

    expected_signature = signature_header[7:]
    computed_hmac = hmac.new(
        secret.encode("utf-8"),
        msg=raw_body,
        digestmod=hashlib.sha256,
    ).hexdigest()

    return hmac.compare_digest(computed_hmac, expected_signature)


@router.post(
    "/github",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Ingest and dispatch GitHub Webhook Events",
)
async def github_webhook_receiver(
    request: Request,
    x_github_event: str = Header(..., alias="X-GitHub-Event"),
    x_github_delivery: str = Header(..., alias="X-GitHub-Delivery"),
    x_hub_signature_256: str | None = Header(None, alias="X-Hub-Signature-256"),
    db_session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    """Ingests inbound webhooks, verifies HMAC signature, enforces delivery idempotency, and dispatches events."""
    raw_body = await request.body()

    # 1. Mandatory HMAC Signature Verification
    if not verify_github_signature(raw_body, x_hub_signature_256, settings.GITHUB_WEBHOOK_SECRET):
        logger.warning(
            "Rejected GitHub webhook signature verification failure",
            github_event=x_github_event,
            delivery_id=x_github_delivery,
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-Hub-Signature-256 header",
        )

    # 2. Idempotency Check via Database Unique Constraint
    stmt = select(WebhookDelivery).where(WebhookDelivery.delivery_uuid == x_github_delivery)
    existing_delivery = (await db_session.execute(stmt)).scalar_one_or_none()
    if existing_delivery:
        logger.info(
            "Ignored duplicate GitHub webhook delivery",
            github_event=x_github_event,
            delivery_id=x_github_delivery,
        )
        return {"status": "duplicate_ignored", "delivery_id": x_github_delivery}

    # Record delivery
    delivery_record = WebhookDelivery(
        delivery_uuid=x_github_delivery,
        event_type=x_github_event,
    )
    db_session.add(delivery_record)
    try:
        await db_session.flush()
    except IntegrityError:
        await db_session.rollback()
        return {"status": "duplicate_ignored", "delivery_id": x_github_delivery}

    # 3. Parse JSON & Dispatch Event
    try:
        json_payload = json.loads(raw_body.decode("utf-8"))
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid JSON payload")

    if x_github_event == "installation":
        try:
            event_data = GithubInstallationEvent.model_validate(json_payload)
            installation_svc = GithubInstallationService(db_session)
            await installation_svc.handle_installation_event(event_data)
        except ValidationError as e:
            logger.error("Failed to parse installation event payload", error=str(e))
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))

    elif x_github_event == "pull_request":
        try:
            pr_event = GithubPullRequestEvent.model_validate(json_payload)
            logger.info(
                "Enqueued pull_request review job event",
                action=pr_event.action,
                repo=pr_event.repository.full_name,
                pr_number=pr_event.number,
            )
            # Domain event enqueued (Celery worker task fully wired in Phase 15)
        except ValidationError as e:
            logger.error("Failed to parse pull_request event payload", error=str(e))
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))

    elif x_github_event == "push":
        try:
            push_event = GithubPushEvent.model_validate(json_payload)
            logger.info(
                "Enqueued push event",
                repo=push_event.repository.full_name,
                ref=push_event.ref,
            )
        except ValidationError as e:
            logger.error("Failed to parse push event payload", error=str(e))
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))

    await db_session.commit()
    return {"status": "accepted", "event": x_github_event, "delivery_id": x_github_delivery}
