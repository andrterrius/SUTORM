from typing import Dict, Any, OrderedDict
from collections import OrderedDict
from abc import ABCMeta


class ModelMeta(ABCMeta):
    """Метакласс для автоматической регистрации полей моделей"""

    def __new__(cls, name: str, bases: tuple, attrs: Dict[str, Any]):
        new_class = super().__new__(cls, name, bases, attrs)

        if attrs.get('__abstract__', False):
            return new_class

        fields = OrderedDict()
        primary_key_field = None

        for attr_name, attr_value in attrs.items():
            if hasattr(attr_value, '__class__') and attr_value.__class__.__name__ == 'CellDescriptor':
                fields[attr_name] = attr_value

                if (hasattr(attr_value, 'cell_kwargs') and
                        attr_value.cell_kwargs.get('primary_key', False)):
                    if primary_key_field is not None:
                        raise ValueError(f"Model {name} has multiple primary keys")
                    primary_key_field = attr_name

        setattr(new_class, '_fields', fields)
        setattr(new_class, '_primary_key_field', primary_key_field)
        setattr(new_class, '_table_name', attrs.get('__tablename__', name.lower()))

        return new_class