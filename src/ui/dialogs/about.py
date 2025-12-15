from PyQt5.QtCore import Qt

from PyQt5.QtWidgets import (QVBoxLayout, QLabel, QDialog,
                             QDialogButtonBox)

class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("О программе")
        self.setFixedSize(300, 200)

        layout = QVBoxLayout()

        info_label = QLabel("Менеджер базы данных с ORM")
        info_label.setAlignment(Qt.AlignCenter)

        creator_label = QLabel("Создатель: Чашкин Андрей")
        creator_label.setAlignment(Qt.AlignCenter)

        creator_group_label = QLabel("Группа: ИКПИ-43")
        creator_group_label.setAlignment(Qt.AlignCenter)

        description_label = QLabel("Десктопное приложение\nдля управления базой данных с ORM")
        description_label.setAlignment(Qt.AlignCenter)
        description_label.setWordWrap(True)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok)
        buttons.accepted.connect(self.accept)

        layout.addWidget(info_label)
        layout.addWidget(creator_label)
        layout.addWidget(creator_group_label)
        layout.addWidget(description_label)
        layout.addStretch()
        layout.addWidget(buttons)

        self.setLayout(layout)
