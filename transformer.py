from typing import List
from parser import NumberNode, StringNode, ArrayNode, DictNode

class TOMLTransformer:
    def transform(self, nodes: List) -> str:
        lines = []
        
        for node in nodes:
            if isinstance(node, dict) and node.get('type') == 'const':
                name = node['name']
                value = node['value']
                toml_value = self._value_to_toml(value)
                lines.append(f"{name} = {toml_value}")
            elif isinstance(node, DictNode):
                for key, value in node.items.items():
                    toml_value = self._value_to_toml(value)
                    lines.append(f"{key} = {toml_value}")
            elif isinstance(node, ArrayNode):
                toml_value = self._value_to_toml(node)
                lines.append(f"value = {toml_value}")
        
        return '\n'.join(lines)
    
    def _value_to_toml(self, value) -> str:
        # Примитивные значения
        if isinstance(value, (int, float)):
            # Булевы значения (1/0)
            if value == 1:
                return "true"
            elif value == 0:
                return "false"
            # Числа без .0 для целых
            if isinstance(value, int) or value.is_integer():
                return str(int(value))
            return str(value)
        elif isinstance(value, str):
            # Проверяем, не является ли это невычисленным выражением
            if value.startswith('#['):
                return f'"{value}"'
            escaped = value.replace('"', '\\"')
            return f'"{escaped}"'
        elif isinstance(value, list):
            elements = [self._value_to_toml(elem) for elem in value]
            return f"[{', '.join(elements)}]"
        elif isinstance(value, dict):
            items = []
            for key, val in value.items():
                items.append(f"{key} = {self._value_to_toml(val)}")
            return f"{{{', '.join(items)}}}"
        elif isinstance(value, NumberNode):
            if value.value == 1:
                return "true"
            elif value.value == 0:
                return "false"
            return str(value.value)
        elif isinstance(value, StringNode):
            escaped = value.value.replace('"', '\\"')
            return f'"{escaped}"'
        elif isinstance(value, ArrayNode):
            elements = [self._value_to_toml(elem) for elem in value.elements]
            return f"[{', '.join(elements)}]"
        elif isinstance(value, DictNode):
            items = []
            for key, val in value.items.items():
                items.append(f"{key} = {self._value_to_toml(val)}")
            return f"{{{', '.join(items)}}}"
        
        return '""'