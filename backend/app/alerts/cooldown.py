"""Per-rule alert cooldown to prevent flapping."""
from __future__ import annotations

import time


class CooldownTracker:
    def __init__(self, default_seconds: float = 60.0) -> None:
        self._last_fired: dict[str, float] = {}
        self._default = default_seconds

    def is_ready(self, rule_name: str, cooldown_override: float | None = None) -> bool:
        cooldown = cooldown_override if cooldown_override is not None else self._default
        last = self._last_fired.get(rule_name, 0.0)
        return (time.monotonic() - last) >= cooldown

    def mark_fired(self, rule_name: str) -> None:
        self._last_fired[rule_name] = time.monotonic()

    def reset(self, rule_name: str) -> None:
        self._last_fired.pop(rule_name, None)
