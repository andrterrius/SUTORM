from PyQt5.QtWidgets import QAction
from PyQt5.QtCore import QObject, pyqtSignal


class MenuHandler(QObject):

    # Сигналы для MainWindow
    new_database_requested = pyqtSignal()
    open_database_requested = pyqtSignal()
    save_database_requested = pyqtSignal()
    save_database_as_requested = pyqtSignal()
    import_table_requested = pyqtSignal()
    export_table_requested = pyqtSignal()
    merge_databases_requested = pyqtSignal()
    create_table_requested = pyqtSignal()
    delete_table_requested = pyqtSignal()
    merge_tables_requested = pyqtSignal()
    add_record_requested = pyqtSignal()
    save_changes_requested = pyqtSignal()
    delete_record_requested = pyqtSignal()
    show_about_requested = pyqtSignal()
    refresh_all_requested = pyqtSignal()

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setup_menus()

    def setup_menus(self):
        menubar = self.main_window.menuBar()

        # Меню "Файл"
        file_menu = menubar.addMenu("Файл")
        self._add_file_menu_actions(file_menu)

        # Меню "Таблицы"
        tables_menu = menubar.addMenu("Таблицы")
        self._add_tables_menu_actions(tables_menu)

        # Меню "Операции"
        operations_menu = menubar.addMenu("Операции")
        self._add_operations_menu_actions(operations_menu)

        # Меню "О программе"
        about_menu = menubar.addMenu("О программе")
        self._add_about_menu_actions(about_menu)

    def _add_file_menu_actions(self, menu):
        actions = [
            ("Новая база", "Ctrl+N", self.new_database_requested.emit),
            ("Открыть базу", "Ctrl+O", self.open_database_requested.emit),
            ("Сохранить базу", "Ctrl+S", self.save_database_requested.emit),
            ("Сохранить базу как", "Ctrl+Shift+S", self.save_database_as_requested.emit),
            None,  # separator
            ("Импортировать таблицу", None, self.import_table_requested.emit),
            ("Экспортировать таблицу", None, self.export_table_requested.emit),
            None,  # separator
            ("Объединить базы", None, self.merge_databases_requested.emit),
            None,  # separator
            ("Выход", "Ctrl+Q", self.main_window.close)
        ]

        for action_data in actions:
            if action_data is None:
                menu.addSeparator()
            else:
                text, shortcut, slot = action_data
                action = QAction(text, self.main_window)
                if shortcut:
                    action.setShortcut(shortcut)
                action.triggered.connect(slot)
                menu.addAction(action)

    def _add_tables_menu_actions(self, menu):
        actions = [
            ("Создать таблицу", None, self.create_table_requested.emit),
            ("Удалить таблицу", None, self.delete_table_requested.emit),
            ("Объединить таблицы", None, self.merge_tables_requested.emit),
            None,  # разделитель
            ("Обновить все", None, self.refresh_all_requested.emit)
        ]

        for action_data in actions:
            if action_data is None:
                menu.addSeparator()
            else:
                text, shortcut, slot = action_data
                action = QAction(text, self.main_window)
                if shortcut:
                    action.setShortcut(shortcut)
                action.triggered.connect(slot)
                menu.addAction(action)

    def _add_operations_menu_actions(self, menu):
        actions = [
            ("Добавить запись", "Ctrl+A", self.add_record_requested.emit),
            ("Сохранить изменения", "Ctrl+S", self.save_changes_requested.emit),
            ("Удалить запись", "Ctrl+D", self.delete_record_requested.emit)
        ]

        for action_data in actions:
            text, shortcut, slot = action_data
            action = QAction(text, self.main_window)
            if shortcut:
                action.setShortcut(shortcut)
            action.triggered.connect(slot)
            menu.addAction(action)

    def _add_about_menu_actions(self, menu):
        action = QAction("О программе", self.main_window)
        action.triggered.connect(self.show_about_requested.emit)
        menu.addAction(action)