from typing import Dict, List, Any
from src.core.models.base import BaseModel

class AutoIncrementManager:
    """Управление автоинкрементными значениями"""

    def __init__(self):
        self._counter = 0
        self._initialized = False

    def initialize_from_models(self, models: List[BaseModel]) -> None:
        """Инициализирует счетчик на основе максимального ID в моделях"""
        if self._initialized:
            return

        max_id = 0
        for model in models:
            pk_value = model.get_primary_key_value()
            if pk_value is not None:
                try:
                    max_id = max(max_id, int(pk_value))
                except (ValueError, TypeError):
                    continue

        self._counter = max_id
        self._initialized = True

    def get_next(self) -> int:
        """Возвращает следующее значение"""
        self._counter += 1
        return self._counter

    @property
    def current(self) -> int:
        return self._counter

    def reset(self) -> None:
        self._counter = 0
        self._initialized = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            'counter': self._counter,
            'initialized': self._initialized
        }

    def from_dict(self, data: Dict[str, Any]) -> None:
        self._counter = data['counter']
        self._initialized = data['initialized']