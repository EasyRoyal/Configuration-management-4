#!/usr/bin/env python3
import sys
import argparse
from lexer import Lexer
from parser import Parser
from evaluator import Evaluator
from transformer import TOMLTransformer

def main():
    parser = argparse.ArgumentParser(
        description='Конвертер учебного конфигурационного языка в TOML (Вариант 3)'
    )
    parser.add_argument('input_file', help='Входной файл')
    
    args = parser.parse_args()
    
    try:
        # Читаем файл
        with open(args.input_file, 'r', encoding='utf-8') as f:
            source = f.read()
        
        # Лексический анализ
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        if lexer.errors:
            for error in lexer.errors:
                print(f"Ошибка: {error}", file=sys.stderr)
            return 1
        
        # Синтаксический анализ
        parser_obj = Parser(tokens)
        ast = parser_obj.parse()
        
        # Вычисление выражений
        evaluator = Evaluator()
        evaluated_ast = evaluator.evaluate(ast, parser_obj.constants)
        
        # Преобразование в TOML
        transformer = TOMLTransformer()
        output = transformer.transform(evaluated_ast)
        
        # Вывод результата
        print(output)
        return 0
        
    except FileNotFoundError:
        print(f"Файл не найден: {args.input_file}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())