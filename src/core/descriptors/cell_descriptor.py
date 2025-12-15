class CellDescriptor:
    """Дескриптор для доступа к ячейкам как к атрибутам класса"""

    def __init__(self, cell_class: type = None, **cell_kwargs):
        self.cell_class = cell_class
        self.cell_kwargs = cell_kwargs
        self.attr_name = None

    def __set_name__(self, owner, name):
        self.attr_name = f"_{name}"

    def __get__(self, instance, owner):
        if instance is None:
            return self

        # Получаем ячейку из экземпляра
        cell = getattr(instance, self.attr_name, None)
        if cell is None:
            # Создаем новую ячейку если её нет
            cell = self.cell_class(**self.cell_kwargs)
            setattr(instance, self.attr_name, cell)

        return cell.value if cell.value is not None else None

    def __set__(self, instance, value):
        cell = getattr(instance, self.attr_name, None)
        if cell is None:
            cell = self.cell_class(**self.cell_kwargs)
            setattr(instance, self.attr_name, cell)

        cell.value = value