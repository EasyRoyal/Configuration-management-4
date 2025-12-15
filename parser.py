from typing import List, Dict, Any
from lexer import Token

class ASTNode:
    pass

class NumberNode(ASTNode):
    def __init__(self, value):
        self.value = value

class StringNode(ASTNode):
    def __init__(self, value: str):
        self.value = value

class ArrayNode(ASTNode):
    def __init__(self, elements: List[ASTNode]):
        self.elements = elements

class DictNode(ASTNode):
    def __init__(self, items: Dict[str, ASTNode]):
        self.items = items

class ConstDeclNode(ASTNode):
    def __init__(self, name: str, value: ASTNode):
        self.name = name
        self.value = value

class ConstExprNode(ASTNode):
    def __init__(self, expr: str):
        self.expr = expr

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.constants = {}
    
    def parse(self) -> List[ASTNode]:
        nodes = []
        
        while not self._is_at_end():
            if self._check('VAR'):
                node = self._parse_const_decl()
                if node:
                    nodes.append(node)
            elif self._check('HASH'):
                # Константное выражение вне объявления
                node = self._parse_const_expr()
                if node:
                    nodes.append(node)
            elif self._check('LBRACE'):
                node = self._parse_dict()
                if node:
                    nodes.append(node)
            elif self._check('LPAREN'):
                node = self._parse_array()
                if node:
                    nodes.append(node)
            else:
                self._advance()
        
        return nodes
    
    def _parse_const_decl(self):
        self._consume('VAR')
        name_token = self._consume('NAME')
        self._consume('EQUAL')
        
        # Проверяем, является ли значение константным выражением
        if self._check('HASH'):
            value = self._parse_const_expr()
        else:
            value = self._parse_value()
        
        self._consume('SEMICOLON')
        
        node = ConstDeclNode(name_token.value, value)
        self.constants[name_token.value] = value
        return node
    
    def _parse_const_expr(self):
        self._consume('HASH')
        self._consume('LBRACKET')
        
        expr_parts = []
        bracket_count = 1
        
        while not self._is_at_end() and bracket_count > 0:
            token = self._peek()
            
            if token.type == 'RBRACKET':
                bracket_count -= 1
                if bracket_count == 0:
                    self._advance()
                    break
            
            if token.type == 'LBRACKET':
                bracket_count += 1
            
            expr_parts.append(self._advance().value)
        
        return ConstExprNode(''.join(expr_parts))
    
    def _parse_dict(self):
        self._consume('LBRACE')
        
        items = {}
        while not self._check('RBRACE') and not self._is_at_end():
            if self._check('COMMA'):
                self._advance()
                continue
            
            name_token = self._consume('NAME')
            self._consume('ARROW')
            value = self._parse_value()
            items[name_token.value] = value
            
            if not self._check('RBRACE'):
                self._match('COMMA')
        
        self._consume('RBRACE')
        return DictNode(items)
    
    def _parse_array(self):
        self._consume('LPAREN')
        
        elements = []
        while not self._check('RPAREN') and not self._is_at_end():
            if self._check('COMMA'):
                self._advance()
                continue
            
            value = self._parse_value()
            if value:
                elements.append(value)
            
            if not self._check('RPAREN'):
                self._match('COMMA')
        
        self._consume('RPAREN')
        return ArrayNode(elements)
    
    def _parse_value(self):
        if self._check('NUMBER'):
            token = self._consume('NUMBER')
            return NumberNode(int(token.value))
        elif self._check('STRING'):
            token = self._consume('STRING')
            value = token.value[1:-1]
            return StringNode(value)
        elif self._check('NAME'):
            token = self._consume('NAME')
            name = token.value
            # Проверяем булевы значения
            if name == 'true':
                return NumberNode(1)
            elif name == 'false':
                return NumberNode(0)
            # Если это константа
            elif name in self.constants:
                return self.constants[name]
            return StringNode(name)
        elif self._check('LBRACE'):
            return self._parse_dict()
        elif self._check('LPAREN'):
            return self._parse_array()
        elif self._check('HASH'):
            return self._parse_const_expr()
        else:
            return None
    
    def _consume(self, token_type):
        if self._check(token_type):
            return self._advance()
        token = self._peek()
        raise Exception(f"Ожидается {token_type}, получен {token.type} в строке {token.line}")
    
    def _match(self, token_type):
        if self._check(token_type):
            self._advance()
            return True
        return False
    
    def _check(self, token_type):
        if self._is_at_end():
            return False
        return self._peek().type == token_type
    
    def _advance(self):
        if not self._is_at_end():
            self.pos += 1
        return self.tokens[self.pos - 1]
    
    def _peek(self):
        return self.tokens[self.pos]
    
    def _is_at_end(self):
        return self._peek().type == 'EOF'