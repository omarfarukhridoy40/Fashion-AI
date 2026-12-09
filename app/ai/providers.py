"""
AI-0: the provider interface and adapters.

An adapter turns (task, inputs) into a ProviderResult. Only the fake adapter
exists; real ones (anthropic, openai, gemini, openai_compatible) are added
later, use core.outbound for HTTP, and read their key from the environment
variable the task names. Building an adapter never needs a key.
"""

from dataclasses import dataclass
from decimal import Decimal


@dataclass
class ProviderResult:
    output: object
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: Decimal = Decimal("0")


class ProviderUnavailable(Exception):
    """No adapter for this provider (not built), or it is misconfigured."""


class AIProvider:
    name = ""
    paid = True

    def run(self, task, inputs):
        raise NotImplementedError


def _fake_face_read(inputs):
    # A schema-valid, uneventful read: nothing visible, middling confidence.
    keys = ("acne_band", "dark_spots", "shine", "redness", "under_eye")
    return {key: {"value": "none", "confidence": 0.5} for key in keys}


class FakeProvider(AIProvider):
    """Deterministic answers per task, no network. Tests swap handlers in `handlers`."""

    name = "fake"
    paid = False
    handlers = {"face_read": _fake_face_read}

    def run(self, task, inputs):
        handler = self.handlers.get(task.key)
        if handler is None:
            raise ProviderUnavailable(f"The fake provider has no answer for {task.key}.")
        return ProviderResult(output=handler(inputs), input_tokens=0, output_tokens=0)


ADAPTERS = {"fake": FakeProvider}


def get_provider(name):
    try:
        return ADAPTERS[name]()
    except KeyError:
        raise ProviderUnavailable(f"No adapter for provider {name!r} yet.")
