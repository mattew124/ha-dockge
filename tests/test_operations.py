"""Tests for the one-operation-per-stack guard."""
import pytest
from homeassistant.exceptions import HomeAssistantError

from custom_components.dockge.operations import UPDATE_TIMEOUT, stack_operation


class FakeCoordinator:
    def __init__(self):
        self.busy = set()

    def is_stack_busy(self, endpoint, name):
        return (endpoint, name) in self.busy

    def mark_busy(self, endpoint, name):
        self.busy.add((endpoint, name))

    def mark_done(self, endpoint, name):
        self.busy.discard((endpoint, name))


def test_marks_busy_then_done():
    c = FakeCoordinator()
    with stack_operation(c, [("", "loki")]):
        assert c.busy == {("", "loki")}
    assert c.busy == set()


def test_second_operation_is_refused_and_leaves_first_busy():
    c = FakeCoordinator()
    with stack_operation(c, [("", "loki")]):
        with pytest.raises(HomeAssistantError, match="loki"):
            with stack_operation(c, [("", "loki")]):
                pytest.fail("must not run")
        assert c.busy == {("", "loki")}


def test_update_all_refused_without_marking_anything_new():
    c = FakeCoordinator()
    with stack_operation(c, [("", "arr")]):
        with pytest.raises(HomeAssistantError):
            with stack_operation(c, [("", "loki"), ("", "arr")]):
                pytest.fail("must not run")
        assert c.busy == {("", "arr")}


def test_failure_clears_busy():
    c = FakeCoordinator()
    with pytest.raises(RuntimeError):
        with stack_operation(c, [("", "loki")]):
            raise RuntimeError
    assert c.busy == set()


def test_update_timeout_covers_a_slow_image_pull():
    assert UPDATE_TIMEOUT >= 1800
