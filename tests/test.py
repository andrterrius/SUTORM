import pytest
import tempfile
import os

from src.core.database.database import DataBase
from src.core.models import Laptop
from src.core.query.q import OR, AND


class TestDatabaseBackend:
    """Тесты для бэкенда базы данных"""

    @pytest.fixture
    def db(self):
        """Создание тестовой базы данных"""
        return DataBase("TestDB")

    @pytest.fixture
    def laptops_table(self, db):
        """Создание таблицы ноутбуков"""
        return db.create_table("laptops", Laptop)

    @pytest.fixture
    def sample_data(self, laptops_table):
        """Заполнение таблицы тестовыми данными"""
        # Добавляем несколько записей
        data = [
            laptops_table.insert(
                manufacturer="Apple",
                model_name="MacBook Pro 13",
                processor="M2",
                ram_gb=8,
                storage_gb=256
            ),
            laptops_table.insert(
                manufacturer="Dell",
                model_name="XPS 13",
                processor="Intel i7",
                ram_gb=16,
                storage_gb=512
            ),
            laptops_table.insert(
                manufacturer="Lenovo",
                model_name="ThinkPad X1",
                processor="Intel i5",
                ram_gb=32,
                storage_gb=1024
            ),
            laptops_table.insert(
                manufacturer="Apple",
                model_name="MacBook Air",
                processor="M1",
                ram_gb=8,
                storage_gb=512
            )
        ]
        return data

    def test_create_table(self, db):
        """Тест создания таблицы"""
        table = db.create_table("test_table", Laptop)

        assert table.name == "test_table"
        assert table.model_class == Laptop
        assert "test_table" in db
        assert len(table) == 0

    def test_insert_record(self, laptops_table):
        """Тест добавления записи"""
        # Вставка новой записи
        laptop = laptops_table.insert(
            manufacturer="TestBrand",
            model_name="TestModel",
            processor="TestCPU",
            ram_gb=16,
            storage_gb=1000
        )

        assert laptop is not None
        assert laptop.manufacturer == "TestBrand"
        assert laptop.model_name == "TestModel"
        assert laptop.processor == "TestCPU"
        assert laptop.ram_gb == 16
        assert laptop.storage_gb == 1000

        # Проверка автоинкремента
        assert laptop.id is not None
        assert isinstance(laptop.id, int)

        # Проверка что запись добавлена в таблицу
        assert len(laptops_table) == 1

    def test_select_all(self, laptops_table, sample_data):
        """Тест выборки всех записей"""
        results = laptops_table.select()

        assert len(results) == 4
        assert all(isinstance(laptop, Laptop) for laptop in results)

    def test_select_with_simple_filter(self, laptops_table, sample_data):
        """Тест выборки с простым фильтром"""
        # Фильтр по равенству
        apple_laptops = laptops_table.select(laptops_table.manufacturer == "Apple")

        assert len(apple_laptops) == 2
        assert all(laptop.manufacturer == "Apple" for laptop in apple_laptops)

        # Фильтр по числовому полю
        laptops_with_16gb_ram = laptops_table.select(laptops_table.ram_gb == 16)

        assert len(laptops_with_16gb_ram) == 1
        assert laptops_with_16gb_ram[0].model_name == "XPS 13"

    def test_select_with_multiple_filters(self, laptops_table, sample_data):
        """Тест выборки с несколькими фильтрами"""
        # Комбинированный фильтр
        results = laptops_table.select(
            laptops_table.manufacturer == "Apple",
            laptops_table.storage_gb > 256
        )

        assert len(results) == 1
        assert results[0].model_name == "MacBook Air"

    def test_select_with_or_operator(self, laptops_table, sample_data):
        """Тест выборки с оператором OR"""
        results = laptops_table.select(
            OR(
                laptops_table.manufacturer == "Apple",
                laptops_table.ram_gb >= 32
            )
        )

        assert len(results) == 3  # 2 Apple + 1 Lenovo с 32GB RAM

    def test_select_with_and_or_combination(self, laptops_table, sample_data):
        """Тест комбинации AND и OR"""
        results = laptops_table.select(
            AND(
                OR(
                    laptops_table.manufacturer == "Apple",
                    laptops_table.manufacturer == "Dell"
                ),
                laptops_table.ram_gb >= 16
            )
        )

        assert len(results) == 1
        assert results[0].model_name == "XPS 13"

    def test_select_with_kwargs(self, laptops_table, sample_data):
        """Тест выборки через kwargs"""
        results = laptops_table.select(manufacturer="Apple")

        assert len(results) == 2
        assert all(laptop.manufacturer == "Apple" for laptop in results)

    def test_update_records(self, laptops_table, sample_data):
        """Тест обновления записей"""
        # Обновляем все ноутбуки Apple
        updated_count = laptops_table.update(
            laptops_table.manufacturer == "Apple",
            processor="M3",
            ram_gb=24
        )

        assert updated_count == 2

        # Проверяем обновление
        apple_laptops = laptops_table.select(laptops_table.manufacturer == "Apple")
        for laptop in apple_laptops:
            assert laptop.processor == "M3"
            assert laptop.ram_gb == 24
            # Проверяем что другие поля не изменились
            assert laptop.model_name in ["MacBook Pro 13", "MacBook Air"]

    def test_update_single_record(self, laptops_table, sample_data):
        """Тест обновления одной записи"""
        # Находим конкретную запись
        lenovo_laptops = laptops_table.select(laptops_table.manufacturer == "Lenovo")
        lenovo_id = lenovo_laptops[0].id

        # Обновляем
        laptops_table.update(laptops_table.id == lenovo_id, storage_gb=2048)

        # Проверяем
        updated = laptops_table.get_by_id(lenovo_id)
        assert updated.storage_gb == 2048

    def test_delete_records(self, laptops_table, sample_data):
        """Тест удаления записей"""
        # Удаляем все ноутбуки Apple
        deleted_count = laptops_table.delete(laptops_table.manufacturer == "Apple")

        assert deleted_count == 2
        assert len(laptops_table) == 2

        # Проверяем что остались только не-Apple ноутбуки
        remaining = laptops_table.select()
        assert all(laptop.manufacturer != "Apple" for laptop in remaining)

    def test_get_by_id(self, laptops_table, sample_data):
        """Тест получения записи по ID"""
        # Получаем первую запись
        all_laptops = laptops_table.select()
        first_id = all_laptops[0].id

        # Получаем по ID
        laptop = laptops_table.get_by_id(first_id)

        assert laptop is not None
        assert laptop.id == first_id
        assert laptop.manufacturer == "Apple"

    def test_search_all(self, laptops_table, sample_data):
        """Тест поиска по всем полям"""
        # Поиск по подстроке
        results = laptops_table.search_all("Apple")

        assert len(results) == 2
        assert all("Apple" in laptop.manufacturer for laptop in results)

        # Поиск по числу
        results = laptops_table.search_all("256")
        assert len(results) == 1
        assert results[0].storage_gb == 256

        # Поиск без учета регистра
        results = laptops_table.search_all("macbook", case_sensitive=False)
        assert len(results) == 2

    def test_table_serialization(self, laptops_table, sample_data):
        """Тест сериализации таблицы"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            # Экспортируем
            laptops_table.export_to_json(f.name)

            # Создаем новую таблицу и импортируем
            db2 = DataBase("TestDB2")
            imported_table = db2.create_table("imported_laptops", Laptop, from_json_file=f.name)

            # Проверяем
            assert imported_table.name == "imported_laptops"
            assert len(imported_table) == 4

            # Проверяем данные
            original_data = [l.to_dict() for l in laptops_table]
            imported_data = [l.to_dict() for l in imported_table]

            # Сортируем по ID для сравнения
            original_data.sort(key=lambda x: x['id'])
            imported_data.sort(key=lambda x: x['id'])

            assert original_data == imported_data

        # Удаляем временный файл
        os.unlink(f.name)

    def test_database_serialization(self, db, laptops_table, sample_data):
        """Тест сериализации всей базы данных"""
        # Создаем вторую таблицу
        another_table = db.create_table("another_table", Laptop)
        another_table.insert(
            manufacturer="Test",
            model_name="Test",
            processor="Test",
            ram_gb=1,
            storage_gb=1
        )

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            # Экспортируем всю БД
            db.export_to_json(f.name)

            # Импортируем в новую БД
            db2 = DataBase("ImportedDB", from_json_file=f.name)

            # Проверяем
            assert db2.name == "ImportedDB"
            assert len(db2.get_table_names()) == 2
            assert "laptops" in db2
            assert "another_table" in db2

            laptops = db2["laptops"]
            assert len(laptops) == 4

        os.unlink(f.name)

    def test_merge_tables(self, db, laptops_table, sample_data):
        """Тест объединения таблиц"""
        # Создаем вторую таблицу с похожими данными
        table2 = db.create_table("more_laptops", Laptop)
        table2.insert(
            manufacturer="HP",
            model_name="Spectre x360",
            processor="Intel i7",
            ram_gb=16,
            storage_gb=512
        )
        table2.insert(
            manufacturer="Apple",  # Дубликат
            model_name="MacBook Pro 16",
            processor="M1 Pro",
            ram_gb=32,
            storage_gb=1024
        )

        # Объединяем с переименованием конфликтов
        merged_table = db.merge_tables("laptops", "more_laptops", conflict_resolution="rename")

        assert merged_table.name == "laptops"
        assert len(merged_table) == 6  # 4 + 2, но один дубликат должен получить новый ID

    def test_drop_table(self, db, laptops_table, sample_data):
        """Тест удаления таблицы"""
        assert "laptops" in db
        assert len(db) == 1

        # Удаляем таблицу
        result = db.drop_table("laptops")

        assert result is True
        assert "laptops" not in db
        assert len(db) == 0

    def test_invalid_data_validation(self, laptops_table):
        """Тест валидации некорректных данных"""
        # Пробуем добавить запись с недопустимыми данными
        with pytest.raises((ValueError, TypeError)):
            laptops_table.insert(
                manufacturer="",  # Пустая строка для not nullable поля
                model_name="Test",
                processor="Test",
                ram_gb=16,
                storage_gb=512
            )

        with pytest.raises((ValueError, TypeError)):
            laptops_table.insert(
                manufacturer="Test",
                model_name="Test",
                processor="Test",
                ram_gb="invalid",  # Не число
                storage_gb=512
            )

    def test_table_iteration(self, laptops_table, sample_data):
        """Тест итерации по таблице"""
        count = 0
        for laptop in laptops_table:
            assert isinstance(laptop, Laptop)
            count += 1

        assert count == 4

    def test_complex_query_chain(self, laptops_table, sample_data):
        """Тест сложной цепочки запросов"""
        # Добавляем еще записи
        laptops_table.insert(
            manufacturer="Asus",
            model_name="ROG Zephyrus",
            processor="AMD Ryzen 9",
            ram_gb=64,
            storage_gb=2000
        )
        laptops_table.insert(
            manufacturer="MSI",
            model_name="Stealth 15M",
            processor="Intel i9",
            ram_gb=32,
            storage_gb=2000
        )

        # Сложный запрос: (Apple OR Dell) AND (storage >= 512 OR RAM >= 32)
        results = laptops_table.select(
            AND(
                OR(
                    laptops_table.manufacturer == "Apple",
                    laptops_table.manufacturer == "Dell"
                ),
                OR(
                    laptops_table.storage_gb >= 512,
                    laptops_table.ram_gb >= 32
                )
            )
        )

        # Должны получить: Apple MacBook Air (512GB), Dell XPS 13 (512GB)
        assert len(results) == 2
        models = {l.model_name for l in results}
        assert "MacBook Air" in models
        assert "XPS 13" in models

    def test_edge_cases(self, laptops_table):
        """Тест граничных случаев"""
        # Пустой запрос
        results = laptops_table.select()
        assert len(results) == 0

        # Запрос с несуществующим условием
        results = laptops_table.select(laptops_table.manufacturer == "Nonexistent")
        assert len(results) == 0

        # Обновление без совпадений
        updated = laptops_table.update(laptops_table.manufacturer == "Nonexistent", ram_gb=999)
        assert updated == 0

        # Удаление без совпадений
        deleted = laptops_table.delete(laptops_table.manufacturer == "Nonexistent")
        assert deleted == 0
