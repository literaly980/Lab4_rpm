"""
Демонстрация работы библиотеки Black для форматирования кода
"""

import subprocess
import tempfile
import os
from typing import List, Dict, Any


def demonstrate_black_features():
    """Демонстрация возможностей Black"""
    
    print("🎨 Демонстрация библиотеки Black")
    print("="*50)
    
    # Примеры кода с плохим форматированием
    examples = {
        "bad_function": '''
def calculate_sum(a,b,c):
    if a>b:
        result=a+b+c
    else:
        result=a-b+c
    return result
''',
        
        "bad_class": '''
class DataProcessor:
    def __init__(self,name,data):
        self.name=name
        self.data=data
    def process(self):
        return [x*2 for x in self.data]
    def get_summary(self):
        return {"name":self.name,"count":len(self.data),"sum":sum(self.data)}
''',
        
        "bad_formatting": '''
x=1+2*3-4/5
y=[1,2,3,4,5]
z={'key1':'value1','key2':'value2','key3':'value3'}
if x>0 and y and z:
    print("All conditions met")
    for item in y:
        if item%2==0:
            print(f"Even: {item}")
        else:
            print(f"Odd: {item}")
''',
        
        "complex_example": '''
def fibonacci(n):
    if n<=0:
        return 0
    elif n==1:
        return 1
    else:
        return fibonacci(n-1)+fibonacci(n-2)

def main():
    numbers=[fibonacci(i) for i in range(10)]
    print("Fibonacci sequence:",numbers)
    
    data=[{'index':i,'value':fibonacci(i),'square':fibonacci(i)**2} for i in range(5)]
    for item in data:
        print(f"Index: {item['index']}, Value: {item['value']}, Square: {item['square']}")
'''
    }
    
    # Демонстрация форматирования
    for name, code in examples.items():
        print(f"\n📝 Пример: {name}")
        print("-" * 30)
        print("До форматирования:")
        print(code)
        
        formatted = format_with_black(code)
        print("\nПосле форматирования:")
        print(formatted)
        print("="*50)


