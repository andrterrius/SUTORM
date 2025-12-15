# src/ui/app.py
import sys
import os
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QTableWidget, QStatusBar,
                             QMessageBox, QLabel, QLineEdit, QPushButton,
                             QSplitter, QListWidget, QListWidgetItem)
from PyQt5.QtCore import Qt

from src.core.database.database import DataBase
from src.core.models.model_discovery import ModelDiscovery

from src.ui.handlers.menu_handler import MenuHandler
from src.ui.handlers.dialog_handler import DialogHandler
from src.ui.managers.table_manager import TableManager
from src.ui.managers.database_manager import DatabaseManager


def exception_hook(exc_type, exc_value, exc_traceback):
    """Глобальный обработчик исключений"""
    msg_box = QMessageBox()
    msg_box.setIcon(QMessageBox.Critical)
    msg_box.setWindowTitle("Ошибка")
    msg_box.setText("Произошла непредвиденная ошибка")
    msg_box.setStandardButtons(QMessageBox.Ok)
    msg_box.exec_()

    tb = exc_traceback
    while tb.tb_next:
        tb = tb.tb_next

    frame = tb.tb_frame
    filename = frame.f_code.co_filename
    line_number = tb.tb_lineno
    function_name = frame.f_code.co_name

    # Создаем сообщение об ошибке
    error_message = f"""
        Тип ошибки: {exc_type.__name__}
        Сообщение: {str(exc_value)}
        Файл: {filename}
        Строка: {line_number}
        Функция: {function_name}
        """

    print(error_message)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Менеджер базы данных с ORM")
        self.setGeometry(100, 100, 1500, 720)

        # Инициализация
        self.db = DataBase("MyDatabase")
        self.available_models = ModelDiscovery.discover_models()

        # Инициализация UI
        self.init_ui()

        # Создание менеджеров и обработчиков
        self.table_manager = TableManager(
            self, self.table, self.tables_list, self.statusBar())

        self.database_manager = DatabaseManager(self, self.statusBar())

        self.dialog_handler = DialogHandler(self, self.table_manager)
        self.menu_handler = MenuHandler(self)

        # Настройка связей
        self.setup_connections()

        # Инициализация
        self.table_manager.update_tables_list()

    def closeEvent(self, event):
        """Обработчик закрытия окна"""
        if self.table_manager.has_pending_changes():
            result = self.dialog_handler.ask_save_changes(
                'Сохранить изменения?',
                'Вы хотите сохранить изменения перед выходом?')

            if result == 'save':
                self.table_manager.save_table_changes()
                if not self.database_manager.save_database(self):
                    event.ignore()
                    return
            elif result == 'cancel':
                event.ignore()
                return

        event.accept()

    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # Создаем сплиттер
        splitter = QSplitter(Qt.Horizontal)

        # Левая панель - список таблиц
        left_widget = self.create_left_panel()

        # Правая панель - основная область
        right_widget = self.create_right_panel()

        # Добавляем виджеты в сплиттер
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([100, 1400])

        main_layout.addWidget(splitter)

        # Создаем статус бар
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Готово")

    def create_left_panel(self):
        """Создание левой панели со списком таблиц"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Панель управления таблицами
        table_imports_layout = QHBoxLayout()
        self.import_table_btn = QPushButton("Импортировать таблицу")
        self.export_table_btn = QPushButton("Экспортировать таблицу")
        table_imports_layout.addWidget(self.import_table_btn)
        table_imports_layout.addWidget(self.export_table_btn)

        table_management_layout = QHBoxLayout()
        self.create_table_btn = QPushButton("Создать таблицу")
        self.delete_table_btn = QPushButton("Удалить таблицу")
        self.merge_tables_btn = QPushButton("Объединить таблицы")
        table_management_layout.addWidget(self.create_table_btn)
        table_management_layout.addWidget(self.delete_table_btn)
        table_management_layout.addWidget(self.merge_tables_btn)

        # Список таблиц
        self.tables_list = QListWidget()

        layout.addLayout(table_imports_layout)
        layout.addLayout(table_management_layout)
        layout.addWidget(QLabel("Таблицы:"))
        layout.addWidget(self.tables_list)

        return widget

    def create_right_panel(self):
        """Создание правой панели с таблицей данных"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Панель управления данными
        data_control_layout = QHBoxLayout()
        self.refresh_btn = QPushButton("Обновить")
        self.add_record_btn = QPushButton("Добавить запись")
        self.save_changes_btn = QPushButton("Сохранить изменения")
        self.delete_record_btn = QPushButton("Удалить запись")

        data_control_layout.addWidget(self.refresh_btn)
        data_control_layout.addWidget(self.add_record_btn)
        data_control_layout.addWidget(self.save_changes_btn)
        data_control_layout.addWidget(self.delete_record_btn)
        data_control_layout.addStretch()

        # Панель поиска
        search_layout = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Поиск по таблице...")
        search_layout.addWidget(QLabel("Поиск:"))
        search_layout.addWidget(self.search_edit)
        search_layout.addStretch()

        # Таблица данных
        self.table = QTableWidget()
        self.table.setColumnCount(0)

        layout.addLayout(data_control_layout)
        layout.addLayout(search_layout)
        layout.addWidget(self.table)

        return widget

    def setup_connections(self):
        """Настройка связей между сигналами и слотами"""

        # Таблицы
        self.tables_list.currentItemChanged.connect(self.on_table_list_selected)

        # Кнопки
        self.refresh_btn.clicked.connect(self.table_manager.refresh_table)
        self.add_record_btn.clicked.connect(self.on_add_record)
        self.save_changes_btn.clicked.connect(self.table_manager.save_table_changes)
        self.delete_record_btn.clicked.connect(self.on_delete_record)
        self.search_edit.textChanged.connect(self.table_manager.search_table)

        # Кнопки управления таблицами
        self.create_table_btn.clicked.connect(self.on_create_table)
        self.delete_table_btn.clicked.connect(self.on_delete_table)
        self.merge_tables_btn.clicked.connect(self.on_merge_tables)
        self.import_table_btn.clicked.connect(self.on_import_table)
        self.export_table_btn.clicked.connect(self.on_export_table)

        # Менеджер таблиц
        self.table_manager.pending_changes_changed.connect(self.on_pending_changes)

        # Меню
        self.connect_menu_signals()

    def connect_menu_signals(self):
        """Подключение сигналов меню"""
        # Файл
        self.menu_handler.new_database_requested.connect(self.on_new_database)
        self.menu_handler.open_database_requested.connect(self.on_open_database)
        self.menu_handler.save_database_requested.connect(self.on_save_database)
        self.menu_handler.save_database_as_requested.connect(self.on_save_database_as)
        self.menu_handler.import_table_requested.connect(self.on_import_table)
        self.menu_handler.export_table_requested.connect(self.on_export_table)
        self.menu_handler.merge_databases_requested.connect(self.on_merge_databases)

        # Таблицы
        self.menu_handler.create_table_requested.connect(self.on_create_table)
        self.menu_handler.delete_table_requested.connect(self.on_delete_table)
        self.menu_handler.merge_tables_requested.connect(self.on_merge_tables)
        self.menu_handler.refresh_all_requested.connect(self.on_refresh_all)

        # Операции
        self.menu_handler.add_record_requested.connect(self.on_add_record)
        self.menu_handler.save_changes_requested.connect(self.table_manager.save_table_changes)
        self.menu_handler.delete_record_requested.connect(self.on_delete_record)

        # О программе
        self.menu_handler.show_about_requested.connect(self.on_show_about)

    def on_pending_changes(self, has_changes):
        """Обработчик изменений в таблице"""
        if has_changes:
            self.save_changes_btn.setText("Сохранить изменения 🕔")
        else:
            self.save_changes_btn.setText("Сохранить изменения")

    # Обработчики событий
    def on_new_database(self):
        reply = QMessageBox.question(
            self, "Новая база",
            "Создать новую базу данных? Текущие несохраненные данные будут потеряны.",
            QMessageBox.Yes | QMessageBox.No)

        if reply == QMessageBox.Yes:
            self.database_manager.new_database()
            self.table_manager.current_table = None
            self.table.setRowCount(0)
            self.table.setColumnCount(0)
            self.table_manager.update_tables_list()

    def on_open_database(self):
        reply = QMessageBox.question(
            self, "Открытие другой базы данных",
            "Открыть другую базу данных? Текущие несохраненные данные будут потеряны.",
            QMessageBox.Yes | QMessageBox.No)

        if reply == QMessageBox.Yes:
            if self.database_manager.open_database(self):
                self.table_manager.current_table = None
                self.table.setRowCount(0)
                self.table.setColumnCount(0)
                self.table_manager.update_tables_list()

    def on_save_database(self):
        self.database_manager.save_database(self)

    def on_save_database_as(self):
        self.database_manager.save_database_as(self)

    def on_import_table(self):
        filename = self.dialog_handler.show_import_table_dialog()
        if filename:
            self.table_manager.import_table(filename)

    def on_export_table(self):
        if not self.table_manager.current_table:
            QMessageBox.warning(self, "Ошибка", "Выберите таблицу для экспорта")
            return

        filename = self.dialog_handler.show_export_table_dialog(
            self.table_manager.current_table)

        if filename:
            if self.table_manager.export_table(filename):
                self.status_bar.showMessage(f"Таблица экспортирована: {os.path.basename(filename)}")

    def on_merge_databases(self):
        self.database_manager.merge_databases(self)
        self.table_manager.update_tables_list()

    def on_create_table(self):
        table_name, model_class = self.dialog_handler.show_create_table_dialog(
            self.available_models)

        if table_name and model_class:
            self.table_manager.create_table(table_name, model_class)

    def on_delete_table(self):
        if not self.table_manager.current_table:
            QMessageBox.warning(self, "Ошибка", "Выберите таблицу для удаления")
            return

        reply = QMessageBox.question(
            self, "Удалить таблицу",
            f"Вы уверены, что хотите удалить таблицу '{self.table_manager.current_table}'?",
            QMessageBox.Yes | QMessageBox.No)

        if reply == QMessageBox.Yes:
            self.table_manager.delete_table(self.table_manager.current_table)

    def on_merge_tables(self):
        result = self.dialog_handler.show_merge_tables_dialog(
            self.table_manager.get_table_names())

        if result:
            target_table, source_tables, strategy = result
            self.table_manager.merge_tables(target_table, source_tables, strategy)

    def on_add_record(self):
        record_data = self.dialog_handler.show_add_record_dialog(
            self.table_manager.current_table,
            self.table_manager.current_model_class)

        if record_data:
            self.table_manager.add_record(record_data)

    def on_delete_record(self):
        current_row = self.table.currentRow()
        if current_row >= 0 and self.table_manager.current_table:
            record_id = int(self.table.item(current_row, 0).text())

            reply = QMessageBox.question(
                self, "Удалить запись",
                f"Вы уверены, что хотите удалить запись ID: {record_id}?",
                QMessageBox.Yes | QMessageBox.No)

            if reply == QMessageBox.Yes:
                self.table_manager.delete_record(record_id)
        else:
            QMessageBox.warning(self, "Ошибка", "Выберите запись для удаления")

    def on_refresh_all(self):
        self.table_manager.update_tables_list()
        if self.table_manager.current_table:
            self.table_manager.load_table(self.table_manager.current_table)

    def on_show_about(self):
        self.dialog_handler.show_about_dialog()

    def on_table_list_selected(self, current, previous):
        """Обработчик выбора таблицы из списка"""
        if current:
            table_name = current.text()
            self.table_manager.load_table(table_name)