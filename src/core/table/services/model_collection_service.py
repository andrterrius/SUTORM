from typing import Type, Any, Optional, List, Iterator, Callable, Dict
from src.core.models.base import BaseModel

from src.core.query.q import Q

class ModelCollection:
    """Управление коллекцией моделей и выполнение запросов"""

    def __init__(self, model_class: Type[BaseModel]):
        self.model_class = model_class
        self._models: List[BaseModel] = []

    def add(self, model: BaseModel) -> None:
        """Добавляет модель в коллекцию"""
        self._models.append(model)

    def remove(self, model: BaseModel) -> None:
        """Удаляет модель из коллекции"""
        self._models.remove(model)

    def clear(self) -> None:
        """Очищает коллекцию"""
        self._models.clear()

    def find_by_id(self, model_id: Any) -> Optional[BaseModel]:
        """Находит модель по ID"""
        for model in self._models:
            if model.get_primary_key_value() == model_id:
                return model
        return None

    def execute_query(self, query: Q) -> List[BaseModel]:
        """Выполняет запрос Q"""
        results = []
        for model in self._models:
            model_data = model.to_dict()
            if query.evaluate(model_data):
                results.append(model)
        return results

    def search_all(self, search_str: str, case_sensitive: bool = False) -> List[BaseModel]:
        """Ищет вхождение строки по всем значениям"""
        if not search_str:
            return []

        if not case_sensitive:
            search_str = search_str.lower()

        results = []
        for model in self._models:
            if self._model_contains_string(model, search_str, case_sensitive):
                results.append(model)
        return results

    def _model_contains_string(self, model: BaseModel, search_str: str,
                               case_sensitive: bool) -> bool:
        """Проверяет, содержит ли модель строку"""
        for field_name in model.fields:
            try:
                field_value = model.get_field_value(field_name)
                if field_value is None:
                    continue

                str_value = str(field_value)
                if not case_sensitive:
                    str_value = str_value.lower()

                if search_str in str_value:
                    return True
            except Exception:
                continue
        return False

    def update_where(self, predicate: Callable[[BaseModel], bool],
                     updates: Dict[str, Any]) -> int:
        """Обновляет модели по предикату"""
        updated_count = 0
        for model in self._models:
            if predicate(model):
                for field, value in updates.items():
                    if field in model.get_updatable_fields():
                        model.set_field_value(field, value)
                updated_count += 1
        return updated_count

    def delete_where(self, predicate: Callable[[BaseModel], bool]) -> int:
        """Удаляет модели по предикату"""
        initial_count = len(self._models)
        self._models = [m for m in self._models if not predicate(m)]
        return initial_count - len(self._models)

    def __iter__(self) -> Iterator[BaseModel]:
        return iter(self._models)

    def __len__(self) -> int:
        return len(self._models)