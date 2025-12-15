from typing import Any, Optional
from src.core.cells.base import BaseCell


class IntegerCell(BaseCell):
    STR_TYPE = "integer"

    def _transform(self, value: Any) -> Any:
        return int(value) if value is not None and value != "" else None

    def _validate(self, value: Any) -> None:
        if not value:
            if not self.nullable:
                raise ValueError(f"{self.STR_TYPE} не может быть None")
            return

        if value is None:
            pass
        elif isinstance(value, int):
            pass
        elif isinstance(value, str):
            try:
                int(value)
            except ValueError:
                raise TypeError(f"Ожидается int или строка-число, получен {type(value)}: {repr(value)}")
        else:
            raise TypeError(f"Ожидается int или str с числом, получен {type(value)}")

class DoubleCell(BaseCell):
    STR_TYPE = "double"

    def _transform(self, value: Any) -> Any:
        return float(value) if value is not None and value != "" else None

    def _validate(self, value: Any) -> None:
        if not value:
            if not self.nullable:
                raise ValueError("DoubleCell не может быть None")
            return
        if value is None:
            return

        if isinstance(value, (int, float)):
            return

        if isinstance(value, str):
            try:
                float(value)
                return
            except ValueError:
                raise TypeError(f"Ожидается число (int/float) или строка-число, получена строка: {repr(value)}")

        raise TypeError(f"Ожидается число (int/float) или строка-число, получен {type(value).__name__}: {repr(value)}")

class StringCell(BaseCell):
    STR_TYPE = "string"

    def __init__(self, value: str = None, max_length: int = 255, **kwargs):
        self._max_length = max_length
        super().__init__(value, **kwargs)

    def _transform(self, value: Any) -> Optional[str]:
        return str(value) if value is not None and value != "" else None

    def _validate(self, value: Any) -> None:
        if not value:
            if not self.nullable:
                raise ValueError(f"StringCell не может быть NULL")
            return

        if value and len(str(value)) > self._max_length:
            raise ValueError(f"Строка превышает максимальную длину {self._max_length}")

    @property
    def max_length(self) -> int:
        return self._max_length