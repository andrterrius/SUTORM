import os
from typing import Optional
from PyQt5.QtWidgets import QMainWindow, QFileDialog, QMessageBox
from src.core.database.database import DataBase


class DatabaseManager:
    def __init__(self, main_window: QMainWindow, status_bar):
        self.main_window = main_window
        self.status_bar = status_bar

    def new_database(self, name: str = "NewDatabase") -> DataBase:
        """Создание новой базы данных"""
        self.db = DataBase(name)
        self.status_bar.showMessage(f"Создана новая база данных: {name}")
        return self.db

    def open_database(self, parent_widget) -> Optional[DataBase]:
        """Открытие базы данных из файла"""
        filename, _ = QFileDialog.getOpenFileName(
            parent_widget, "Открыть базу данных", "", "JSON Files (*.json)")

        if filename:
            try:
                self.db = DataBase("ImportedDB", from_json_file=filename)
                self.status_bar.showMessage(f"База данных загружена: {os.path.basename(filename)}")
                return self.db
            except Exception as e:
                QMessageBox.warning(parent_widget, "Ошибка",
                                    f"Не удалось загрузить базу данных: {str(e)}")
        return None

    def save_database(self, parent_widget) -> bool:
        """Сохранение базы данных"""
        try:
            if hasattr(self.db, 'filename') and self.db.filename:
                self.db.export_to_json(self.db.filename)
                self.status_bar.showMessage(f"База данных сохранена: {os.path.basename(self.db.filename)}")
                return True
            else:
                return self.save_database_as(parent_widget)
        except Exception as e:
            QMessageBox.warning(parent_widget, "Ошибка",
                                f"Не удалось сохранить базу данных: {str(e)}")
            return False

    def save_database_as(self, parent_widget) -> bool:
        """Сохранение базы данных как..."""
        filename, _ = QFileDialog.getSaveFileName(
            parent_widget, "Сохранить базу данных",
            f"{self.db.name}.json", "JSON Files (*.json)")

        if filename:
            try:
                self.db.export_to_json(filename)
                self.db.filename = filename
                self.status_bar.showMessage(f"База данных сохранена: {os.path.basename(filename)}")
                return True
            except Exception as e:
                QMessageBox.warning(parent_widget, "Ошибка",
                                    f"Не удалось сохранить базу данных: {str(e)}")
        return False

    def merge_databases(self, parent_widget) -> bool:
        """Объединение с другой базой данных"""
        filename, _ = QFileDialog.getOpenFileName(
            parent_widget, "Объединить с базой данных", "", "JSON Files (*.json)")

        if filename:
            try:
                other_db = DataBase("TempDB", from_json_file=filename)

                # Объединяем таблицы
                for table_name in other_db.get_table_names():
                    if table_name in self.db.get_table_names():
                        # Таблица существует - объединяем
                        other_table = other_db.get_table(table_name)
                        current_table = self.db.get_table(table_name)

                        current_table.merge(other_table)

                    else:
                        # Таблица не существует - создаем
                        other_table = other_db.get_table(table_name)
                        created_table = self.db.create_table(table_name, other_table.model_class)
                        created_table.from_dict(other_table.to_dict())

                self.status_bar.showMessage("Базы данных объединены")
                return True
            except Exception as e:
                QMessageBox.warning(parent_widget, "Ошибка",
                                    f"Не удалось объединить базы данных: {str(e)}")
        return False

    @property
    def db(self) -> DataBase:
        return self.main_window.db

    @db.setter
    def db(self, value):
        self.main_window.db = value