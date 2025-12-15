from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QTableWidgetItem

class EditableTableWidgetItem(QTableWidgetItem):
    def __init__(self, text=""):
        super().__init__(text)
        self.setFlags(self.flags() | Qt.ItemIsEditable)
        self.setTextAlignment(Qt.AlignTop)