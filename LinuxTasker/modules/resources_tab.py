# -*- coding: utf-8 -*-
"""
Módulo de Monitoreo de Recursos del Sistema
Monitorea CPU, RAM, Red, Discos y otros recursos del sistema
"""

import psutil
import time
from collections import deque
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                           QProgressBar, QGroupBox, QGridLayout, QTableWidget,
                           QTableWidgetItem, QHeaderView, QSplitter, QFrame)
from PyQt5.QtCore import QTimer, Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QPalette

try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    import matplotlib.animation as animation
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False


class ResourceMonitorThread(QThread):
    """Hilo para monitorear recursos del sistema"""
    resources_updated = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        self.running = True
        
    def run(self):
        """Obtener información de recursos"""
        try:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_per_core = psutil.cpu_percent(interval=1, percpu=True)
            cpu_freq = psutil.cpu_freq()
            cpu_count = psutil.cpu_count()
            cpu_count_logical = psutil.cpu_count(logical=True)
            
            # Memoria
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            # Red
            net_io = psutil.net_io_counters()
            
            # Discos
            disk_usage = []
            disk_io = psutil.disk_io_counters()
            
            for partition in psutil.disk_partitions():
                try:
                    partition_usage = psutil.disk_usage(partition.mountpoint)
                    disk_usage.append({
                        'device': partition.device,
                        'mountpoint': partition.mountpoint,
                        'fstype': partition.fstype,
                        'total': partition_usage.total,
                        'used': partition_usage.used,
                        'free': partition_usage.free,
                        'percent': (partition_usage.used / partition_usage.total) * 100
                    })
                except PermissionError:
                    continue
                    
            # Sensores de temperatura (si están disponibles)
            temps = {}
            try:
                temp_sensors = psutil.sensors_temperatures()
                for name, entries in temp_sensors.items():
                    if entries:
                        temps[name] = entries[0].current
            except AttributeError:
                pass  # sensors_temperatures no disponible en este sistema
                
            resources = {
                'cpu': {
                    'percent': cpu_percent,
                    'per_core': cpu_per_core,
                    'frequency': cpu_freq.current if cpu_freq else 0,
                    'count_physical': cpu_count,
                    'count_logical': cpu_count_logical
                },
                'memory': {
                    'total': memory.total,
                    'available': memory.available,
                    'used': memory.used,
                    'percent': memory.percent,
                    'cached': memory.cached if hasattr(memory, 'cached') else 0,
                    'buffers': memory.buffers if hasattr(memory, 'buffers') else 0
                },
                'swap': {
                    'total': swap.total,
                    'used': swap.used,
                    'free': swap.free,
                    'percent': swap.percent
                },
                'network': {
                    'bytes_sent': net_io.bytes_sent,
                    'bytes_recv': net_io.bytes_recv,
                    'packets_sent': net_io.packets_sent,
                    'packets_recv': net_io.packets_recv
                },
                'disk_usage': disk_usage,
                'disk_io': {
                    'read_bytes': disk_io.read_bytes if disk_io else 0,
                    'write_bytes': disk_io.write_bytes if disk_io else 0,
                    'read_count': disk_io.read_count if disk_io else 0,
                    'write_count': disk_io.write_count if disk_io else 0
                } if disk_io else {},
                'temperatures': temps,
                'timestamp': time.time()
            }
            
            self.resources_updated.emit(resources)
            
        except Exception as e:
            print(f"Error al obtener recursos: {str(e)}")
            
    def stop(self):
        """Detener el hilo"""
        self.running = False


