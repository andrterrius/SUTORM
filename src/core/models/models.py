from src.core.models.base import BaseModel
from src.core.cells import IntegerCell, StringCell

class Laptop(BaseModel):
    id = IntegerCell.Field(primary_key=True, nullable=False, autoincrement=True)
    manufacturer = StringCell.Field(max_length=100, description="Производитель", nullable=False)
    model_name = StringCell.Field(max_length=100, description="Название модели", nullable=False)
    processor = StringCell.Field(max_length=100, description="Процессор", nullable=False)
    ram_gb = IntegerCell.Field(description="Объем оперативной памяти в ГБ", nullable=False)
    storage_gb = IntegerCell.Field(description="Объем накопителя в ГБ", nullable=False)