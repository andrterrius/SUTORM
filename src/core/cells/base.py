from typing import Optional, Any
from abc import ABC, abstractmethod
from src.core.descriptors.cell_descriptor import CellDescriptor

class BaseCell(ABC):
    def __init__(self, value: Any = None, nullable: bool = True,
                 primary_key: bool = False, autoincrement: bool = False,
                 unique: bool = False, default: Any = None, description: str = ""):
        self._value = None
        self._nullable = nullable
        self._primary_key = primary_key
        self._autoincrement = autoincrement
        self._unique = unique
        self._default = default
        self._description = description

        if value is not None:
            self.value = value
        elif default is not None:
            self.value = default
        else:
            self._value = None

    @property
    def value(self) -> Optional[Any]:
        return self._value

    @value.setter
    def value(self, new_value: Any) -> None:
        self._validate(new_value)
        self._value = self._transform(new_value)

    @property
    def primary_key(self) -> bool:
        return self._primary_key

    @property
    def nullable(self) -> bool:
        return self._nullable

    @property
    def autoincrement(self) -> bool:
        return self._autoincrement

    @property
    def unique(self) -> bool:
        return self._unique

    @property
    def default(self) -> Any:
        return self._default

    @property
    def description(self) -> str:
        return self._description

    @abstractmethod
    def _validate(self, value: Any) -> None:
        pass

    @abstractmethod
    def _transform(self, value: Any) -> Any:
        pass


    @classmethod
    def Field(cls, **kwargs):
        return CellDescriptor(cell_class=cls, **kwargs)

    def __str__(self) -> str:
        return str(self.value) if self.value is not None else "NULL"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.value})"