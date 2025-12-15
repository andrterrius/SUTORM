# src/ui/managers/table_manager.py
from typing import Optional, Dict, Any, List
from PyQt5.QtWidgets import (QTableWidget, QListWidget, QStatusBar,
                             QMessageBox, QListWidgetItem, QMainWindow)
from PyQt5.QtCore import QObject, pyqtSignal


from src.core.database.database import DataBase
from src.ui.widgets.editable_table import EditableTableWidgetItem


class TableManager(QObject):
    table_selected = pyqtSignal(str)
    table_changed = pyqtSignal()
    pending_changes_changed = pyqtSignal(bool)

    def __init__(self, main_window: QMainWindow, table_widget: QTableWidget,
                 tables_list: QListWidget, status_bar: QStatusBar):
        super().__init__()
        self.main_window = main_window
        self.table_widget = table_widget
        self.tables_list = tables_list
        self.status_bar = status_bar

        self.current_table = None
        self.current_model_class = None
        self.pending_changes = {}

        self.is_search_active = False
        self.search_results = []
        self.search_query = ""

        self._setup_table_widget()

    def _setup_table_widget(self):
        """Настройка таблицы"""
        self.table_widget.setWordWrap(True)
        self.table_widget.resizeColumnsToContents()

    def update_tables_list(self):
        """Обновление списка таблиц"""
        self.tables_list.clear()
        for table_name in self.db.get_table_names():
            item = QListWidgetItem(table_name)
            self.tables_list.addItem(item)

    def load_table(self, table_name: str, search_query: str = None) -> bool:
        """Загрузка данных таблицы"""
        try:
            table = self.db.get_table(table_name)

            if search_query is not None:
                self.search_query = search_query
                self.is_search_active = bool(search_query.strip())
            elif not self.is_search_active:
                self.search_query = ""

                # Получаем данные
            if self.is_search_active and self.search_query:
                # Используем search_all для получения результатов
                self.search_results = table.search_all(self.search_query, case_sensitive=False)
                models = self.search_results
            else:
                # Показываем все данные
                models = list(table)
                self.search_results = []
                self.is_search_active = False

            self.current_table = table_name
            self.current_model_class = table.model_class


            # Получаем информацию о колонках
            columns = self.current_model_class.get_columns()
            columns_with_description = self.current_model_class.get_columns_with_description()
            # Настраиваем таблицу
            self.table_widget.setColumnCount(len(columns))
            self.table_widget.setRowCount(len(models))
            self.table_widget.setHorizontalHeaderLabels(columns_with_description)

            # Настраиваем ширину колонок
            header = self.table_widget.horizontalHeader()
            for i, column in enumerate(columns_with_description):
                header.resizeSection(i, len(column) * 5)

            # Заполняем данными
            for row, model in enumerate(models):
                for col, column_name in enumerate(columns):
                    value = str(getattr(model, column_name, ''))
                    item = EditableTableWidgetItem(value)
                    self.table_widget.setItem(row, col, item)

            # Очищаем ожидающие изменения
            self.pending_changes.clear()
            self.pending_changes_changed.emit(False)

            self.table_widget.cellChanged.connect(self._on_cell_changed)

            # Обновляем статус
            self.status_bar.showMessage(
                f"Таблица: {table_name} | Записей: {len(models)} | "
                f"Модель: {self.current_model_class.__name__}")

            # Сигнализируем о выборе таблицы
            self.table_selected.emit(table_name)
            return True

        except Exception as e:
            QMessageBox.warning(None, "Ошибка",
                                f"Не удалось загрузить таблицу {table_name}: {str(e)}")
            return False

    def _on_cell_changed(self, row: int, column: int):
        """Обработчик изменения ячейки"""
        if not self.current_table or not self.current_model_class:
            return

        # Получаем ID записи (первый столбец)
        record_id_item = self.table_widget.item(row, 0)
        if not record_id_item:
            return

        try:
            record_id = int(record_id_item.text())
            column_name = self.table_widget.horizontalHeaderItem(column).text().split()[0]
            new_value = self.table_widget.item(row, column).text()

            # Сохраняем изменение
            if record_id not in self.pending_changes:
                self.pending_changes[record_id] = {}
            self.pending_changes[record_id][column_name] = new_value

            # Сигнализируем об изменениях
            self.pending_changes_changed.emit(bool(self.pending_changes))

            # Обновляем статус
            self.status_bar.showMessage(
                f"Изменение записано: ID {record_id}, {column_name} = {new_value}")

        except Exception as e:
            print(f"Ошибка при обработке изменения ячейки: {e}")

    def save_table_changes(self) -> int:
        """Сохранение всех изменений в базе данных"""
        if not self.pending_changes:
            self.status_bar.showMessage("Нет изменений для сохранения")
            return 0

        try:
            table = self.db.get_table(self.current_table)
            saved_count = 0

            for record_id, changes in self.pending_changes.items():
                model = table.get_by_id(record_id)
                if model:
                    for field_name, new_value in changes.items():
                        if field_name != 'id':  # ID не изменяем
                            # Преобразуем значение
                            current_value = getattr(model, field_name)
                            if isinstance(current_value, int):
                                new_value = int(new_value)
                            elif isinstance(current_value, float):
                                new_value = float(new_value)

                            setattr(model, field_name, new_value)

                    saved_count += 1

            # Очищаем изменения
            self.pending_changes.clear()
            self.pending_changes_changed.emit(False)

            self.status_bar.showMessage(f"Успешно сохранено изменений: {saved_count}")
            return saved_count

        except Exception as e:
            QMessageBox.warning(None, "Ошибка",
                                f"Не удалось сохранить изменения: {str(e)}")
            return 0

    def search_table(self, search_text: str):
        """Поиск в таблице"""
        search_text = search_text.strip()

        if not self.current_table:
            QMessageBox.warning(self.main_window, "Ошибка", "Выберите таблицу для поиска")
            return

        # Если текст пустой и поиск был активен - отключаем поиск
        if not search_text and self.is_search_active:
            self.clear_search()
            return

        # Если текст не изменился - ничего не делаем
        if search_text == self.search_query:
            return

        # Выполняем поиск
        self.load_table(self.current_table, search_text)

    def clear_search(self):
        """Очищает результаты поиска"""
        self.is_search_active = False
        self.search_query = ""
        self.search_results = []

        if self.current_table:
            self.load_table(self.current_table)
            self.status_bar.showMessage(f"Поиск очищен. Таблица: {self.current_table}")

    def refresh_table(self):
        """Обновление текущей таблицы"""
        if self.current_table:
            self.load_table(self.current_table)

    def add_record(self, record_data: Dict[str, Any]) -> bool:
        """Добавление новой записи"""
        if not self.current_table:
            return False

        try:
            table = self.db.get_table(self.current_table)
            table.insert(**record_data)
            self.load_table(self.current_table)
            self.table_changed.emit()
            return True
        except Exception as e:
            QMessageBox.warning(None, "Ошибка",
                                f"Не удалось добавить запись: {str(e)}")
            return False

    def delete_record(self, record_id: int) -> bool:
        """Удаление записи"""
        if not self.current_table:
            return False

        try:
            table = self.db.get_table(self.current_table)
            # Находим и удаляем модель
            for model in table:
                if model.get_primary_key_value() == record_id:
                    table.delete(id=record_id)
                    self.load_table(self.current_table)
                    self.table_changed.emit()
                    return True
            return False
        except Exception as e:
            QMessageBox.warning(None, "Ошибка",
                                f"Не удалось удалить запись: {str(e)}")
            return False

    def import_table(self, filename: str) -> bool:
        """Импорт таблицы из JSON"""
        try:
            created_table = self.db.create_table("", from_json_file=filename)
            self.current_table = created_table.name
            self.load_table(self.current_table)
            self.update_tables_list()
            self.table_changed.emit()
            return True
        except Exception as e:
            QMessageBox.warning(None, "Ошибка",
                                f"Не удалось импортировать таблицу: {str(e)}")
            return False

    def export_table(self, filename: str) -> bool:
        """Экспорт таблицы в JSON"""
        if not self.current_table:
            return False

        try:
            table = self.db.get_table(self.current_table)
            table.export_to_json(filename)
            return True
        except Exception as e:
            QMessageBox.warning(None, "Ошибка",
                                f"Не удалось экспортировать таблицу: {str(e)}")
            return False

    def create_table(self, table_name: str, model_class) -> bool:
        """Создание новой таблицы"""
        try:
            created_table = self.db.create_table(table_name, model_class)
            self.update_tables_list()
            self.load_table(created_table.name)
            self.table_changed.emit()
            return True
        except Exception as e:
            QMessageBox.warning(None, "Ошибка",
                                f"Не удалось создать таблицу: {str(e)}")
            return False

    def delete_table(self, table_name: str) -> bool:
        """Удаление таблицы"""
        try:
            self.db.drop_table(table_name)

            if self.current_table == table_name:
                self.current_table = None
                self.current_model_class = None
                self.table_widget.setRowCount(0)
                self.table_widget.setColumnCount(0)

            self.update_tables_list()
            self.table_changed.emit()
            return True
        except Exception as e:
            QMessageBox.warning(None, "Ошибка",
                                f"Не удалось удалить таблицу: {str(e)}")
            return False

    def merge_tables(self, target_table: str, source_tables: List[str],
                     conflict_resolution: str) -> bool:
        """Объединение таблиц"""
        try:
            for source_table in source_tables:
                if source_table != target_table:
                    self.db.merge_tables(target_table, source_table,
                                         conflict_resolution)

            self.load_table(target_table)
            return True
        except Exception as e:
            QMessageBox.warning(None, "Ошибка",
                                f"Не удалось объединить таблицы: {str(e)}")
            return False

    def get_table_names(self) -> List[str]:
        """Получение списка таблиц"""
        return self.db.get_table_names()

    def has_pending_changes(self) -> bool:
        """Проверка наличия несохраненных изменений"""
        return bool(self.pending_changes)

    @property
    def db(self) -> DataBase:
        return self.main_window.db

    @db.setter
    def db(self, value):
        self.main_window.db = value

    @property
    def table(self):
        return self.main_window.table

    @table.setter
    def table(self, value):
        self.main_window.table = value