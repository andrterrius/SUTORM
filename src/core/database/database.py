import json
import time
from pathlib import Path

from typing import Dict, Type, Optional, Any, Tuple, Iterable
from src.core.models.base import BaseModel
from src.core.table.table import Table
from src.core.models.model_discovery import ModelDiscovery

from src.core.database.services import DatabaseSerializer, DatabaseMerger, ModelManager

class DataBase:
    def __init__(self, name: str, from_json_file: str = None, auto_discover_models: bool = True):
        self.name = name
        self.filename = from_json_file
        self._tables: Dict[str, Table] = {}
        self._table_names: Dict[str, str] = {}
        self._model_classes: Dict[str, Type[BaseModel]] = {}

        self._model_manager = ModelManager(auto_discover_models)
        self._serializer = DatabaseSerializer()
        self._merger = DatabaseMerger(self)

        if auto_discover_models:
            self._discovered_models = ModelDiscovery.discover_models()
        else:
            self._discovered_models = {}

        if from_json_file:
            self.import_from_json(from_json_file)

    def create_table(self, name: str, model_class: Type[BaseModel] = None, from_json_file: str = None) -> Table:
        """Создает новую таблицу"""

        if from_json_file:
            with open(from_json_file, 'r', encoding='utf-8') as f:
                loaded_data = json.load(f)
            if not model_class:
                model_class = self._model_manager.discovered_models.get(loaded_data["model_class"])
            if not name:
                name = Path(from_json_file).stem
            if name in self._table_names:
                # пробуем взять имя из файла
                name = loaded_data['name']

        if not name:
            raise ValueError(f"Название таблицы не может быть пустым")

        if name in self._table_names:
            # в случае совпадения названий добавляем временную метку
            name = f"{name}_{int(time.time())}"

        if not model_class:
            raise ValueError(f"Класс модели таблицы не найден")


        table = Table(name, model_class)
        self._tables[name] = table
        self._model_classes[model_class.__name__] = model_class

        if from_json_file:
            table.from_dict(loaded_data, change_name=False)

        # Создаем атрибут для доступа к таблице через точку
        attr_name = self._get_attribute_name(name)
        setattr(self, attr_name, table)
        self._table_names[attr_name] = name

        return table

    def _get_attribute_name(self, table_name: str) -> str:
        """Преобразует имя таблицы в имя атрибута"""
        # Убираем возможные префиксы/суффиксы, оставляем только буквы и цифры
        attr_name = ''.join(c for c in table_name if c.isalnum())
        return attr_name[0].lower() + attr_name[1:] if attr_name else table_name

    def get_table(self, name: str) -> Optional[Table]:
        """Получает таблицу по имени"""
        return self._tables.get(name)

    def drop_table(self, name: str) -> bool:
        """Удаляет таблицу"""
        if name in self._tables:
            # Удаляем атрибут доступа
            attr_name = self._get_attribute_name(name)
            if hasattr(self, attr_name):
                delattr(self, attr_name)
            if attr_name in self._table_names:
                del self._table_names[attr_name]

            del self._tables[name]
            return True
        return False

    def to_dict(self) -> Dict[str, Any]:
        """Сериализует всю базу данных в словарь"""
        return self._serializer.to_dict(self)

    def export_to_json(self, filename: str) -> bool:
        """Экспортирует всю базу данных в JSON файл"""
        return self._serializer.export_to_json(self, filename)

    def import_from_json(self, filename: str, model_classes: Dict[str, Type[BaseModel]] = None,
                         auto_discover: bool = True) -> None:
        """Импортирует базу данных из JSON файла с автоматическим поиском моделей"""
        self._serializer.import_from_json(self, filename, model_classes, auto_discover)

    def from_dict(self, data: Dict[str, Any], model_classes: Dict[str, Type[BaseModel]] = None,
                  auto_discover: bool = True) -> None:
        """
        Загружает базу данных из словаря с автоматическим поиском моделей
        """
        self._serializer.from_dict(self, data, model_classes, auto_discover)

    def merge_tables(self, target_table: str, source_table: str,
                     conflict_resolution: str = 'rename') -> Table:
        """Объединяет две таблицы в текущей базе данных"""
        return self._merger.merge_tables(target_table, source_table, conflict_resolution)

    def get_table_names(self) -> list:
        """Возвращает список имен таблиц"""
        return list(self._tables.keys())

    def items(self) -> Iterable[Tuple[str, Table]]:
        """Возвращает итератор по (имя_таблицы, таблица)"""
        return self._tables.items()

    def values(self) -> Iterable[Tuple[Table]]:
        """Возвращает итератор по таблицам"""
        return self._tables.values()

    def keys(self) -> Iterable[Tuple[str]]:
        """Возвращает итератор по именам таблиц"""
        return self._tables.keys()

    @property
    def discovered_models(self) -> Dict[str, Type[BaseModel]]:
        return self._model_manager.discovered_models

    def __getitem__(self, name: str) -> Table:
        """Позволяет обращаться к таблицам через db['table_name']"""
        if name not in self._tables:
            raise ValueError(f"Таблица '{name}' не найдена")
        return self._tables[name]

    def __setitem__(self, name: str, table: Table) -> None:
        """Позволяет устанавливать таблицы через db['table_name'] = table"""
        if name in self._tables:
            raise ValueError(f"Таблица '{name}' уже существует")

        self._tables[name] = table
        # Также создаем атрибут для доступа через точку
        attr_name = self._get_attribute_name(name)
        setattr(self, attr_name, table)
        self._table_names[attr_name] = name

    def __delitem__(self, name: str) -> None:
        """Позволяет удалять таблицы через del db['table_name']"""
        self.drop_table(name)

    def __contains__(self, name: str) -> bool:
        """Проверяет существование таблицы"""
        return name in self._tables

    def __getattr__(self, name: str) -> Any:
        """Обработка доступа к несуществующим атрибутам"""
        # Если атрибут не найден, проверяем, не является ли он именем таблицы
        if name in self._table_names:
            return self._tables[self._table_names[name]]
        raise AttributeError(f"'{self.__class__.__name__}' объект не имеет атрибута '{name}'")

    def __dir__(self):
        """Добавляем имена таблиц в автодополнение"""
        default_attrs = super().__dir__()
        table_attrs = list(self._table_names.keys())
        return default_attrs + table_attrs

    def __repr__(self) -> str:
        tables_info = []
        for name, table in self._tables.items():
            tables_info.append(f"{name}({len(table)} rows)")

        tables_str = ", ".join(tables_info)
        return f"Database(name='{self.name}', tables=[{tables_str}])"

    def __len__(self) -> int:
        """Возвращает количество таблиц в базе данных"""
        return len(self._tables)
