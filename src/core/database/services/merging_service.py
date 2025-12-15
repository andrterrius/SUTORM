from src.core.table.table import Table


class DatabaseMerger:
    """Операции над базой данных"""

    def __init__(self, db: "DataBase"):
        self.db = db

    def merge_tables(self, target_table: str, source_table: str,
                     conflict_resolution: str = 'rename') -> Table:
        """Объединяет две таблицы в текущей базе данных"""

        target = self.db.get_table(target_table)
        source = self.db.get_table(source_table)

        if not target:
            raise ValueError(f"Целевая таблица '{target_table}' не найдена")
        if not source:
            raise ValueError(f"Исходная таблица '{source_table}' не найдена")

        return target.merge(source, conflict_resolution)
