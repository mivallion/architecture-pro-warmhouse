"""Scripts Worker — subscribes to telemetry topics and executes script actions.

Subscribes to telemetry.> on NATS JetStream, evaluates active scripts'
conditions, and makes synchronous HTTP calls to device services.
"""

import asyncio
import json
import logging
import uuid as _uuid
from datetime import datetime, timezone

import nats
from nats.aio.client import Client as NATS
from nats.js import JetStreamContext
from nats.js.api import ConsumerConfig, DeliverPolicy
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from app.config import Settings
from app.http_client import DeviceHTTPClient
from app.metrics import (
    scripts_conditions_evaluated_total,
    scripts_errors_total,
    scripts_executed_total,
)
from app.models.domain import ScriptExecutionLog
from app.repository.sqlalchemy_repo import ScriptsRepositoryImpl

logger = logging.getLogger(__name__)


class ScriptsWorker:
    """Background worker that evaluates scripts on telemetry events."""

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        http_client: DeviceHTTPClient,
        settings: Settings,
    ) -> None:
        self._session_factory = session_factory
        self._http_client = http_client
        self._settings = settings
        self._nc: NATS | None = None
        self._js: JetStreamContext | None = None
        self._running = False
        self._sub_task: asyncio.Task | None = None

    async def start(self) -> None:
        """Connect to NATS and start subscribing to telemetry.>."""
        self._nc = await nats.connect(self._settings.NATS_URL)
        self._js = self._nc.jetstream()

        # Ensure telemetry stream exists
        try:
            await self._js.add_stream(
                name="TELEMETRY",
                subjects=["telemetry.>"],
            )
        except Exception:
            logger.info("Telemetry stream already exists or cannot be created")

        self._running = True
        self._sub_task = asyncio.create_task(self._subscribe())
        logger.info("Scripts Worker started")

    async def stop(self) -> None:
        """Stop the worker and disconnect from NATS."""
        self._running = False
        if self._sub_task:
            self._sub_task.cancel()
            try:
                await self._sub_task
            except asyncio.CancelledError:
                pass
        if self._nc:
            await self._nc.close()
        logger.info("Scripts Worker stopped")

    async def _subscribe(self) -> None:
        """Subscribe to telemetry.> with queue group."""
        if self._js is None:
            return

        consumer_config = ConsumerConfig(
            deliver_policy=DeliverPolicy.NEW,
        )

        await self._js.subscribe(
            subject="telemetry.>",
            queue="scripts-worker",
            cb=self._handle_telemetry,
            stream="TELEMETRY",
            config=consumer_config,
            manual_ack=True,
        )

    async def _handle_telemetry(self, msg) -> None:
        """Process a telemetry message.

        Steps:
        1. Parse subject to determine device_type
        2. Parse message payload to get device_id and field values
        3. Load active scripts for the house matching the device
        4. Evaluate conditions and execute actions
        """
        try:
            subject = msg.subject
            data = json.loads(msg.data)

            # Extract device info from subject (e.g., telemetry.lights → light)
            device_type = self._subject_to_device_type(subject)
            device_id = data.get("device_id", "")
            house_id = data.get("house_id", "")

            if not device_id or not house_id:
                logger.warning(
                    "Telemetry message missing device_id or house_id",
                    extra={"subject": subject},
                )
                await msg.ack()
                return

            # Load active scripts matching this device
            async with self._session_factory() as session:
                repo = ScriptsRepositoryImpl(session)
                try:
                    scripts = await repo.list_active_by_device(
                        house_id, device_id
                    )
                except Exception:
                    try:
                        await session.rollback()
                    except Exception:
                        pass
                    scripts = []

            # Evaluate each matching script
            for script in scripts:
                try:
                    await self._evaluate_and_execute(
                        script, data, session
                    )
                except Exception as exc:
                    logger.error(
                        "Error evaluating script",
                        extra={
                            "script_id": script.script_id,
                            "error": str(exc),
                        },
                    )
                    scripts_errors_total.labels(type="evaluation").inc()

            await msg.ack()
        except Exception as exc:
            logger.error(
                "Error processing telemetry message",
                extra={"error": str(exc)},
            )
            scripts_errors_total.labels(type="telemetry").inc()
            await msg.ack()

    async def _evaluate_and_execute(
        self, script, telemetry_data: dict, session: AsyncSession
    ) -> None:
        """Evaluate a script's condition and execute the action if true."""
        content = json.loads(script.content)
        condition = content.get("condition", {})
        action = content.get("action", {})

        # Evaluate condition
        scripts_conditions_evaluated_total.inc()
        condition_met = self._evaluate_condition(condition, telemetry_data)

        if condition_met:
            logger.info(
                "Script condition met, executing action",
                extra={
                    "script_id": script.script_id,
                    "device_id": action.get("device_id"),
                    "command": action.get("command"),
                },
            )

            # Execute action via HTTP
            success = await self._http_client.execute_action(
                device_type=action.get("device_type", ""),
                device_id=action.get("device_id", ""),
                command=action.get("command", ""),
                params=action.get("params", {}),
                user_id=script.user_id,
            )

            # Log execution
            log_entry = ScriptExecutionLog(
                id=_uuid.uuid4(),
                script_id=script.script_id,
                user_id=script.user_id,
                house_id=script.house_id,
                device_id=action.get("device_id"),
                action=action.get("command", "unknown"),
                status="success" if success else "failed",
                executed_at=datetime.now(timezone.utc),
            )

            repo = ScriptsRepositoryImpl(session)
            try:
                await repo.save_execution_log(log_entry)
                await session.commit()
            except Exception as exc:
                logger.error(
                    "Failed to save execution log",
                    extra={"error": str(exc)},
                )
                scripts_errors_total.labels(type="repository").inc()
                try:
                    await session.rollback()
                except Exception:
                    pass

            scripts_executed_total.labels(
                status="success" if success else "failed"
            ).inc()

    def _evaluate_condition(
        self, condition: dict, telemetry_data: dict
    ) -> bool:
        """Evaluate a script condition against telemetry data.

        Compares the field value from the condition with the actual value
        from the telemetry payload using the specified operator.
        """
        field = condition.get("field", "")
        operator = condition.get("operator", "equals")
        expected_value = condition.get("value")

        actual_value = telemetry_data.get(field)

        if operator == "equals":
            return actual_value == expected_value
        elif operator == "not_equals":
            return actual_value != expected_value
        elif operator == "greater_than":
            if actual_value is None or expected_value is None:
                return False
            try:
                return float(actual_value) > float(expected_value)
            except (ValueError, TypeError):
                return False
        elif operator == "less_than":
            if actual_value is None or expected_value is None:
                return False
            try:
                return float(actual_value) < float(expected_value)
            except (ValueError, TypeError):
                return False
        else:
            logger.warning("Unknown operator", extra={"operator": operator})
            return False

    def _subject_to_device_type(self, subject: str) -> str:
        """Extract device type from NATS subject.

        telemetry.lights → light
        telemetry.gates → gate
        telemetry.cameras → camera
        telemetry.temperature → temperature
        telemetry.custom_devices → custom
        """
        parts = subject.split(".")
        if len(parts) >= 2:
            device_part = parts[1].rstrip("s")  # lights → light
            # Handle special cases
            if device_part == "gate":
                return "gate"
            if device_part == "camera":
                return "camera"
            return device_part
        return "unknown"
