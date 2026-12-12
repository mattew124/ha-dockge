"""One operation at a time per stack."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

from homeassistant.exceptions import HomeAssistantError

# An update pulls images before Dockge answers, so it can take many minutes.
# Giving up early does not stop Dockge, and a retry then collides with it.
UPDATE_TIMEOUT = 1800


@contextmanager
def stack_operation(coordinator, stacks: list[tuple[str, str]]) -> Iterator[None]:
    """Mark (endpoint, name) stacks busy; refuse if any of them already is."""
    busy = [name for endpoint, name in stacks if coordinator.is_stack_busy(endpoint, name)]
    if busy:
        raise HomeAssistantError(
            f"Dockge is still working on {', '.join(busy)}. Wait for it to finish."
        )
    for endpoint, name in stacks:
        coordinator.mark_busy(endpoint, name)
    try:
        yield
    finally:
        for endpoint, name in stacks:
            coordinator.mark_done(endpoint, name)
