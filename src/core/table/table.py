from typing import Type, List, Dict, Any, Optional, Iterator
from src.core.models.base import BaseModel
from src.core.query.q import Q
from src.core.query.expressions import FieldExpr

from src.core.table.services import ModelCollection, AutoIncrementManager, TableSerializer, TableMerger

class Table:
    def __init__(self, name: str, model_class: Type[BaseModel]):
        self.name = name
        self.model_class = model_class

        # Композиция вместо наследования
        self._models = ModelCollection(model_class)
        self._autoincrement = AutoIncrementManager()
        self._serializer = TableSerializer()
        self._merger = TableMerger(self)

        # Создаем атрибуты полей для удобного доступа
        self._create_field_attributes()

    @property
    def models(self):
        return self._models

    @property
    def autoincrement(self):
        return self._autoincrement

    @property
    def serializer(self):
        return self._serializer

    @property
    def merger(self):
        return self._merger

    def _create_field_attributes(self):
        """Создает атрибуты полей для использования в запросах"""
        for field_name in self.model_class.get_columns():
            field_expr = FieldExpr(field_name)
            setattr(self, field_name, field_expr)

    def _get_primary_key_field_name(self) -> Optional[str]:
        return getattr(self.model_class, '_primary_key_field', None)

    # Делегирование методов коллекции моделей
    def insert(self, **kwargs) -> BaseModel:
        """Вставляет новую модель в таблицу"""
        if not self._autoincrement._initialized:
            self._autoincrement.initialize_from_models(self._models._models)

        model = self.model_class(**kwargs)

        # Обработка автоинкремента
        pk_cell = model.get_primary_key()
        if (pk_cell and
                pk_cell.autoincrement and
                pk_cell.value is None and
                'id' not in kwargs):

            pk_field_name = self._get_primary_key_field_name()
            if pk_field_name:
                next_id = self._autoincrement.get_next()
                setattr(model, pk_field_name, next_id)

        self._models.add(model)
        return model

    def select(self, *expressions, **filters) -> List[BaseModel]:
        """Выбирает модели по выражениям и фильтрам"""
        query = Q(*expressions, **filters)
        return self._models.execute_query(query)

    def update(self, *expressions, **updates) -> int:
        """Обновляет модели по выражениям"""
        query = Q(*expressions)
        predicate = lambda model: query.evaluate(model.to_dict())
        return self._models.update_where(predicate, updates)

    def delete(self, *expressions, **filters) -> int:
        """Удаляет модели по выражениям"""
        query = Q(*expressions, **filters)
        predicate = lambda model: query.evaluate(model.to_dict())
        return self._models.delete_where(predicate)

    def search_all(self, search_str: str, case_sensitive: bool = False) -> List[BaseModel]:
        """Ищет вхождение строки по всем значениям таблицы"""
        return self._models.search_all(search_str, case_sensitive)

    def get_by_id(self, model_id: int) -> Optional[BaseModel]:
        return self._models.find_by_id(model_id)

    def drop(self) -> bool:
        self._models.clear()
        self._autoincrement.reset()
        return True

    # Делегирование методов сериализации
    def to_dict(self) -> Dict[str, Any]:
        return self._serializer.to_dict(self)

    def from_dict(self, data: Dict[str, Any], change_name: bool = True) -> None:
        self._serializer.from_dict(self, data, change_name)

    def export_to_json(self, filename: str) -> bool:
        return self._serializer.export_to_json(self, filename)

    # Делегирование методов слияния
    def merge(self, other: 'Table', conflict_resolution: str = 'rename') -> 'Table':
        return self._merger.merge(other, conflict_resolution)

    # Делегирование методов итерации
    def __iter__(self) -> Iterator[BaseModel]:
        return iter(self._models)

    def __len__(self) -> int:
        return len(self._models)

    def __repr__(self) -> str:
        return f"Table(name='{self.name}', models={len(self._models)})"