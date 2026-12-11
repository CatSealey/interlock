"""Generic HTTP webhook sender with exponential backoff and a dead-letter log.

No third-party HTTP client (``requests``/``httpx``) is used anywhere else in
this repository, so this module uses the standard-library ``urllib`` stack to
stay dependency-free, matching NOTIFICATIONS.md 3.3's retry/DLQ requirement.
"""

import json
import logging
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass

logger = logging.getLogger(__name__)

#: NOTIFICATIONS.md 3.3: retry up to 5 attempts with exponential backoff.
MAX_DELIVERY_ATTEMPTS = 5
INITIAL_BACKOFF_SECONDS = 1.0
BACKOFF_MULTIPLIER = 2.0
REQUEST_TIMEOUT_SECONDS = 10.0

#: Sleep hook is injectable so tests never actually sleep through backoff.
SleepFn = Callable[[float], None]


@dataclass(frozen=True)
class WebhookDeliveryOutcome:
    """Outcome of a single webhook delivery attempt, used to build a DeliveryAttemptDTO."""
    success: bool
    attempt_number: int
    response_code: int | None
    error_message: str | None
    exhausted: bool


# A sender has one job (`send`); a second public method would only be padding.
class WebhookSender:  # pylint: disable=too-few-public-methods
    """Sends a JSON payload to a webhook endpoint with retry and backoff.

    Single Responsibility: perform (and retry) one outbound HTTP POST. Callers
    (``NotificationService``) own DLQ persistence of the final outcome.
    """

    def __init__(self, sleep_fn: SleepFn | None = None) -> None:
        """Initialize the component."""
        self._sleep = sleep_fn or time.sleep

    def send(self, endpoint_url: str, payload: dict) -> WebhookDeliveryOutcome:
        """POST ``payload`` to ``endpoint_url``, retrying with exponential backoff.

        Returns the outcome of the final attempt. Callers persist one
        DeliveryAttemptDTO per attempt via the returned attempt_number, and
        route to the dead-letter queue when ``exhausted`` is True.
        """
        backoff = INITIAL_BACKOFF_SECONDS
        last_code: int | None = None
        last_error: str | None = None

        for attempt_number in range(1, MAX_DELIVERY_ATTEMPTS + 1):
            success, code, error = self._post_once(endpoint_url, payload)
            if success:
                return WebhookDeliveryOutcome(
                    success=True,
                    attempt_number=attempt_number,
                    response_code=code,
                    error_message=None,
                    exhausted=False,
                )

            last_code, last_error = code, error
            is_rate_limited = code == 429
            if attempt_number < MAX_DELIVERY_ATTEMPTS:
                logger.warning(
                    "Webhook delivery attempt %d/%d to %s failed (code=%s): %s",
                    attempt_number, MAX_DELIVERY_ATTEMPTS, endpoint_url, code, error,
                )
                self._sleep(backoff)
                backoff *= BACKOFF_MULTIPLIER
                # ALERT_MONITORING.md 6.1: back off further on explicit 429s.
                if is_rate_limited:
                    backoff *= BACKOFF_MULTIPLIER

        return WebhookDeliveryOutcome(
            success=False,
            attempt_number=MAX_DELIVERY_ATTEMPTS,
            response_code=last_code,
            error_message=last_error,
            exhausted=True,
        )

    @staticmethod
    def _post_once(
        endpoint_url: str, payload: dict
    ) -> tuple[bool, int | None, str | None]:
        """Perform a single HTTP POST attempt, returning (success, code, error)."""
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            endpoint_url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(
                request, timeout=REQUEST_TIMEOUT_SECONDS
            ) as response:
                status = response.getcode()
                return 200 <= status < 300, status, None
        except urllib.error.HTTPError as err:
            return False, err.code, str(err)
        except urllib.error.URLError as err:
            return False, None, str(err.reason)
        except (TimeoutError, OSError, ValueError) as err:
            return False, None, str(err)
