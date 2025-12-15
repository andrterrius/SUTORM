from typing import Any

from src.core.query.operators import Operator

class FieldExpr:
    """Класс для представления выражений с полями и операторами"""

    def __init__(self, field: str, operator: Operator = None, value: Any = None):
        self.field = field
        self.operator = operator
        self.value = value

    def __eq__(self, other: Any) -> 'FieldExpr':
        return FieldExpr(self.field, Operator.EQ, other)

    def __ne__(self, other: Any) -> 'FieldExpr':
        return FieldExpr(self.field, Operator.NE, other)

    def __gt__(self, other: Any) -> 'FieldExpr':
        return FieldExpr(self.field, Operator.GT, other)

    def __lt__(self, other: Any) -> 'FieldExpr':
        return FieldExpr(self.field, Operator.LT, other)

    def __ge__(self, other: Any) -> 'FieldExpr':
        return FieldExpr(self.field, Operator.GE, other)

    def __le__(self, other: Any) -> 'FieldExpr':
        return FieldExpr(self.field, Operator.LE, other)

    def in_(self, other: list) -> 'FieldExpr':
        return FieldExpr(self.field, Operator.IN, other)

    def like(self, other: str) -> 'FieldExpr':
        return FieldExpr(self.field, Operator.LIKE, other)

    def __and__(self, other: 'FieldExpr') -> 'Q':
        """Логическое И"""
        return Q(self) & Q(other)

    def __or__(self, other: 'FieldExpr') -> 'Q':
        """Логическое ИЛИ"""
        return Q(self) | Q(other)

    def __rand__(self, other: 'FieldExpr') -> 'Q':
        """Логическое И (справа)"""
        return Q(self) & Q(other)

    def __ror__(self, other: 'FieldExpr') -> 'Q':
        """Логическое ИЛИ (справа)"""
        return Q(self) | Q(other)

    def evaluate(self, field_value: Any) -> bool:
        """Выполняет проверку условия"""
        if self.operator == Operator.EQ:
            return field_value == self.value
        elif self.operator == Operator.NE:
            return field_value != self.value
        elif self.operator == Operator.GT:
            return field_value > self.value
        elif self.operator == Operator.LT:
            return field_value < self.value
        elif self.operator == Operator.GE:
            return field_value >= self.value
        elif self.operator == Operator.LE:
            return field_value <= self.value
        elif self.operator == Operator.IN:
            return field_value in self.value
        return False

    def __repr__(self):
        return f"FieldExpr({self.field} {self.operator.value} {self.value})"