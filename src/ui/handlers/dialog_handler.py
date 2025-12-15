import os
from PyQt5.QtWidgets import QFileDialog, QMessageBox, QInputDialog
from src.ui.dialogs.add_record import AddRecordDialog
from src.ui.dialogs.tables import CreateTableDialog, MergeTablesDialog
from src.ui.dialogs.about import AboutDialog


class DialogHandler:
    def __init__(self, main_window, table_manager):
        self.main_window = main_window
        self.table_manager = table_manager

    def show_create_table_dialog(self, available_models):
        dialog = CreateTableDialog(available_models, self.main_window)
        if dialog.exec_():
            table_name, model_class = dialog.get_data()
            return table_name, model_class
        return None, None

    def show_add_record_dialog(self, table_name, model_class):
        if not table_name or not model_class:
            QMessageBox.warning(self.main_window, "Ошибка",
                                "Выберите таблицу для добавления записи")
            return None

        dialog = AddRecordDialog(table_name, model_class, self.main_window)
        if dialog.exec_():
            return dialog.get_data()
        return None

    def show_merge_tables_dialog(self, table_names):
        if len(table_names) < 2:
            QMessageBox.warning(self.main_window, "Ошибка",
                                "Недостаточно таблиц для объединения")
            return None

        dialog = MergeTablesDialog(table_names, self.main_window)
        if dialog.exec_():
            return dialog.get_data()
        return None

    def show_about_dialog(self):
        dialog = AboutDialog(self.main_window)
        dialog.exec_()

    def ask_save_changes(self, title, message):
        msg_box = QMessageBox(self.main_window)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)

        save_button = msg_box.addButton('Сохранить', QMessageBox.YesRole)
        dont_save_button = msg_box.addButton('Не сохранять', QMessageBox.NoRole)
        cancel_button = msg_box.addButton('Отмена', QMessageBox.RejectRole)

        msg_box.exec()
        clicked_button = msg_box.clickedButton()

        if clicked_button == save_button:
            return 'save'
        elif clicked_button == dont_save_button:
            return 'dont_save'
        else:
            return 'cancel'

    def show_import_table_dialog(self):
        filename, _ = QFileDialog.getOpenFileName(
            self.main_window, "Импорт JSON", "", "JSON Files (*.json)")

        if filename:
            return filename
        return None

    def show_export_table_dialog(self, default_name):
        filename, _ = QFileDialog.getSaveFileName(
            self.main_window, "Экспорт JSON",
            f"{default_name}.json", "JSON Files (*.json)")

        if filename:
            return filename
        return None