import json
from pathlib import Path
from typing import Dict, Type, Any
from src.core.models.base import BaseModel
from src.core.models.model_discovery import ModelDiscovery


class DatabaseSerializer:
    """Сериализация и десериализация базы данных"""

    @staticmethod
    def to_dict(db: "DataBase") -> Dict[str, Any]:
        """Сериализует всю базу данных в словарь"""
        return {
            'name': db.name,
            'table': {name: table.to_dict() for name, table in db.items()},
            'model_classes': {name: cls.__module__ + '.' + cls.__name__
                              for name, cls in db.discovered_models.items()}
        }

    @staticmethod
    def export_to_json(db: "DataBase", filename: str) -> bool:
        """Экспортирует всю базу данных в JSON файл"""
        try:
            data = db.to_dict()
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            raise e

    @staticmethod
    def import_from_json(db: "DataBase", filename: str,
                         model_classes: Dict[str, Type[BaseModel]] = None,
                         auto_discover: bool = True) -> None:
        """Импортирует базу данных из JSON файла"""
        if not Path(filename).exists():
            raise FileNotFoundError(f"File {filename} not found")

        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        DatabaseSerializer.from_dict(db, data, model_classes, auto_discover)

    @staticmethod
    def from_dict(db: "DataBase", data: Dict[str, Any],
                  model_classes: Dict[str, Type[BaseModel]] = None,
                  auto_discover: bool = True) -> None:
        """Загружает базу данных из словаря"""
        # Очищаем текущие данные
        for table_name in list(db.keys()):
            db.drop_table(table_name)

        # Объединяем предоставленные классы моделей с автоматически найденными
        all_model_classes = {}
        if model_classes:
            all_model_classes.update(model_classes)
        if auto_discover:
            all_model_classes.update(db.discovered_models)

        # Загружаем таблицы
        for table_name, table_data in data['table'].items():
            model_class_name = table_data['model_class']

            # Ищем класс модели
            model_class = all_model_classes.get(model_class_name)
            if not model_class and auto_discover:
                model_class = ModelDiscovery.find_model_by_name(model_class_name)

            if model_class is None:
                raise ValueError(f"Модель класса {model_class_name} не найдена")

            # Создаем таблицу и загружаем данные
            table = db.create_table(table_name, model_class)
            table.from_dict(table_data)