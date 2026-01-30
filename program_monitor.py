"""
Лабораторная работа №4: Модуль мониторинга программы
Использует библиотеки: Py-Spy, Pympler, Loguru, Black
"""

import os
import sys
import time
import threading
import subprocess
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import json

# Импорты необходимых библиотек
try:
    from loguru import logger
    from pympler import muppy, summary, tracker
    from pympler.asizeof import asizeof
    import psutil
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.layout import Layout
    from rich.text import Text
except ImportError as e:
    print(f"Ошибка импорта: {e}")
    print("Установите зависимости: pip install -r requirements.txt")
    sys.exit(1)


@dataclass
class ProcessInfo:
    """Информация о процессе"""
    pid: int
    name: str
    cpu_percent: float
    memory_mb: float
    memory_percent: float
    threads: int
    create_time: float
    status: str


@dataclass
class MemoryInfo:
    """Информация о памяти"""
    total_objects: int
    total_size_mb: float
    summary: List[tuple]
    tracked_objects: int


class ProgramMonitor:
    """Основной класс мониторинга программы"""
    
    def __init__(self, log_file: str = "program_monitor.log"):
        self.log_file = log_file
        self.console = Console()
        self.memory_tracker = tracker.SummaryTracker()
        self.start_time = time.time()
        self.monitoring_active = False
        self.monitoring_thread = None
        
        # Настройка логирования
        self._setup_logging()
        
        logger.info("Модуль мониторинга инициализирован")
        
    def _setup_logging(self):
        """Настройка логирования с Loguru"""
        # Удаление стандартного обработчика
        logger.remove()
        
        # Добавление обработчика для файла
        logger.add(
            self.log_file,
            rotation="10 MB",
            retention="7 days",
            level="INFO",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
            encoding="utf-8"
        )
        
        # Добавление обработчика для консоли
        logger.add(
            sys.stderr,
            level="INFO",
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>"
        )
        
    def get_process_info(self, pid: Optional[int] = None) -> ProcessInfo:
        """Получение информации о процессе"""
        if pid is None:
            pid = os.getpid()
            
        try:
            process = psutil.Process(pid)
            
            return ProcessInfo(
                pid=process.pid,
                name=process.name(),
                cpu_percent=process.cpu_percent(),
                memory_mb=process.memory_info().rss / 1024 / 1024,
                memory_percent=process.memory_percent(),
                threads=process.num_threads(),
                create_time=process.create_time(),
                status=process.status()
            )
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            logger.error(f"Ошибка получения информации о процессе {pid}: {e}")
            raise
            
    def get_memory_info(self) -> MemoryInfo:
        """Получение информации о памяти с помощью Pympler"""
        try:
            # Получение всех объектов в памяти
            all_objects = muppy.get_objects()
            
            # Создание сводки
            sum1 = summary.summarize(all_objects)
            
            # Отслеживание объектов
            tracked = self.memory_tracker.diff()
            
            return MemoryInfo(
                total_objects=len(all_objects),
                total_size_mb=asizeof(all_objects) / 1024 / 1024,
                summary=sum1[:10],  # Топ-10 типов объектов
                tracked_objects=len(tracked)
            )
        except Exception as e:
            logger.error(f"Ошибка получения информации о памяти: {e}")
            raise
            
    def run_py_spy_analysis(self, pid: Optional[int] = None, duration: int = 10) -> Dict[str, Any]:
        """Запуск анализа с помощью Py-Spy"""
        if pid is None:
            pid = os.getpid()
            
        logger.info(f"Запуск Py-Spy анализа для процесса {pid}")
        
        try:
            # Создание директории для результатов
            output_dir = "py_spy_results"
            os.makedirs(output_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Запуск различных режимов Py-Spy
            results = {}
            
            # 1. Снимок стека (top)
            top_file = f"{output_dir}/top_{timestamp}.txt"
            top_cmd = [
                "py-spy", "top", 
                "--pid", str(pid),
                "--duration", str(duration),
                "--output", top_file
            ]
            
            try:
                subprocess.run(top_cmd, check=True, capture_output=True, text=True)
                results["top"] = top_file
                logger.info(f"Py-Spy top сохранен в {top_file}")
            except subprocess.CalledProcessError as e:
                logger.warning(f"Py-Spy top не удался: {e}")
                
            # 2. Дамп стека (dump)
            dump_file = f"{output_dir}/dump_{timestamp}.txt"
            dump_cmd = [
                "py-spy", "dump",
                "--pid", str(pid),
                "--output", dump_file
            ]
            
            try:
                subprocess.run(dump_cmd, check=True, capture_output=True, text=True)
                results["dump"] = dump_file
                logger.info(f"Py-Spy dump сохранен в {dump_file}")
            except subprocess.CalledProcessError as e:
                logger.warning(f"Py-Spy dump не удался: {e}")
                
            # 3. Граф вызовов (если доступно)
            flame_file = f"{output_dir}/flame_{timestamp}.svg"
            flame_cmd = [
                "py-spy", "record",
                "--pid", str(pid),
                "--duration", str(duration),
                "--output", flame_file
            ]
            
            try:
                subprocess.run(flame_cmd, check=True, capture_output=True, text=True)
                results["flame"] = flame_file
                logger.info(f"Py-Spy flame graph сохранен в {flame_file}")
            except subprocess.CalledProcessError as e:
                logger.warning(f"Py-Spy flame graph не удался: {e}")
                
            return results
            
        except Exception as e:
            logger.error(f"Ошибка при запуске Py-Spy: {e}")
            return {}
            
    def format_code_with_black(self, code: str) -> str:
        """Форматирование кода с помощью Black"""
        logger.info("Форматирование кода с помощью Black")
        
        try:
            import black
            
            # Создание временного файла
            temp_file = "temp_code.py"
            with open(temp_file, "w", encoding="utf-8") as f:
                f.write(code)
                
            # Форматирование
            result = subprocess.run([
                "black", "--code", code
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                formatted_code = result.stdout
                logger.info("Код успешно отформатирован")
                return formatted_code
            else:
                logger.warning(f"Black не смог отформатировать код: {result.stderr}")
                return code
                
        except ImportError:
            logger.warning("Black не установлен. Используйте: pip install black")
            return code
        except Exception as e:
            logger.error(f"Ошибка форматирования кода: {e}")
            return code
        finally:
            # Удаление временного файла
            if os.path.exists("temp_code.py"):
                os.remove("temp_code.py")
                
    def start_continuous_monitoring(self, interval: float = 5.0):
        """Запуск непрерывного мониторинга"""
        if self.monitoring_active:
            logger.warning("Мониторинг уже запущен")
            return
            
        self.monitoring_active = True
        self.monitoring_thread = threading.Thread(
            target=self._monitoring_loop,
            args=(interval,),
            daemon=True
        )
        
        self.monitoring_thread.start()
        logger.info(f"Непрерывный мониторинг запущен с интервалом {interval} сек")
        
    def stop_continuous_monitoring(self):
        """Остановка непрерывного мониторинга"""
        self.monitoring_active = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=10)
        logger.info("Непрерывный мониторинг остановлен")
        
    def _monitoring_loop(self, interval: float):
        """Цикл мониторинга"""
        while self.monitoring_active:
            try:
                # Получение информации о процессе
                proc_info = self.get_process_info()
                mem_info = self.get_memory_info()
                
                # Логирование
                logger.info(
                    f"CPU: {proc_info.cpu_percent:.1f}% | "
                    f"Memory: {proc_info.memory_mb:.1f}MB ({proc_info.memory_percent:.1f}%) | "
                    f"Objects: {mem_info.total_objects} | "
                    f"Size: {mem_info.total_size_mb:.1f}MB"
                )
                
                # Проверка порогов
                if proc_info.memory_mb > 1000:  # > 1GB
                    logger.warning(f"Высокое потребление памяти: {proc_info.memory_mb:.1f}MB")
                    
                if proc_info.cpu_percent > 90:  # > 90%
                    logger.warning(f"Высокая нагрузка CPU: {proc_info.cpu_percent:.1f}%")
                    
                time.sleep(interval)
                
            except Exception as e:
                logger.error(f"Ошибка в цикле мониторинга: {e}")
                time.sleep(interval)
                
    def display_dashboard(self):
        """Отображение информационной панели"""
        try:
            # Получение информации
            proc_info = self.get_process_info()
            mem_info = self.get_memory_info()
            
            # Создание layout
            layout = Layout()
            layout.split_column(
                Layout(name="header", size=3),
                Layout(name="body"),
                Layout(name="footer", size=3)
            )
            
            layout["body"].split_row(
                Layout(name="process", ratio=1),
                Layout(name="memory", ratio=1)
            )
            
            # Заголовок
            layout["header"].update(
                Panel(
                    Text("🔍 МОНИТОРИНГ ПРОГРАММЫ", justify="center"),
                    style="bold blue"
                )
            )
            
            # Информация о процессе
            process_table = Table(title="📊 Информация о процессе")
            process_table.add_column("Параметр", style="cyan")
            process_table.add_column("Значение", style="green")
            
            process_table.add_row("PID", str(proc_info.pid))
            process_table.add_row("Имя", proc_info.name)
            process_table.add_row("CPU", f"{proc_info.cpu_percent:.1f}%")
            process_table.add_row("Память", f"{proc_info.memory_mb:.1f} MB")
            process_table.add_row("Память %", f"{proc_info.memory_percent:.1f}%")
            process_table.add_row("Потоки", str(proc_info.threads))
            process_table.add_row("Статус", proc_info.status)
            
            layout["process"].update(Panel(process_table, title="Процесс"))
            
            # Информация о памяти
            memory_table = Table(title="🧠 Информация о памяти")
            memory_table.add_column("Тип", style="cyan")
            memory_table.add_column("Количество", style="green")
            memory_table.add_column("Размер", style="yellow")
            
            for row in mem_info.summary[:5]:
                memory_table.add_row(
                    row[0],
                    str(row[1]),
                    f"{row[2] / 1024 / 1024:.2f} MB"
                )
                
            layout["memory"].update(Panel(memory_table, title="Память"))
            
            # Подвал
            uptime = time.time() - self.start_time
            layout["footer"].update(
                Panel(
                    Text(f"⏱️ Время работы: {uptime:.1f} сек | 📈 Объектов: {mem_info.total_objects} | 💾 Размер: {mem_info.total_size_mb:.1f} MB"),
                    style="dim"
                )
            )
            
            # Отображение
            self.console.print(layout)
            
        except Exception as e:
            logger.error(f"Ошибка отображения панели: {e}")
            
    def generate_report(self) -> Dict[str, Any]:
        """Генерация полного отчета"""
        logger.info("Генерация отчета о состоянии программы")
        
        try:
            # Сбор информации
            proc_info = self.get_process_info()
            mem_info = self.get_memory_info()
            
            # Запуск Py-Spy анализа
            py_spy_results = self.run_py_spy_analysis(duration=5)
            
            # Формирование отчета
            report = {
                "timestamp": datetime.now().isoformat(),
                "process": {
                    "pid": proc_info.pid,
                    "name": proc_info.name,
                    "cpu_percent": proc_info.cpu_percent,
                    "memory_mb": proc_info.memory_mb,
                    "memory_percent": proc_info.memory_percent,
                    "threads": proc_info.threads,
                    "status": proc_info.status
                },
                "memory": {
                    "total_objects": mem_info.total_objects,
                    "total_size_mb": mem_info.total_size_mb,
                    "tracked_objects": mem_info.tracked_objects,
                    "top_objects": [
                        {
                            "type": row[0],
                            "count": row[1],
                            "size_mb": row[2] / 1024 / 1024
                        }
                        for row in mem_info.summary[:10]
                    ]
                },
                "py_spy": {
                    "files": py_spy_results,
                    "analysis_completed": bool(py_spy_results)
                },
                "monitoring": {
                    "start_time": self.start_time,
                    "uptime_seconds": time.time() - self.start_time,
                    "continuous_monitoring": self.monitoring_active
                }
            }
            
            # Сохранение отчета
            report_file = f"program_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(report_file, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
                
            logger.info(f"Отчет сохранен в {report_file}")
            return report
            
        except Exception as e:
            logger.error(f"Ошибка генерации отчета: {e}")
            return {}


def demonstrate_monitoring():
    """Демонстрация работы модуля мониторинга"""
    logger.info("=== Демонстрация модуля мониторинга ===")
    
    # Создание экземпляра монитора
    monitor = ProgramMonitor()
    
    # Отображение панели
    monitor.display_dashboard()
    
    # Запуск непрерывного мониторинга
    monitor.start_continuous_monitoring(interval=2.0)
    
    # Создание нагрузки для демонстрации
    logger.info("Создание тестовой нагрузки...")
    
    # Создание множества объектов
    test_data = []
    for i in range(10000):
        test_data.append({
            "id": i,
            "data": f"test_data_{i}" * 100,
            "metadata": {"index": i, "processed": False}
        })
        
    # Вычислительная нагрузка
    import math
    for i in range(1000000):
        math.sqrt(i) * math.sin(i)
        
    logger.info("Тестовая нагрузка создана")
    
    # Отображение обновленной панели
    time.sleep(5)
    monitor.display_dashboard()
    
    # Генерация отчета
    report = monitor.generate_report()
    
    # Остановка мониторинга
    monitor.stop_continuous_monitoring()
    
    logger.info("=== Демонстрация завершена ===")
    
    return monitor, report


if __name__ == "__main__":
    # Демонстрация работы
    monitor, report = demonstrate_monitoring()
    
    # Вывод результатов
    print("\n" + "="*50)
    print("РЕЗУЛЬТАТЫ МОНИТОРИНГА:")
    print("="*50)
    print(f"PID процесса: {report['process']['pid']}")
    print(f"Потребление CPU: {report['process']['cpu_percent']:.1f}%")
    print(f"Потребление памяти: {report['process']['memory_mb']:.1f} MB")
    print(f"Всего объектов в памяти: {report['memory']['total_objects']}")
    print(f"Общий размер объектов: {report['memory']['total_size_mb']:.1f} MB")
    print(f"Время работы: {report['monitoring']['uptime_seconds']:.1f} сек")
    
    if report['py_spy']['analysis_completed']:
        print("Py-Spy анализ выполнен успешно")
        for analysis_type, file_path in report['py_spy']['files'].items():
            print(f"  {analysis_type}: {file_path}")
    else:
        print("Py-Spy анализ не выполнен (требуются права администратора)")
