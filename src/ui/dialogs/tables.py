from PyQt5.QtWidgets import (QVBoxLayout, QLabel, QDialog,
                             QDialogButtonBox, QLineEdit, QComboBox,
                             QFormLayout, QListWidget)

class CreateTableDialog(QDialog):
    def __init__(self, available_models, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Создать новую таблицу")
        self.setFixedSize(400, 200)

        layout = QFormLayout()

        self.table_name_edit = QLineEdit()
        self.table_name_edit.setPlaceholderText("Введите название таблицы...")

        self.model_combo = QComboBox()
        self.model_combo.addItem("-- Выберите модель --", None)
        for model_name, model_class in available_models.items():
            self.model_combo.addItem(model_name, model_class)

        layout.addRow("Название таблицы:", self.table_name_edit)
        layout.addRow("Модель данных:", self.model_combo)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)
        self.setLayout(layout)

    def get_data(self):
        table_name = self.table_name_edit.text().strip()
        model_class = self.model_combo.currentData()
        return table_name, model_class


class MergeTablesDialog(QDialog):
    def __init__(self, table_names, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Объединить таблицы")
        self.setFixedSize(500, 300)

        layout = QVBoxLayout()

        # Выбор целевой таблицы
        layout.addWidget(QLabel("Целевая таблица:"))
        self.target_combo = QComboBox()
        self.target_combo.addItems(table_names)
        layout.addWidget(self.target_combo)

        # Выбор исходных таблиц
        layout.addWidget(QLabel("Исходные таблицы:"))
        self.source_list = QListWidget()
        self.source_list.addItems(table_names)
        self.source_list.setSelectionMode(QListWidget.MultiSelection)
        layout.addWidget(self.source_list)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)
        self.setLayout(layout)

    def get_data(self):
        target_table = self.target_combo.currentText()
        source_tables = [item.text() for item in self.source_list.selectedItems()]

        conflict_resolution = "rename"

        return target_table, source_tables, conflict_resolution