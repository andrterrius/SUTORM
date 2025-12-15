import importlib
import inspect
from typing import Dict, Type, List, Optional
from src.core.models.base import BaseModel


class ModelDiscovery:
    """Класс для автоматического обнаружения моделей"""

    @staticmethod
    def discover_models(module_path: str = None) -> Dict[str, Type[BaseModel]]:
        """
        Автоматически находит все классы моделей в указанном модуле
        """

        if not module_path:
            module_path = f"{__package__}.models"

        try:
            # Импортируем модуль
            module = importlib.import_module(module_path)

            # Ищем все классы, которые являются подклассами BaseModel и не абстрактные
            models = {}
            for name, obj in inspect.getmembers(module, inspect.isclass):
                if (issubclass(obj, BaseModel) and
                        obj != BaseModel):
                    models[name] = obj

            return models

        except ImportError as e:
            raise ImportError(f"Не удалось импортировать модели из модуля {module_path}: {e}")

    @staticmethod
    def find_model_by_name(class_name: str, search_paths: List[str] = None) -> Optional[Type[BaseModel]]:
        """
        Находит конкретный класс модели по имени
        """

        if not search_paths:
            search_paths = [f"{__package__}.models"]

        for module_path in search_paths:
            try:
                models = ModelDiscovery.discover_models(module_path)
                if class_name in models:
                    return models[class_name]
            except ImportError:
                continue

        return None