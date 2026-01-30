"""
Тестовый пример для демонстрации работы модуля мониторинга
"""

import time
import random
import threading
from program_monitor import ProgramMonitor


def cpu_intensive_task():
    """CPU-интенсивная задача"""
    print("Запуск CPU-интенсивной задачи...")
    
    # Математические вычисления
    import math
    for i in range(5000000):
        result = math.sqrt(i) * math.sin(i) * math.cos(i)
        if i % 1000000 == 0:
            print(f"Обработано {i//1000000}M итераций")


def memory_intensive_task():
    """Memory-интенсивная задача"""
    print("Запуск memory-интенсивной задачи...")
    
    # Создание большого количества объектов
    big_data = []
    for i in range(50000):
        # Создание сложных объектов
        obj = {
            "id": i,
            "data": f"test_data_{i}" * 100,
            "metadata": {
                "index": i,
                "processed": False,
                "tags": [f"tag_{j}" for j in range(10)],
                "nested": {
                    "level1": {"level2": {"level3": f"data_{i}"}}
                }
            },
            "array": [random.random() for _ in range(100)]
        }
        big_data.append(obj)
        
        if i % 10000 == 0:
            print(f"Создано {i} объектов")
            
    return big_data


def io_intensive_task():
    """I/O-интенсивная задача"""
    print("Запуск I/O-интенсивной задачи...")
    
    # Имитация I/O операций
    for i in range(100):
        time.sleep(0.01)  # Имитация ожидания I/O
        if i % 20 == 0:
            print(f"Выполнено {i} I/O операций")


def mixed_workload():
    """Смешанная нагрузка"""
    print("Запуск смешанной нагрузки...")
    
    def worker():
        for i in range(10):
            cpu_intensive_task()
            memory_intensive_task()
            io_intensive_task()
            print(f"Завершена итерация {i+1}/10")
    
    # Запуск нескольких потоков
    threads = []
    for i in range(3):
        thread = threading.Thread(target=worker)
        threads.append(thread)
        thread.start()
    
    # Ожидание завершения
    for thread in threads:
        thread.join()


def demonstrate_black_formatting():
    """Демонстрация форматирования кода с Black"""
    print("\nДемонстрация форматирования кода с Black...")
    
    monitor = ProgramMonitor()
    
    # Пример кода с плохим форматированием
    bad_code = '''
def example_function(param1,param2,param3):
    if param1>param2:
        result=param1+param2
    else:
        result=param1-param2
    return result

class BadClass:
    def __init__(self,value):
        self.value=value
    def get_value(self):
        return self.value
'''
    
    print("Исходный код:")
    print(bad_code)
    
    # Форматирование
    formatted_code = monitor.format_code_with_black(bad_code)
    
    print("\nОтформатированный код:")
    print(formatted_code)


def main():
    """Главная функция тестирования"""
    print("🚀 Запуск тестирования модуля мониторинга")
    print("="*50)
    
    # Инициализация монитора
    monitor = ProgramMonitor()
    
    # Отображение начального состояния
    print("\n📊 Начальное состояние:")
    monitor.display_dashboard()
    
    # Запуск непрерывного мониторинга
    monitor.start_continuous_monitoring(interval=3.0)
    
    try:
        # Тест 1: CPU-интенсивная задача
        print("\n🔥 Тест 1: CPU-интенсивная задача")
        cpu_intensive_task()
        
        # Отображение состояния после CPU-нагрузки
        print("\n📊 Состояние после CPU-нагрузки:")
        monitor.display_dashboard()
        
        # Тест 2: Memory-интенсивная задача
        print("\n💾 Тест 2: Memory-интенсивная задача")
        big_data = memory_intensive_task()
        
        # Отображение состояния после memory-нагрузки
        print("\n📊 Состояние после memory-нагрузки:")
        monitor.display_dashboard()
        
        # Тест 3: I/O-интенсивная задача
        print("\n⏳ Тест 3: I/O-интенсивная задача")
        io_intensive_task()
        
        # Тест 4: Смешанная нагрузка
        print("\n🔄 Тест 4: Смешанная нагрузка")
        mixed_workload()
        
        # Демонстрация Black
        demonstrate_black_formatting()
        
        # Финальное состояние
        print("\n📊 Финальное состояние:")
        monitor.display_dashboard()
        
        # Генерация отчета
        print("\n📋 Генерация отчета...")
        report = monitor.generate_report()
        
        # Вывод ключевых метрик
        print("\n📈 Ключевые метрики:")
        print(f"  PID: {report['process']['pid']}")
        print(f"  CPU: {report['process']['cpu_percent']:.1f}%")
        print(f"  Память: {report['process']['memory_mb']:.1f} MB")
        print(f"  Объекты: {report['memory']['total_objects']}")
        print(f"  Размер: {report['memory']['total_size_mb']:.1f} MB")
        print(f"  Время работы: {report['monitoring']['uptime_seconds']:.1f} сек")
        
        # Очистка памяти
        del big_data
        
    finally:
        # Остановка мониторинга
        monitor.stop_continuous_monitoring()
        print("\n✅ Мониторинг остановлен")
        print("🎉 Тестирование завершено!")


if __name__ == "__main__":
    main()
