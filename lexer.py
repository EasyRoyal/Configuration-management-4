import re
from typing import List

class Token:
    def __init__(self, type: str, value: str, line: int):
        self.type = type
        self.value = value
        self.line = line
    
    def __repr__(self):
        return f"Token({self.type}, '{self.value}', line={self.line})"

class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.tokens = []
        self.errors = []
    
    def tokenize(self) -> List[Token]:
        lines = self.source.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            line = line.rstrip()
            if not line:
                continue
            
            # Пропускаем комментарии
            if line.strip().startswith('"'):
                continue
            
            # Обрабатываем строку
            i = 0
            while i < len(line):
                char = line[i]
                
                # Пропускаем пробелы
                if char.isspace():
                    i += 1
                    continue
                
                # Числа (включая отрицательные)
                if char.isdigit() or (char in '+-' and i+1 < len(line) and line[i+1].isdigit()):
                    start = i
                    if char in '+-':
                        i += 1
                    while i < len(line) and line[i].isdigit():
                        i += 1
                    value = line[start:i]
                    self.tokens.append(Token('NUMBER', value, line_num))
                    continue
                
                # Строки в кавычках
                if char == '"':
                    start = i
                    i += 1
                    while i < len(line) and line[i] != '"':
                        i += 1
                    if i < len(line):
                        i += 1
                        value = line[start:i]
                        self.tokens.append(Token('STRING', value, line_num))
                    else:
                        self.errors.append(f"Незакрытая строка в строке {line_num}")
                    continue
                
                # Имена и ключевые слова
                if char.isalpha() or char == '_':
                    start = i
                    while i < len(line) and (line[i].isalpha() or line[i] == '_' or line[i].isdigit()):
                        i += 1
                    value = line[start:i]
                    if value == 'var':
                        self.tokens.append(Token('VAR', value, line_num))
                    else:
                        # true/false тоже будут токенами NAME
                        self.tokens.append(Token('NAME', value, line_num))
                    continue
                
                # Операторы (включая математические)
                if char in '+-*/':
                    self.tokens.append(Token('OPERATOR', char, line_num))
                    i += 1
                    continue
                
                if char == '=':
                    if i+1 < len(line) and line[i+1] == '>':
                        self.tokens.append(Token('ARROW', '=>', line_num))
                        i += 2
                    else:
                        self.tokens.append(Token('EQUAL', '=', line_num))
                        i += 1
                    continue
                
                if char == ';':
                    self.tokens.append(Token('SEMICOLON', ';', line_num))
                    i += 1
                    continue
                
                if char == ',':
                    self.tokens.append(Token('COMMA', ',', line_num))
                    i += 1
                    continue
                
                if char == '{':
                    self.tokens.append(Token('LBRACE', '{', line_num))
                    i += 1
                    continue
                
                if char == '}':
                    self.tokens.append(Token('RBRACE', '}', line_num))
                    i += 1
                    continue
                
                if char == '(':
                    self.tokens.append(Token('LPAREN', '(', line_num))
                    i += 1
                    continue
                
                if char == ')':
                    self.tokens.append(Token('RPAREN', ')', line_num))
                    i += 1
                    continue
                
                if char == '[':
                    self.tokens.append(Token('LBRACKET', '[', line_num))
                    i += 1
                    continue
                
                if char == ']':
                    self.tokens.append(Token('RBRACKET', ']', line_num))
                    i += 1
                    continue
                
                if char == '#':
                    self.tokens.append(Token('HASH', '#', line_num))
                    i += 1
                    continue
                
                # Неизвестный символ
                self.errors.append(f"Неизвестный символ '{char}' в строке {line_num}")
                i += 1
        
        self.tokens.append(Token('EOF', '', len(lines) + 1))
        return self.tokens