class ResourceChart(QWidget):
    """Widget para gráficos de recursos (usando matplotlib si está disponible)"""
    
    def __init__(self, title, max_points=60):
        super().__init__()
        self.title = title
        self.max_points = max_points
        self.data_points = deque(maxlen=max_points)
        self.time_points = deque(maxlen=max_points)
        
        if MATPLOTLIB_AVAILABLE:
            self.init_matplotlib_chart()
        else:
            self.init_simple_chart()
            
    def init_matplotlib_chart(self):
        """Inicializar gráfico con matplotlib"""
        self.figure = Figure(figsize=(6, 3))
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)
        
        layout = QVBoxLayout(self)
        layout.addWidget(self.canvas)
        
        # Configurar gráfico
        self.ax.set_title(self.title)
        self.ax.set_ylim(0, 100)
        self.ax.grid(True, alpha=0.3)
        
        self.line, = self.ax.plot([], [], 'b-', linewidth=2)
        
    def init_simple_chart(self):
        """Inicializar gráfico simple sin matplotlib"""
        layout = QVBoxLayout(self)
        
        # Título
        title_label = QLabel(self.title)
        title_label.setFont(QFont("Arial", 10, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        
        # Valor actual
        self.value_label = QLabel("0%")
        self.value_label.setFont(QFont("Arial", 24, QFont.Bold))
        self.value_label.setAlignment(Qt.AlignCenter)
        
        # Barra de progreso
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setTextVisible(True)
        
        layout.addWidget(title_label)
        layout.addWidget(self.value_label)
        layout.addWidget(self.progress_bar)
        
    def add_data_point(self, value, timestamp=None):
        """Agregar punto de datos"""
        if timestamp is None:
            timestamp = time.time()
            
        self.data_points.append(value)
        self.time_points.append(timestamp)
        
        if MATPLOTLIB_AVAILABLE:
            self.update_matplotlib_chart()
        else:
            self.update_simple_chart(value)
            
    def update_matplotlib_chart(self):
        """Actualizar gráfico matplotlib"""
        if len(self.data_points) > 1:
            # Normalizar tiempo (últimos 60 segundos)
            current_time = time.time()
            x_data = [(t - current_time) for t in self.time_points]
            
            self.line.set_data(x_data, list(self.data_points))
            self.ax.set_xlim(-60, 0)
            self.ax.relim()
            self.canvas.draw()
            
    def update_simple_chart(self, value):
        """Actualizar gráfico simple"""
        self.value_label.setText(f"{value:.1f}%")
        self.progress_bar.setValue(int(value))


class ResourcesTab(QWidget):
    """Pestaña de monitoreo de recursos del sistema"""
    
    def __init__(self):
        super().__init__()
        self.previous_net_io = None
        self.previous_disk_io = None
        self.previous_time = None
        
        self.init_ui()
        self.setup_timer()
        
    def init_ui(self):
        """Inicializar interfaz de usuario"""
        main_layout = QVBoxLayout(self)
        
        # Crear splitter principal
        main_splitter = QSplitter(Qt.Vertical)
        
        # Panel superior: gráficos de recursos principales
        top_widget = QWidget()
        self.create_resource_charts(top_widget)
        main_splitter.addWidget(top_widget)
        
        # Panel inferior: información detallada
        bottom_widget = QWidget()
        self.create_detailed_info(bottom_widget)
        main_splitter.addWidget(bottom_widget)
        
        # Configurar splitter
        main_splitter.setSizes([400, 300])
        main_layout.addWidget(main_splitter)
        
    def create_resource_charts(self, parent):
        """Crear gráficos de recursos principales"""
        layout = QHBoxLayout(parent)
        
        # CPU Chart
        cpu_group = QGroupBox("CPU")
        cpu_layout = QVBoxLayout(cpu_group)
        
        self.cpu_chart = ResourceChart("Uso de CPU (%)")
        cpu_layout.addWidget(self.cpu_chart)
        
        # Información adicional de CPU
        self.cpu_info_label = QLabel("Frecuencia: -- MHz\nNúcleos: --")
        self.cpu_info_label.setFont(QFont("Arial", 9))
        cpu_layout.addWidget(self.cpu_info_label)
        
        layout.addWidget(cpu_group)
        
        # Memory Chart
        memory_group = QGroupBox("Memoria RAM")
        memory_layout = QVBoxLayout(memory_group)
        
        self.memory_chart = ResourceChart("Uso de Memoria (%)")
        memory_layout.addWidget(self.memory_chart)
        
        # Información adicional de memoria
        self.memory_info_label = QLabel("Usado: -- GB\nTotal: -- GB")
        self.memory_info_label.setFont(QFont("Arial", 9))
        memory_layout.addWidget(self.memory_info_label)
        
        layout.addWidget(memory_group)
        
        # Network Chart (solo velocidad si matplotlib está disponible)
        if MATPLOTLIB_AVAILABLE:
            network_group = QGroupBox("Red")
            network_layout = QVBoxLayout(network_group)
            
            self.network_chart = ResourceChart("Velocidad de Red (KB/s)")
            network_layout.addWidget(self.network_chart)
            
            self.network_info_label = QLabel("Subida: -- KB/s\nBajada: -- KB/s")
            self.network_info_label.setFont(QFont("Arial", 9))
            network_layout.addWidget(self.network_info_label)
            
            layout.addWidget(network_group)
        
    def create_detailed_info(self, parent):
        """Crear información detallada de recursos"""
        layout = QHBoxLayout(parent)
        
        # Información de discos
        disk_group = QGroupBox("Almacenamiento")
        disk_layout = QVBoxLayout(disk_group)
        
        # Tabla de discos
        self.disk_table = QTableWidget()
        self.disk_table.setColumnCount(6)
        self.disk_table.setHorizontalHeaderLabels([
            "Dispositivo", "Punto de Montaje", "Sistema de Archivos", 
            "Tamaño Total", "Usado", "% Uso"
        ])
        
        # Configurar tabla
        header = self.disk_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        
        self.disk_table.setAlternatingRowColors(True)
        self.disk_table.setMaximumHeight(150)
        
        disk_layout.addWidget(self.disk_table)
        
        # I/O de disco
        self.disk_io_label = QLabel("I/O Disco - Lectura: -- MB/s, Escritura: -- MB/s")
        self.disk_io_label.setFont(QFont("Arial", 9))
        disk_layout.addWidget(self.disk_io_label)
        
        layout.addWidget(disk_group)
        
        # Información adicional
        info_group = QGroupBox("Información Adicional")
        info_layout = QVBoxLayout(info_group)
        
        # Swap
        swap_label = QLabel("SWAP:")
        swap_label.setFont(QFont("Arial", 9, QFont.Bold))
        info_layout.addWidget(swap_label)
        
        self.swap_progress = QProgressBar()
        self.swap_progress.setTextVisible(True)
        info_layout.addWidget(self.swap_progress)
        
        self.swap_info_label = QLabel("Usado: -- MB de -- MB")
        self.swap_info_label.setFont(QFont("Arial", 9))
        info_layout.addWidget(self.swap_info_label)
        
        # Separador
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        info_layout.addWidget(line)
        
        # Temperatura (si está disponible)
        self.temp_label = QLabel("Temperatura: No disponible")
        self.temp_label.setFont(QFont("Arial", 9))
        info_layout.addWidget(self.temp_label)
        
        # Estadísticas de red
        net_stats_label = QLabel("Estadísticas de Red:")
        net_stats_label.setFont(QFont("Arial", 9, QFont.Bold))
        info_layout.addWidget(net_stats_label)
        
        self.net_stats_label = QLabel("Enviados: -- MB\nRecibidos: -- MB")
        self.net_stats_label.setFont(QFont("Arial", 9))
        info_layout.addWidget(self.net_stats_label)
        
        info_layout.addStretch()
        layout.addWidget(info_group)
        
    def setup_timer(self):
        """Configurar timer de actualización"""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_data)
        self.timer.start(2000)  # Actualizar cada 2 segundos
        
    def update_data(self):
        """Actualizar datos de recursos"""
        self.monitor_thread = ResourceMonitorThread()
        self.monitor_thread.resources_updated.connect(self.update_resource_display)
        self.monitor_thread.start()
        
    def update_resource_display(self, resources):
        """Actualizar visualización de recursos"""
        current_time = resources['timestamp']
        
        # Actualizar CPU
        cpu_percent = resources['cpu']['percent']
        self.cpu_chart.add_data_point(cpu_percent, current_time)
        
        cpu_freq = resources['cpu']['frequency']
        cpu_cores = f"{resources['cpu']['count_physical']} físicos, {resources['cpu']['count_logical']} lógicos"
        self.cpu_info_label.setText(f"Frecuencia: {cpu_freq:.0f} MHz\nNúcleos: {cpu_cores}")
        
        # Actualizar Memoria
        memory_percent = resources['memory']['percent']
        self.memory_chart.add_data_point(memory_percent, current_time)
        
        memory_used = resources['memory']['used'] / (1024**3)  # GB
        memory_total = resources['memory']['total'] / (1024**3)  # GB
        self.memory_info_label.setText(f"Usado: {memory_used:.1f} GB\nTotal: {memory_total:.1f} GB")
        
        # Actualizar Red (velocidad)
        if MATPLOTLIB_AVAILABLE and hasattr(self, 'network_chart'):
            self.update_network_speed(resources['network'], current_time)
            
        # Actualizar Swap
        swap_percent = resources['swap']['percent']
        self.swap_progress.setValue(int(swap_percent))
        
        swap_used = resources['swap']['used'] / (1024**2)  # MB
        swap_total = resources['swap']['total'] / (1024**2)  # MB
        self.swap_info_label.setText(f"Usado: {swap_used:.0f} MB de {swap_total:.0f} MB")
        
        # Actualizar tabla de discos
        self.update_disk_table(resources['disk_usage'])
        
        # Actualizar I/O de disco
        self.update_disk_io(resources['disk_io'], current_time)
        
        # Actualizar temperatura
        temps = resources['temperatures']
        if temps:
            temp_text = ", ".join([f"{name}: {temp:.1f}°C" for name, temp in temps.items()])
            self.temp_label.setText(f"Temperatura: {temp_text}")
        else:
            self.temp_label.setText("Temperatura: No disponible")
            
        # Actualizar estadísticas de red
        net_sent = resources['network']['bytes_sent'] / (1024**2)  # MB
        net_recv = resources['network']['bytes_recv'] / (1024**2)  # MB
        self.net_stats_label.setText(f"Enviados: {net_sent:.1f} MB\nRecibidos: {net_recv:.1f} MB")
        
    def update_network_speed(self, network_data, current_time):
        """Calcular y actualizar velocidad de red"""
        if self.previous_net_io and self.previous_time:
            time_diff = current_time - self.previous_time
            
            if time_diff > 0:
                sent_diff = network_data['bytes_sent'] - self.previous_net_io['bytes_sent']
                recv_diff = network_data['bytes_recv'] - self.previous_net_io['bytes_recv']
                
                sent_speed = (sent_diff / time_diff) / 1024  # KB/s
                recv_speed = (recv_diff / time_diff) / 1024  # KB/s
                
                # Usar el máximo para el gráfico
                max_speed = max(sent_speed, recv_speed)
                self.network_chart.add_data_point(max_speed, current_time)
                
                self.network_info_label.setText(f"Subida: {sent_speed:.1f} KB/s\nBajada: {recv_speed:.1f} KB/s")
                
        self.previous_net_io = network_data.copy()
        self.previous_time = current_time
        
    def update_disk_io(self, disk_io_data, current_time):
        """Actualizar información de I/O de disco"""
        if self.previous_disk_io and self.previous_time and disk_io_data:
            time_diff = current_time - self.previous_time
            
            if time_diff > 0:
                read_diff = disk_io_data['read_bytes'] - self.previous_disk_io['read_bytes']
                write_diff = disk_io_data['write_bytes'] - self.previous_disk_io['write_bytes']
                
                read_speed = (read_diff / time_diff) / (1024**2)  # MB/s
                write_speed = (write_diff / time_diff) / (1024**2)  # MB/s
                
                self.disk_io_label.setText(f"I/O Disco - Lectura: {read_speed:.2f} MB/s, Escritura: {write_speed:.2f} MB/s")
                
        if disk_io_data:
            self.previous_disk_io = disk_io_data.copy()
            
    def update_disk_table(self, disk_usage_data):
        """Actualizar tabla de información de discos"""
        self.disk_table.setRowCount(len(disk_usage_data))
        
        for row, disk in enumerate(disk_usage_data):
            # Dispositivo
            device_item = QTableWidgetItem(disk['device'])
            self.disk_table.setItem(row, 0, device_item)
            
            # Punto de montaje
            mount_item = QTableWidgetItem(disk['mountpoint'])
            self.disk_table.setItem(row, 1, mount_item)
            
            # Sistema de archivos
            fs_item = QTableWidgetItem(disk['fstype'])
            self.disk_table.setItem(row, 2, fs_item)
            
            # Tamaño total
            total_gb = disk['total'] / (1024**3)
            total_item = QTableWidgetItem(f"{total_gb:.1f} GB")
            total_item.setTextAlignment(Qt.AlignCenter)
            self.disk_table.setItem(row, 3, total_item)
            
            # Usado
            used_gb = disk['used'] / (1024**3)
            used_item = QTableWidgetItem(f"{used_gb:.1f} GB")
            used_item.setTextAlignment(Qt.AlignCenter)
            self.disk_table.setItem(row, 4, used_item)
            
            # Porcentaje de uso
            percent_item = QTableWidgetItem(f"{disk['percent']:.1f}%")
            percent_item.setTextAlignment(Qt.AlignCenter)
            
            # Colorear según uso
            if disk['percent'] > 90:
                percent_item.setBackground(QColor(255, 200, 200))  # Rojo claro
            elif disk['percent'] > 75:
                percent_item.setBackground(QColor(255, 255, 200))  # Amarillo claro
            elif disk['percent'] > 50:
                percent_item.setBackground(QColor(255, 255, 220))  # Amarillo muy claro
                
            self.disk_table.setItem(row, 5, percent_item)
            
    def on_theme_changed(self, theme):
        """Manejar cambio de tema"""
        if MATPLOTLIB_AVAILABLE:
            # Actualizar tema de gráficos matplotlib
            if theme == 'dark':
                plt.style.use('dark_background')
            else:
                plt.style.use('default')
            
            # Redibujar gráficos
            for chart in [self.cpu_chart, self.memory_chart]:
                if hasattr(chart, 'canvas'):
                    chart.canvas.draw()