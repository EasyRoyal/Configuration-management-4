import re
from parser import NumberNode, StringNode, ArrayNode, DictNode, ConstDeclNode, ConstExprNode

class Evaluator:
    def __init__(self):
        self.constants = {}
    
    def evaluate(self, nodes, parser_constants):
        # 1. Собираем простые константы (без выражений)
        for node in nodes:
            if isinstance(node, ConstDeclNode):
                if not isinstance(node.value, ConstExprNode):
                    # Простое значение (число, строка, массив, словарь)
                    value = self._extract_value(node.value)
                    self.constants[node.name] = value
        
        # 2. Объединяем с константами из парсера
        for name, value_node in parser_constants.items():
            if name not in self.constants:
                self.constants[name] = self._extract_value(value_node)
        
        # 3. Вычисляем выражения
        for node in nodes:
            if isinstance(node, ConstDeclNode) and isinstance(node.value, ConstExprNode):
                try:
                    value = self._evaluate_expr(node.value.expr)
                    self.constants[node.name] = value
                except Exception as e:
                    print(f"Не удалось вычислить выражение: {e}")
                    self.constants[node.name] = f"#[{node.value.expr}]"
        
        # 4. Создаем результат
        result = []
        for node in nodes:
            if isinstance(node, ConstDeclNode):
                value = self.constants.get(node.name)
                if value is not None:
                    result.append({
                        'type': 'const',
                        'name': node.name,
                        'value': value
                    })
            elif isinstance(node, (DictNode, ArrayNode)):
                result.append(self._process_complex_node(node))
        
        return result
    
    def _extract_value(self, node):
        """Извлекает значение из узла AST"""
        if isinstance(node, NumberNode):
            return node.value
        elif isinstance(node, StringNode):
            return node.value
        elif isinstance(node, ArrayNode):
            return [self._extract_value(elem) for elem in node.elements]
        elif isinstance(node, DictNode):
            return {k: self._extract_value(v) for k, v in node.items.items()}
        elif isinstance(node, ConstExprNode):
            # Для выражений возвращаем как есть
            return f"#[{node.expr}]"
        return None
    
    def _process_complex_node(self, node):
        """Обрабатывает сложные узлы (словари, массивы)"""
        if isinstance(node, ArrayNode):
            elements = [self._process_complex_node(elem) if isinstance(elem, (ArrayNode, DictNode)) 
                       else elem for elem in node.elements]
            return ArrayNode(elements)
        elif isinstance(node, DictNode):
            items = {}
            for key, value in node.items.items():
                if isinstance(value, (ArrayNode, DictNode)):
                    items[key] = self._process_complex_node(value)
                else:
                    items[key] = value
            return DictNode(items)
        return node
    
    def _evaluate_expr(self, expr: str):
        """Вычисляет выражение"""
        expr = expr.strip()
        original_expr = expr
        
        # 1. Заменяем имена констант на их значения
        for name, value in self.constants.items():
            if isinstance(value, (int, float)):
                expr = expr.replace(name, str(value))
            elif isinstance(value, str) and not value.startswith('#['):
                expr = expr.replace(name, f'"{value}"')
        
        # 2. Обрабатываем функции
        # abs()
        if 'abs(' in expr:
            match = re.search(r'abs\(([^)]+)\)', expr)
            if match:
                inner = match.group(1)
                inner_val = self._eval_simple(inner.strip())
                if isinstance(inner_val, (int, float)):
                    expr = expr.replace(f'abs({inner})', str(abs(int(inner_val))))
        
        # len()
        if 'len(' in expr:
            match = re.search(r'len\(([^)]+)\)', expr)
            if match:
                inner = match.group(1).strip()
                # Строка в кавычках
                if inner.startswith('"') and inner.endswith('"'):
                    length = len(inner[1:-1])
                    expr = expr.replace(f'len({inner})', str(length))
                # Имя константы
                elif inner in self.constants:
                    val = self.constants[inner]
                    if isinstance(val, str):
                        length = len(val)
                        expr = expr.replace(f'len({inner})', str(length))
                    elif isinstance(val, list):
                        length = len(val)
                        expr = expr.replace(f'len({inner})', str(length))
        
        # 3. Вычисляем арифметическое выражение
        try:
            return self._eval_arithmetic(expr)
        except:
            # Если не удалось вычислить, возвращаем исходное выражение
            return original_expr
    
    def _eval_arithmetic(self, expr: str):
        """Вычисляет арифметическое выражение"""
        # Удаляем пробелы
        expr = expr.replace(' ', '')
        
        # Если выражение уже число
        if self._is_number(expr):
            return float(expr) if '.' in expr else int(expr)
        
        # Если это строка в кавычках
        if expr.startswith('"') and expr.endswith('"'):
            return expr[1:-1]
        
        # Конкатенация строк
        if '+' in expr and '"' in expr:
            parts = expr.split('+')
            result = ""
            for part in parts:
                part = part.strip()
                if part.startswith('"') and part.endswith('"'):
                    result += part[1:-1]
                elif self._is_number(part):
                    result += str(float(part) if '.' in part else int(part))
                else:
                    # Если часть не строка и не число, возвращаем исходное выражение
                    return expr
            return result
        
        # Арифметические операции
        # Умножение
        if '*' in expr:
            parts = expr.split('*')
            result = 1
            for part in parts:
                if self._is_number(part):
                    result *= float(part)
                else:
                    return expr
            return result
        
        # Деление
        if '/' in expr:
            parts = expr.split('/')
            if len(parts) == 2 and all(self._is_number(p) for p in parts):
                return float(parts[0]) / float(parts[1])
        
        # Сложение чисел
        if '+' in expr and '"' not in expr:
            parts = expr.split('+')
            if all(self._is_number(p) for p in parts):
                return sum(float(p) for p in parts)
        
        # Вычитание
        if '-' in expr:
            # Отрицательное число
            if expr.startswith('-') and self._is_number(expr[1:]):
                return -float(expr[1:]) if '.' in expr[1:] else -int(expr[1:])
            
            # Вычитание
            parts = expr.split('-', 1)
            if len(parts) == 2 and all(self._is_number(p) for p in parts):
                return float(parts[0]) - float(parts[1])
        
        # Если не удалось вычислить
        return expr
    
    def _eval_simple(self, expr: str):
        """Вычисляет простое выражение (без операций)"""
        expr = expr.strip()
        
        if self._is_number(expr):
            return float(expr) if '.' in expr else int(expr)
        
        if expr.startswith('"') and expr.endswith('"'):
            return expr[1:-1]
        
        if expr in self.constants:
            return self.constants[expr]
        
        return expr
    
    def _is_number(self, s: str) -> bool:
        """Проверяет, является ли строка числом"""
        s = s.strip()
        if not s:
            return False
        if s.startswith('-'):
            s = s[1:]
        return s.replace('.', '', 1).isdigit()