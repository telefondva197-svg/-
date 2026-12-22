from collections import defaultdict
from typing import Callable, Any


class EventBus:
    """Простая шина событий Observer."""

    def __init__(self):
        self._subs: dict[str, list[Callable[[Any], None]]] = defaultdict(list)

    def subscribe(self, event: str, callback: Callable[[Any], None]) -> None:
        if not callable(callback):
            raise TypeError("Подписчик должен быть вызываемым объектом")
        self._subs[event].append(callback)

    def emit(self, event: str, payload: Any = None) -> None:
        # Копия списка позволяет безопасно менять подписки во время обработки.
        for callback in list(self._subs.get(event, [])):
            callback(payload)
