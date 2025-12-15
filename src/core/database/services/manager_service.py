from typing import Dict, Type
from src.core.models.base import BaseModel
from src.core.models.model_discovery import ModelDiscovery


class ModelManager:
    """Управление моделями в базе данных"""

    def __init__(self, auto_discover: bool = True):
        self.model_discovery = ModelDiscovery()
        self._discovered_models: Dict[str, Type[BaseModel]] = {}

        if auto_discover:
            self.auto_discover_models()

    def auto_discover_models(self) -> None:
        """Автоматически находит и регистрирует все модели в пакете"""
        self._discovered_models.update(self.model_discovery.discover_models())

    def get_discovered_models(self) -> Dict[str, str]:
        """Возвращает список обнаруженных моделей"""
        return {name: cls.__name__ for name, cls in self._discovered_models.items()}

    def find_model_by_name(self, class_name: str) -> Type[BaseModel]:
        """Находит модель по имени класса"""
        if class_name in self._discovered_models:
            return self._discovered_models[class_name]

        model = self.model_discovery.find_model_by_name(class_name)
        if model:
            self._discovered_models[class_name] = model
        return model

    @property
    def discovered_models(self) -> Dict[str, Type[BaseModel]]:
        return self._discovered_models