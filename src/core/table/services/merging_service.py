from src.core.models.base import BaseModel

class TableMerger:
    """Слияние таблиц с разными стратегиями разрешения конфликтов"""

    def __init__(self, table: 'Table'):
        self.table = table

    def merge(self, other: 'Table', conflict_resolution: str = 'rename') -> 'Table':
        """Объединяет две таблицы"""
        if not self._is_compatible_with(other):
            raise ValueError(f"Таблица {other.name} не сопоставима {self.table.name}")

        original_counter = self.table.autoincrement.current

        for other_model in other:
            try:
                self._merge_model(other_model, conflict_resolution)
            except ValueError as e:
                if conflict_resolution == 'skip':
                    continue
                elif conflict_resolution == 'rename':
                    self._merge_with_rename(other_model)
                else:  # overwrite
                    self._merge_with_overwrite(other_model)

        if conflict_resolution != 'overwrite':
            # Обновляем счетчик автоинкремента
            self.table.autoincrement._counter = max(
                original_counter,
                self.table.autoincrement.current
            )

        return self.table

    def _is_compatible_with(self, other: 'Table') -> bool:
        """Проверяет совместимость таблиц"""
        if self.table.model_class != other.model_class:
            return False

        self_fields = set(self.table.model_class.get_columns().keys())
        other_fields = set(other.model_class.get_columns().keys())

        return self_fields == other_fields

    def _merge_model(self, other_model: BaseModel, conflict_resolution: str) -> None:
        """Объединяет одну модель"""
        other_pk = other_model.get_primary_key_value()

        if other_pk is None:
            self._add_model_copy(other_model)
            return

        existing_model = self.table.models.find_by_id(other_pk)

        if existing_model is None:
            self._add_model_copy(other_model)
        else:
            if conflict_resolution == 'skip':
                raise ValueError(f"Конфликт с айди ID {other_pk} - пропускаем")
            elif conflict_resolution == 'overwrite':
                self._overwrite_model(existing_model, other_model)
            else:
                self._add_model_copy(other_model, new_id=True)

    def _add_model_copy(self, model: BaseModel, new_id: bool = False) -> None:
        """Добавляет копию модели"""
        model_data = model.to_dict()

        if new_id:
            model_data.pop('id', None)

        new_model = self.table.model_class(**model_data)

        # Обработка автоинкремента
        if new_id or 'id' not in model_data:
            pk_field_name = self.table._get_primary_key_field_name()
            if pk_field_name and hasattr(new_model, f"_{pk_field_name}"):
                pk_cell = getattr(new_model, f"_{pk_field_name}")
                if pk_cell.autoincrement and pk_cell.value is None:
                    next_id = self.table.autoincrement.get_next()
                    setattr(new_model, pk_field_name, next_id)

        self.table.models.add(new_model)

    def _overwrite_model(self, existing_model: BaseModel, new_model: BaseModel) -> None:
        """Перезаписывает существующую модель"""
        for field_name in existing_model.get_updatable_fields():
            new_value = new_model.get_field_value(field_name)
            existing_model.set_field_value(field_name, new_value)

    def _merge_with_rename(self, model: BaseModel) -> None:
        """Добавляет модель с новым ID"""
        self._add_model_copy(model, new_id=True)