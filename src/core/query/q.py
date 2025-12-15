from src.core.query.operators import Operator
from src.core.query.expressions import FieldExpr

from typing import List, Dict, Any, Union

class Q:
    """Класс для построения запросов"""

    def __init__(self, *expressions, **filters):
        self.expressions: List[Union[FieldExpr, 'Q']] = []
        self.operator = 'AND'  # 'AND' или 'OR'
        self.is_complex = False

        # Добавляем выражения
        for expr in expressions:
            if isinstance(expr, (FieldExpr, Q)):
                self.expressions.append(expr)
                if isinstance(expr, Q):
                    self.is_complex = True

        # Добавляем фильтры (по умолчанию EQ)
        for field, value in filters.items():
            self.expressions.append(FieldExpr(field, Operator.EQ, value))

    def evaluate(self, model_data: Dict[str, Any]) -> bool:
        """Проверяет, удовлетворяет ли модель всем условиям"""
        if not self.expressions:
            return True

        if self.operator == 'AND':
            for expr in self.expressions:
                if isinstance(expr, FieldExpr):
                    field_value = model_data.get(expr.field)
                    if field_value is None or not expr.evaluate(field_value):
                        return False
                elif isinstance(expr, Q):
                    if not expr.evaluate(model_data):
                        return False
            return True

        elif self.operator == 'OR':
            for expr in self.expressions:
                if isinstance(expr, FieldExpr):
                    field_value = model_data.get(expr.field)
                    if field_value is not None and expr.evaluate(field_value):
                        return True
                elif isinstance(expr, Q):
                    if expr.evaluate(model_data):
                        return True
            return False


    def __and__(self, other):
        """Логическое И"""
        new_q = Q()
        new_q.expressions = [self, other]
        new_q.operator = 'AND'
        new_q.is_complex = True
        return new_q

    def __or__(self, other):
        """Логическое ИЛИ"""
        new_q = Q()
        new_q.expressions = [self, other]
        new_q.operator = 'OR'
        new_q.is_complex = True
        return new_q

    def __repr__(self):
        if self.is_complex:
            op = f" {self.operator} "
            exprs_str = op.join(f"({expr})" for expr in self.expressions)
            return f"Q({exprs_str})"
        else:
            exprs_str = ", ".join(str(expr) for expr in self.expressions)
            return f"Q({exprs_str})"


def OR(*expressions):
    """Создает Q с оператором OR"""
    q = Q(*expressions)
    q.operator = 'OR'
    return q

def AND(*expressions):
    """Создает Q с оператором AND"""
    q = Q(*expressions)
    q.operator = 'AND'
    return q