def format_with_black(code: str) -> str:
    """Форматирование кода с помощью Black"""
    try:
        # Использование subprocess для вызова Black
        result = subprocess.run(
            ["black", "--code", code],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Ошибка форматирования: {e}")
        return code
    except FileNotFoundError:
        print("Black не найден. Установите: pip install black")
        return code


def demonstrate_black_config():
    """Демонстрация конфигурации Black"""
    
    print("\n⚙️ Демонстрация конфигурации Black")
    print("="*50)
    
    # Создание файла конфигурации
    config_content = """[tool.black]
line-length = 88
target-version = ['py38', 'py39', 'py310', 'py311']
include = '\\.pyi?$'
extend-exclude = '''
/(
  # directories
  \\.eggs
  | \\.git
  | \\.hg
  | \\.mypy_cache
  | \\.tox
  | \\.venv
  | build
  | dist
)/
'''
    
    print("Пример файла pyproject.toml для Black:")
    print(config_content)
    
    # Демонстрация различных опций
    code_examples = {
        "line_length": '''
def very_long_function_name(parameter_one, parameter_two, parameter_three, parameter_four, parameter_five):
    return parameter_one + parameter_two + parameter_three + parameter_four + parameter_five
''',
        
        "string_normalization": '''
print("Hello 'World'")
print('Hello "World"')
print("""Multi-line
string""")
''',
        
        "preview_features": '''
match x:
    case 0:
        print("Zero")
    case 1:
        print("One")
    case _:
        print("Other")
'''
    }
    
    for name, code in code_examples.items():
        print(f"\n🔧 Опция: {name}")
        print("-" * 30)
        formatted = format_with_black(code)
        print(formatted)


def demonstrate_black_integration():
    """Демонстрация интеграции Black с другими инструментами"""
    
    print("\n🔗 Интеграция Black с другими инструментами")
    print("="*50)
    
    # Пример использования с pre-commit
    pre_commit_config = """repos:
-   repo: https://github.com/psf/black
    rev: 23.12.1
    hooks:
    -   id: black
        language_version: python3.8
"""
    
    print("Пример .pre-commit-config.yaml:")
    print(pre_commit_config)
    
    # Пример использования в CI/CD
    github_actions = """
name: Code Quality

on: [push, pull_request]

jobs:
  black:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.8
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install black
    - name: Check code formatting
      run: black --check --diff .
"""
    
    print("\nПример GitHub Actions:")
    print(github_actions)


def create_black_demo_script():
    """Создание демонстрационного скрипта"""
    
    demo_script = '''#!/usr/bin/env python3
"""
Демонстрационный скрипт для Black
"""

import json
import os
import sys
from typing import Dict, List, Optional


class DataProcessor:
    def __init__(self, config_file: str):
        self.config_file = config_file
        self.data = []
        self.processed_data = []
        
    def load_data(self, file_path: str) -> List[Dict]:
        """Загрузка данных из файла"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Файл {file_path} не найден")
            return []
        except json.JSONDecodeError:
            print(f"Ошибка декодирования JSON в файле {file_path}")
            return []
            
    def process_data(self, data: List[Dict]) -> List[Dict]:
        """Обработка данных"""
        processed = []
        for item in data:
            processed_item = {
                'id': item.get('id', 0),
                'name': item.get('name', '').upper(),
                'value': item.get('value', 0) * 2,
                'category': self._categorize(item.get('value', 0))
            }
            processed.append(processed_item)
        return processed
        
    def _categorize(self, value: float) -> str:
        """Категоризация значения"""
        if value < 10:
            return 'low'
        elif value < 50:
            return 'medium'
        else:
            return 'high'
            
    def save_results(self, data: List[Dict], output_file: str) -> bool:
        """Сохранение результатов"""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Ошибка сохранения: {e}")
            return False
            
    def run(self, input_file: str, output_file: str) -> bool:
        """Основной метод обработки"""
        print(f"Загрузка данных из {input_file}")
        data = self.load_data(input_file)
        
        if not data:
            print("Нет данных для обработки")
            return False
            
        print(f"Обработка {len(data)} записей")
        processed = self.process_data(data)
        
        print(f"Сохранение результатов в {output_file}")
        success = self.save_results(processed, output_file)
        
        if success:
            print("Обработка завершена успешно")
        else:
            print("Обработка завершилась с ошибкой")
            
        return success


def main():
    """Главная функция"""
    processor = DataProcessor("config.json")
    success = processor.run("input.json", "output.json")
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
'''
    
    with open("black_demo_script.py", "w", encoding="utf-8") as f:
        f.write(demo_script)
    
    print("\n📝 Создан демонстрационный скрипт: black_demo_script.py")
    
    # Форматирование созданного скрипта
    formatted = format_with_black(demo_script)
    with open("black_demo_script_formatted.py", "w", encoding="utf-8") as f:
        f.write(formatted)
    
    print("📝 Создан отформатированный скрипт: black_demo_script_formatted.py")


def main():
    """Главная функция демонстрации"""
    print("🎨 Демонстрация библиотеки Black")
    print("="*60)
    
    # Основная демонстрация
    demonstrate_black_features()
    
    # Конфигурация
    demonstrate_black_config()
    
    # Интеграция
    demonstrate_black_integration()
    
    # Создание демонстрационного скрипта
    create_black_demo_script()
    
    print("\n✅ Демонстрация Black завершена!")
    print("\n📚 Дополнительная информация:")
    print("  - Документация: https://black.readthedocs.io/")
    print("  - Установка: pip install black")
    print("  - Использование: black file.py")
    print("  - Проверка: black --check file.py")
    print("  - Diff: black --diff file.py")


if __name__ == "__main__":
    main()
