from PyQt5.QtWidgets import (QLabel, QDialog, QDialogButtonBox, QLineEdit,
                             QFormLayout)

class AddRecordDialog(QDialog):
    def __init__(self, table_name, model_class, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Добавить запись в {table_name}")
        self.setFixedSize(400, 400)

        layout = QFormLayout()
        self.fields = {}
        self.model_class = model_class

        # Получаем информацию о полях из модели
        columns = model_class.get_columns_with_description(need_models=True)
        for column_name_with_description, (column_real_name, column_model_instance) in columns:
            column_kwargs = column_model_instance.cell_kwargs

            if not column_kwargs.get("primary_key"):  # PK генерируется автоматически
                self.fields[column_real_name] = QLineEdit()
                optional_value = "" if column_kwargs.get("nullable", True) else "*"
                self.fields[column_real_name].setPlaceholderText(f"Введите значение...")

                layout.addRow(f"{optional_value}{column_name_with_description}", self.fields[column_real_name])

        layout.addRow(QLabel(f"* - Обязательное поле"))

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)
        self.setLayout(layout)

    def get_data(self):
        data = {}
        for col, field in self.fields.items():
            data[col] = field.text()
        return data