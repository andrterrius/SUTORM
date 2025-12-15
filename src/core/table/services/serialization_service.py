import json
from typing import Dict, Any

class TableSerializer:
    """Сериализация и десериализация таблицы"""

    @staticmethod
    def to_dict(table: 'Table') -> Dict[str, Any]:
        """Сериализует таблицу в словарь"""
        return {
            'name': table.name,
            'model_class': table.model_class.__name__,
            'model_class_path': table.model_class.__module__ + '.' + table.model_class.__name__,
            'models': [model.to_dict() for model in table.models],
            'autoincrement': table.autoincrement.to_dict(),
        }

    @staticmethod
    def from_dict(table: 'Table', data: Dict[str, Any], change_name: bool = True) -> None:
        """Загружает таблицу из словаря"""
        if change_name:
            table.name = data['name']

        # Загружаем модели
        table.models.clear()
        for model_data in data['models']:
            model = table.model_class.from_dict(model_data)
            table.models.add(model)

        # Восстанавливаем автоинкремент
        table.autoincrement.from_dict(data['autoincrement'])

    @staticmethod
    def export_to_json(table: 'Table', filename: str) -> bool:
        """Экспортирует таблицу в JSON файл"""
        data = TableSerializer.to_dict(table)
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True