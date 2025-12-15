from abc import ABC
from typing import Any, Optional, Dict, List
from src.core.models.meta import ModelMeta
from src.core.cells.base import BaseCell


class BaseModel(ABC, metaclass=ModelMeta):
    __abstract__ = True
    __tablename__ = None

    def __init__(self, **kwargs):
        self._initialize_fields()
        self._set_initial_values(kwargs)

    @classmethod
    def get_columns(cls):
        return cls._fields

    @classmethod
    def get_columns_with_description(cls, need_models=False) -> tuple[tuple[Any, Any], ...] | list[Any]:
        columns = []
        for key, value in cls._fields.items():
            cell_kwargs = value.cell_kwargs
            description = cell_kwargs.get('description')

            final_string = f"{key}"

            if description:
                final_string += f" ({description})"
            if cell_kwargs.get("primary_key"):
                final_string += f"\n<[PK] {value.cell_class.STR_TYPE}>"
            else:
                final_string += f"\n<{value.cell_class.STR_TYPE}>"
            columns.append(final_string)

        if need_models:
            return tuple(zip(columns, cls._fields.items()))

        return columns

    def _initialize_fields(self):
        """Инициализирует поля на основе метаданных класса"""
        for field_name in self._fields.keys():
            # Активируем дескриптор, создавая ячейку в экземпляре
            getattr(self, field_name)

    def _set_initial_values(self, initial_values: Dict[str, Any]):
        """Устанавливает начальные значения"""
        for key, value in initial_values.items():
            if hasattr(self, key):
                setattr(self, key, value)

    @property
    def table_name(self) -> str:
        """Возвращает имя таблицы"""
        return self._table_name

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaseModel':
        """Создает модель из словаря (для импорта)"""
        return cls(**data)

    def to_dict(self) -> Dict[str, Any]:
        data = {}
        for field_name, cell in self.get_all_cells().items():
            data[field_name] = cell.value
        return data

    def get_primary_key(self) -> Optional[BaseCell]:
        """Возвращает ячейку с первичным ключом"""
        if self._primary_key_field:
            attr_name = f"_{self._primary_key_field}"
            if hasattr(self, attr_name):
                return getattr(self, attr_name)
        return None

    def get_primary_key_value(self) -> Optional[Any]:
        """Возвращает значение первичного ключа"""
        pk_cell = self.get_primary_key()
        return pk_cell.value if pk_cell else None

    def get_all_cells(self) -> Dict[str, BaseCell]:
        """Возвращает все ячейки строки"""
        cells = {}
        for field_name in self._fields.keys():
            attr_name = f"_{field_name}"
            if hasattr(self, attr_name):
                cell = getattr(self, attr_name)
                if isinstance(cell, BaseCell):
                    cells[field_name] = cell
        return cells

    def get_field_value(self, field_name: str) -> Any:
        """Безопасное получение значения поля"""
        if hasattr(self, field_name):
            return getattr(self, field_name)
        raise AttributeError(f"Поле '{field_name}' не найдено в  {self.__class__.__name__}")

    def set_field_value(self, field_name: str, value: Any) -> None:
        """Безопасная установка значения поля"""
        if hasattr(self, field_name):
            # Проверяем, не пытаемся ли изменить первичный ключ
            if field_name == self._primary_key_field:
                raise ValueError("Невозможно изменять значение первичного ключа")

            setattr(self, field_name, value)
        else:
            raise AttributeError(f"Поле '{field_name}' не найдено в  {self.__class__.__name__}")

    def get_updatable_fields(self) -> List[str]:
        """Возвращает список полей, которые можно обновлять"""
        return [name for name in self._fields.keys() if name != self._primary_key_field]

    def update_fields(self, **kwargs) -> None:
        """Безопасное обновление нескольких полей"""
        for field_name, value in kwargs.items():
            self.set_field_value(field_name, value)

    def validate(self) -> bool:
        """Проверяет валидность всех ячеек строки"""
        try:
            for cell in self.get_all_cells().values():
                if cell.value is None and not cell.nullable:
                    return False
            return True
        except (ValueError, TypeError):
            return False

    def get_field_info(self) -> Dict[str, Dict[str, Any]]:
        """Возвращает информацию о всех полях"""
        info = {}
        for field_name, cell in self.get_all_cells().items():
            info[field_name] = {
                'value': cell.value,
                'type': cell.__class__.__name__,
                'primary_key': cell.primary_key,
                'nullable': cell.nullable,
                'autoincrement': cell.autoincrement,
                'unique': cell.unique
            }
        return info

    @property
    def fields(self):
        return self._fields

    def __str__(self) -> str:
        pk_value = self.get_primary_key_value()
        if pk_value is not None:
            return f"{self.__class__.__name__}(id={pk_value})"
        return f"{self.__class__.__name__}"

    def __repr__(self) -> str:
        fields_repr = []
        for field_name in self._fields.keys():
            value = getattr(self, field_name)
            fields_repr.append(f"{field_name}={repr(value)}")
        return f"{self.__class__.__name__}({', '.join(fields_repr)})"