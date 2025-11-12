# -*- coding: utf-8 -*-
"""
Módulo de Información del Sistema
Muestra información detallada sobre el hardware y software del sistema
"""

import os
import platform
import subprocess
import psutil
import time
from datetime import datetime, timedelta
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                           QGroupBox, QGridLayout, QTextEdit, QScrollArea,
                           QFrame, QSplitter, QPushButton, QProgressBar,
                           QTableWidget, QTableWidgetItem, QHeaderView)
from PyQt5.QtCore import QTimer, Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QPalette


class SystemInfoThread(QThread):
    """Hilo para obtener información del sistema"""
    info_updated = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        
    def run(self):
        """Obtener información completa del sistema"""
        try:
            info = {}
            
            # Información básica del sistema
            info['system'] = self.get_system_info()
            
            # Información de hardware
            info['hardware'] = self.get_hardware_info()
            
            # Información de memoria
            info['memory'] = self.get_memory_info()
            
            # Información de almacenamiento
            info['storage'] = self.get_storage_info()
            
            # Información de red
            info['network'] = self.get_network_info()
            
            # Uptime del sistema
            info['uptime'] = self.get_uptime_info()
            
            # Información de GPU
            info['gpu'] = self.get_gpu_info()
            
            # Usuarios conectados
            info['users'] = self.get_users_info()
            
            self.info_updated.emit(info)
            
        except Exception as e:
            print(f"Error al obtener información del sistema: {str(e)}")
            
    def get_system_info(self):
        """Obtener información básica del sistema"""
        info = {}
        
        try:
            # Información del SO
            info['os_name'] = platform.system()
            info['os_release'] = platform.release()
            info['os_version'] = platform.version()
            info['architecture'] = platform.architecture()[0]
            info['machine'] = platform.machine()
            info['processor'] = platform.processor()
            info['hostname'] = platform.node()
            
            # Información específica de Linux
            if platform.system() == 'Linux':
                try:
                    # Obtener distribución
                    with open('/etc/os-release', 'r') as f:
                        os_release_content = f.read()
                        
                    for line in os_release_content.split('\n'):
                        if line.startswith('PRETTY_NAME='):
                            info['distribution'] = line.split('=')[1].strip('"')
                            break
                    else:
                        info['distribution'] = 'Unknown Linux Distribution'
                        
                    # Kernel
                    info['kernel_version'] = platform.release()
                    
                except Exception:
                    info['distribution'] = 'Unknown'
                    
            # Python version
            info['python_version'] = platform.python_version()
            
        except Exception as e:
            print(f"Error al obtener info del sistema: {str(e)}")
            
        return info
        
    def get_hardware_info(self):
        """Obtener información de hardware"""
        info = {}
        
        try:
            # CPU
            info['cpu_count_physical'] = psutil.cpu_count(logical=False)
            info['cpu_count_logical'] = psutil.cpu_count(logical=True)
            
            # Frecuencia de CPU
            cpu_freq = psutil.cpu_freq()
            if cpu_freq:
                info['cpu_freq_current'] = cpu_freq.current
                info['cpu_freq_min'] = cpu_freq.min
                info['cpu_freq_max'] = cpu_freq.max
            else:
                info['cpu_freq_current'] = 0
                info['cpu_freq_min'] = 0
                info['cpu_freq_max'] = 0
                
            # Modelo de CPU (Linux)
            try:
                with open('/proc/cpuinfo', 'r') as f:
                    cpuinfo = f.read()
                    
                for line in cpuinfo.split('\n'):
                    if 'model name' in line:
                        info['cpu_model'] = line.split(':')[1].strip()
                        break
                else:
                    info['cpu_model'] = platform.processor() or 'Unknown'
                    
            except Exception:
                info['cpu_model'] = platform.processor() or 'Unknown'
                
            # Cache de CPU (si está disponible)
            try:
                cache_info = []
                with open('/proc/cpuinfo', 'r') as f:
                    cpuinfo = f.read()
                    
                for line in cpuinfo.split('\n'):
                    if 'cache size' in line:
                        cache_info.append(line.split(':')[1].strip())
                        
                info['cpu_cache'] = cache_info[0] if cache_info else 'Unknown'
                
            except Exception:
                info['cpu_cache'] = 'Unknown'
                
        except Exception as e:
            print(f"Error al obtener info de hardware: {str(e)}")
            
        return info
        
    def get_memory_info(self):
        """Obtener información detallada de memoria"""
        info = {}
        
        try:
            # Memoria virtual
            memory = psutil.virtual_memory()
            info['total'] = memory.total
            info['available'] = memory.available
            info['used'] = memory.used
            info['free'] = memory.free
            info['percent'] = memory.percent
            
            # Atributos adicionales de memoria (Linux)
            if hasattr(memory, 'cached'):
                info['cached'] = memory.cached
            if hasattr(memory, 'buffers'):
                info['buffers'] = memory.buffers
            if hasattr(memory, 'shared'):
                info['shared'] = memory.shared
                
            # Swap
            swap = psutil.swap_memory()
            info['swap_total'] = swap.total
            info['swap_used'] = swap.used
            info['swap_free'] = swap.free
            info['swap_percent'] = swap.percent
            
            # Información de meminfo (Linux)
            try:
                meminfo = {}
                with open('/proc/meminfo', 'r') as f:
                    for line in f:
                        if ':' in line:
                            key, value = line.split(':', 1)
                            meminfo[key.strip()] = value.strip()
                            
                # Información adicional útil
                info['hugepages_total'] = meminfo.get('HugePages_Total', '0')
                info['hugepages_size'] = meminfo.get('Hugepagesize', '0')
                info['dirty'] = meminfo.get('Dirty', '0')
                info['writeback'] = meminfo.get('Writeback', '0')
                
            except Exception:
                pass
                
        except Exception as e:
            print(f"Error al obtener info de memoria: {str(e)}")
            
        return info
        
    def get_storage_info(self):
        """Obtener información de almacenamiento"""
        info = {}
        
        try:
            # Particiones
            partitions = []
            for partition in psutil.disk_partitions():
                try:
                    partition_usage = psutil.disk_usage(partition.mountpoint)
                    partition_info = {
                        'device': partition.device,
                        'mountpoint': partition.mountpoint,
                        'fstype': partition.fstype,
                        'opts': partition.opts,
                        'total': partition_usage.total,
                        'used': partition_usage.used,
                        'free': partition_usage.free,
                        'percent': (partition_usage.used / partition_usage.total) * 100
                    }
                    partitions.append(partition_info)
                except PermissionError:
                    continue
                    
            info['partitions'] = partitions
            
            # I/O de disco
            disk_io = psutil.disk_io_counters()
            if disk_io:
                info['io_read_count'] = disk_io.read_count
                info['io_write_count'] = disk_io.write_count
                info['io_read_bytes'] = disk_io.read_bytes
                info['io_write_bytes'] = disk_io.write_bytes
                info['io_read_time'] = disk_io.read_time
                info['io_write_time'] = disk_io.write_time
            else:
                info['io_read_count'] = 0
                info['io_write_count'] = 0
                info['io_read_bytes'] = 0
                info['io_write_bytes'] = 0
                info['io_read_time'] = 0
                info['io_write_time'] = 0
                
        except Exception as e:
            print(f"Error al obtener info de almacenamiento: {str(e)}")
            
        return info
        
    def get_network_info(self):
        """Obtener información de red"""
        info = {}
        
        try:
            # Interfaces de red
            interfaces = []
            net_if_addrs = psutil.net_if_addrs()
            net_if_stats = psutil.net_if_stats()
            
            for interface_name, addresses in net_if_addrs.items():
                interface_info = {
                    'name': interface_name,
                    'addresses': []
                }
                
                # Estadísticas de la interfaz
                if interface_name in net_if_stats:
                    stats = net_if_stats[interface_name]
                    interface_info['is_up'] = stats.isup
                    interface_info['duplex'] = stats.duplex.name if stats.duplex else 'Unknown'
                    interface_info['speed'] = stats.speed
                    interface_info['mtu'] = stats.mtu
                else:
                    interface_info['is_up'] = False
                    interface_info['duplex'] = 'Unknown'
                    interface_info['speed'] = 0
                    interface_info['mtu'] = 0
                    
                # Direcciones
                for address in addresses:
                    addr_info = {
                        'family': address.family.name,
                        'address': address.address,
                        'netmask': address.netmask,
                        'broadcast': address.broadcast
                    }
                    interface_info['addresses'].append(addr_info)
                    
                interfaces.append(interface_info)
                
            info['interfaces'] = interfaces
            
            # Estadísticas globales de red
            net_io = psutil.net_io_counters()
            if net_io:
                info['bytes_sent'] = net_io.bytes_sent
                info['bytes_recv'] = net_io.bytes_recv
                info['packets_sent'] = net_io.packets_sent
                info['packets_recv'] = net_io.packets_recv
                info['errin'] = net_io.errin
                info['errout'] = net_io.errout
                info['dropin'] = net_io.dropin
                info['dropout'] = net_io.dropout
                
        except Exception as e:
            print(f"Error al obtener info de red: {str(e)}")
            
        return info
        
    def get_uptime_info(self):
        """Obtener información de uptime"""
        info = {}
        
        try:
            # Tiempo de arranque
            boot_time = psutil.boot_time()
            info['boot_time'] = boot_time
            
            # Uptime
            uptime_seconds = time.time() - boot_time
            info['uptime_seconds'] = uptime_seconds
            
            # Formatear uptime
            uptime_delta = timedelta(seconds=uptime_seconds)
            days = uptime_delta.days
            hours, remainder = divmod(uptime_delta.seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            
            info['uptime_formatted'] = f"{days} días, {hours:02d}:{minutes:02d}:{seconds:02d}"
            
            # Fecha de arranque
            boot_datetime = datetime.fromtimestamp(boot_time)
            info['boot_datetime'] = boot_datetime.strftime('%Y-%m-%d %H:%M:%S')
            
        except Exception as e:
            print(f"Error al obtener uptime: {str(e)}")
            
        return info
        
    def get_gpu_info(self):
        """Obtener información de GPU"""
        info = {}
        
        try:
            # Intentar obtener información de GPU usando diferentes métodos
            gpu_info = []
            
            # Método 1: lspci (Linux)
            try:
                result = subprocess.run(['lspci', '-nn'], capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    for line in result.stdout.split('\n'):
                        if 'VGA compatible controller' in line or '3D controller' in line:
                            gpu_info.append(line.split(': ')[1] if ': ' in line else line)
                            
            except (FileNotFoundError, subprocess.TimeoutExpired):
                pass
                
            # Método 2: nvidia-smi (si está disponible)
            try:
                result = subprocess.run(['nvidia-smi', '--query-gpu=name,driver_version,memory.total', 
                                       '--format=csv,noheader,nounits'], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    for line in result.stdout.strip().split('\n'):
                        if line.strip():
                            gpu_info.append(f"NVIDIA: {line}")
                            
            except (FileNotFoundError, subprocess.TimeoutExpired):
                pass
                
            # Método 3: Archivos del sistema (Linux)
            try:
                gpu_dirs = ['/sys/class/drm/card0/device/', '/sys/class/drm/card1/device/']
                for gpu_dir in gpu_dirs:
                    if os.path.exists(gpu_dir):
                        vendor_file = os.path.join(gpu_dir, 'vendor')
                        device_file = os.path.join(gpu_dir, 'device')
                        
                        if os.path.exists(vendor_file) and os.path.exists(device_file):
                            with open(vendor_file, 'r') as f:
                                vendor = f.read().strip()
                            with open(device_file, 'r') as f:
                                device = f.read().strip()
                            gpu_info.append(f"GPU: Vendor {vendor}, Device {device}")
                            
            except Exception:
                pass
                
            info['gpus'] = gpu_info if gpu_info else ['No GPU information available']
            
        except Exception as e:
            print(f"Error al obtener info de GPU: {str(e)}")
            info['gpus'] = ['Error obtaining GPU information']
            
        return info
        
    def get_users_info(self):
        """Obtener información de usuarios conectados"""
        info = {}
        
        try:
            users = psutil.users()
            user_list = []
            
            for user in users:
                user_info = {
                    'name': user.name,
                    'terminal': user.terminal,
                    'host': user.host,
                    'started': datetime.fromtimestamp(user.started).strftime('%Y-%m-%d %H:%M:%S'),
                    'pid': user.pid if hasattr(user, 'pid') else None
                }
                user_list.append(user_info)
                
            info['connected_users'] = user_list
            info['user_count'] = len(user_list)
            
        except Exception as e:
            print(f"Error al obtener info de usuarios: {str(e)}")
            info['connected_users'] = []
            info['user_count'] = 0
            
        return info


class SystemInfoTab(QWidget):
    """Pestaña de información del sistema"""
    
    def __init__(self):
        super().__init__()
        self.system_info = {}
        
        self.init_ui()
        self.setup_timer()
        
    def init_ui(self):
        """Inicializar interfaz de usuario"""
        main_layout = QVBoxLayout(self)
        
        # Botón de actualización
        button_layout = QHBoxLayout()
        self.refresh_button = QPushButton("🔄 Actualizar Información")
        self.refresh_button.clicked.connect(self.update_data)
        button_layout.addWidget(self.refresh_button)
        button_layout.addStretch()
        main_layout.addLayout(button_layout)
        
        # Crear splitter para organizar información
        splitter = QSplitter(Qt.Horizontal)
        
        # Panel izquierdo: Información general
        left_widget = QWidget()
        self.create_general_info_panel(left_widget)
        splitter.addWidget(left_widget)
        
        # Panel derecho: Información detallada
        right_widget = QWidget()
        self.create_detailed_info_panel(right_widget)
        splitter.addWidget(right_widget)
        
        # Configurar splitter
        splitter.setSizes([500, 500])
        main_layout.addWidget(splitter)
        
    def create_general_info_panel(self, parent):
        """Crear panel de información general"""
        layout = QVBoxLayout(parent)
        
        # Sistema operativo
        self.create_system_group(layout)
        
        # Hardware
        self.create_hardware_group(layout)
        
        # Uptime
        self.create_uptime_group(layout)
        
        layout.addStretch()
        
    def create_system_group(self, layout):
        """Crear grupo de información del sistema"""
        system_group = QGroupBox("💻 Sistema Operativo")
        system_layout = QGridLayout(system_group)
        
        # Labels para información del sistema
        self.labels = {}
        
        system_fields = [
            ('os_name', 'Sistema:'),
            ('distribution', 'Distribución:'),
            ('kernel_version', 'Kernel:'),
            ('architecture', 'Arquitectura:'),
            ('hostname', 'Nombre del Host:'),
            ('python_version', 'Python:')
        ]
        
        for i, (key, label_text) in enumerate(system_fields):
            label = QLabel(label_text)
            label.setFont(QFont("Arial", 9, QFont.Bold))
            value_label = QLabel("--")
            value_label.setFont(QFont("Arial", 9))
            
            system_layout.addWidget(label, i, 0)
            system_layout.addWidget(value_label, i, 1)
            
            self.labels[key] = value_label
            
        layout.addWidget(system_group)
        
    def create_hardware_group(self, layout):
        """Crear grupo de información de hardware"""
        hardware_group = QGroupBox("🔧 Hardware")
        hardware_layout = QGridLayout(hardware_group)
        
        hardware_fields = [
            ('cpu_model', 'Procesador:'),
            ('cpu_cores', 'Núcleos:'),
            ('cpu_frequency', 'Frecuencia:'),
            ('memory_total', 'Memoria RAM:'),
            ('memory_available', 'RAM Disponible:'),
            ('gpu_info', 'GPU:')
        ]
        
        for i, (key, label_text) in enumerate(hardware_fields):
            label = QLabel(label_text)
            label.setFont(QFont("Arial", 9, QFont.Bold))
            value_label = QLabel("--")
            value_label.setFont(QFont("Arial", 9))
            value_label.setWordWrap(True)
            
            hardware_layout.addWidget(label, i, 0)
            hardware_layout.addWidget(value_label, i, 1)
            
            self.labels[key] = value_label
            
        layout.addWidget(hardware_group)
        
    def create_uptime_group(self, layout):
        """Crear grupo de información de uptime"""
        uptime_group = QGroupBox("⏰ Tiempo de Actividad")
        uptime_layout = QGridLayout(uptime_group)
        
        # Uptime
        uptime_label = QLabel("Tiempo Activo:")
        uptime_label.setFont(QFont("Arial", 9, QFont.Bold))
        self.labels['uptime'] = QLabel("--")
        self.labels['uptime'].setFont(QFont("Arial", 9))
        
        # Boot time
        boot_label = QLabel("Último Arranque:")
        boot_label.setFont(QFont("Arial", 9, QFont.Bold))
        self.labels['boot_time'] = QLabel("--")
        self.labels['boot_time'].setFont(QFont("Arial", 9))
        
        # Users
        users_label = QLabel("Usuarios Conectados:")
        users_label.setFont(QFont("Arial", 9, QFont.Bold))
        self.labels['users'] = QLabel("--")
        self.labels['users'].setFont(QFont("Arial", 9))
        
        uptime_layout.addWidget(uptime_label, 0, 0)
        uptime_layout.addWidget(self.labels['uptime'], 0, 1)
        uptime_layout.addWidget(boot_label, 1, 0)
        uptime_layout.addWidget(self.labels['boot_time'], 1, 1)
        uptime_layout.addWidget(users_label, 2, 0)
        uptime_layout.addWidget(self.labels['users'], 2, 1)
        
        layout.addWidget(uptime_group)
        
    def create_detailed_info_panel(self, parent):
        """Crear panel de información detallada"""
        layout = QVBoxLayout(parent)
        
        # Memoria detallada
        self.create_memory_detailed_group(layout)
        
        # Almacenamiento
        self.create_storage_group(layout)
        
        # Red
        self.create_network_group(layout)
        
    def create_memory_detailed_group(self, layout):
        """Crear grupo detallado de memoria"""
        memory_group = QGroupBox("💾 Memoria Detallada")
        memory_layout = QVBoxLayout(memory_group)
        
        # Barra de progreso para RAM
        ram_layout = QHBoxLayout()
        ram_layout.addWidget(QLabel("RAM:"))
        self.ram_progress = QProgressBar()
        self.ram_progress.setTextVisible(True)
        ram_layout.addWidget(self.ram_progress)
        memory_layout.addLayout(ram_layout)
        
        # Barra de progreso para SWAP
        swap_layout = QHBoxLayout()
        swap_layout.addWidget(QLabel("SWAP:"))
        self.swap_progress = QProgressBar()
        self.swap_progress.setTextVisible(True)
        swap_layout.addWidget(self.swap_progress)
        memory_layout.addLayout(swap_layout)
        
        # Información adicional de memoria
        self.memory_details_text = QTextEdit()
        self.memory_details_text.setMaximumHeight(150)
        self.memory_details_text.setReadOnly(True)
        memory_layout.addWidget(self.memory_details_text)
        
        layout.addWidget(memory_group)
        
    def create_storage_group(self, layout):
        """Crear grupo de almacenamiento"""
        storage_group = QGroupBox("💿 Almacenamiento")
        storage_layout = QVBoxLayout(storage_group)
        
        # Tabla de particiones
        self.storage_table = QTableWidget()
        self.storage_table.setColumnCount(5)
        self.storage_table.setHorizontalHeaderLabels([
            "Dispositivo", "Punto de Montaje", "Tipo", "Tamaño", "% Usado"
        ])
        
        # Configurar tabla
        header = self.storage_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        
        self.storage_table.setAlternatingRowColors(True)
        self.storage_table.setMaximumHeight(200)
        
        storage_layout.addWidget(self.storage_table)
        
        # I/O de disco
        self.disk_io_label = QLabel("I/O de Disco: --")
        self.disk_io_label.setFont(QFont("Arial", 9))
        storage_layout.addWidget(self.disk_io_label)
        
        layout.addWidget(storage_group)
        
    def create_network_group(self, layout):
        """Crear grupo de red"""
        network_group = QGroupBox("🌐 Red")
        network_layout = QVBoxLayout(network_group)
        
        # Tabla de interfaces
        self.network_table = QTableWidget()
        self.network_table.setColumnCount(4)
        self.network_table.setHorizontalHeaderLabels([
            "Interfaz", "Estado", "Direcciones IP", "Estadísticas"
        ])
        
        # Configurar tabla
        header = self.network_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.Stretch)
        
        self.network_table.setAlternatingRowColors(True)
        self.network_table.setMaximumHeight(150)
        
        network_layout.addWidget(self.network_table)
        
        # Estadísticas globales
        self.network_stats_label = QLabel("Estadísticas de Red: --")
        self.network_stats_label.setFont(QFont("Arial", 9))
        network_layout.addWidget(self.network_stats_label)
        
        layout.addWidget(network_group)
        
    def setup_timer(self):
        """Configurar timer de actualización"""
        # Actualizar solo cuando el usuario lo solicite
        # Cargar datos inicialmente
        self.update_data()
        
    def update_data(self):
        """Actualizar información del sistema"""
        self.refresh_button.setEnabled(False)
        self.refresh_button.setText("🔄 Actualizando...")
        
        self.info_thread = SystemInfoThread()
        self.info_thread.info_updated.connect(self.update_display)
        self.info_thread.start()
        
    def update_display(self, info):
        """Actualizar visualización con nueva información"""
        self.system_info = info
        
        # Actualizar información del sistema
        if 'system' in info:
            self.update_system_info(info['system'])
            
        # Actualizar información de hardware
        if 'hardware' in info:
            self.update_hardware_info(info['hardware'])
            
        # Actualizar información de memoria
        if 'memory' in info:
            self.update_memory_info(info['memory'])
            
        # Actualizar información de almacenamiento
        if 'storage' in info:
            self.update_storage_info(info['storage'])
            
        # Actualizar información de red
        if 'network' in info:
            self.update_network_info(info['network'])
            
        # Actualizar uptime
        if 'uptime' in info:
            self.update_uptime_info(info['uptime'])
            
        # Actualizar GPU
        if 'gpu' in info:
            self.update_gpu_info(info['gpu'])
            
        # Actualizar usuarios
        if 'users' in info:
            self.update_users_info(info['users'])
            
        self.refresh_button.setEnabled(True)
        self.refresh_button.setText("🔄 Actualizar Información")
        
    def update_system_info(self, system_info):
        """Actualizar información del sistema operativo"""
        self.labels['os_name'].setText(system_info.get('os_name', 'Unknown'))
        self.labels['distribution'].setText(system_info.get('distribution', 'Unknown'))
        self.labels['kernel_version'].setText(system_info.get('kernel_version', 'Unknown'))
        self.labels['architecture'].setText(system_info.get('architecture', 'Unknown'))
        self.labels['hostname'].setText(system_info.get('hostname', 'Unknown'))
        self.labels['python_version'].setText(system_info.get('python_version', 'Unknown'))
        
    def update_hardware_info(self, hardware_info):
        """Actualizar información de hardware"""
        self.labels['cpu_model'].setText(hardware_info.get('cpu_model', 'Unknown'))
        
        cores_text = f"{hardware_info.get('cpu_count_physical', 0)} físicos, {hardware_info.get('cpu_count_logical', 0)} lógicos"
        self.labels['cpu_cores'].setText(cores_text)
        
        freq_current = hardware_info.get('cpu_freq_current', 0)
        freq_max = hardware_info.get('cpu_freq_max', 0)
        if freq_current > 0:
            freq_text = f"{freq_current:.0f} MHz"
            if freq_max > 0:
                freq_text += f" (max: {freq_max:.0f} MHz)"
            self.labels['cpu_frequency'].setText(freq_text)
        else:
            self.labels['cpu_frequency'].setText("Unknown")
            
    def update_memory_info(self, memory_info):
        """Actualizar información de memoria"""
        # Memoria total y disponible
        total_gb = memory_info.get('total', 0) / (1024**3)
        available_gb = memory_info.get('available', 0) / (1024**3)
        
        self.labels['memory_total'].setText(f"{total_gb:.1f} GB")
        self.labels['memory_available'].setText(f"{available_gb:.1f} GB")
        
        # Barras de progreso
        ram_percent = memory_info.get('percent', 0)
        self.ram_progress.setValue(int(ram_percent))
        self.ram_progress.setFormat(f"{ram_percent:.1f}% ({memory_info.get('used', 0) / (1024**3):.1f} GB de {total_gb:.1f} GB)")
        
        swap_percent = memory_info.get('swap_percent', 0)
        self.swap_progress.setValue(int(swap_percent))
        swap_total_gb = memory_info.get('swap_total', 0) / (1024**3)
        swap_used_gb = memory_info.get('swap_used', 0) / (1024**3)
        self.swap_progress.setFormat(f"{swap_percent:.1f}% ({swap_used_gb:.1f} GB de {swap_total_gb:.1f} GB)")
        
        # Detalles adicionales
        details = []
        if memory_info.get('cached'):
            details.append(f"Caché: {memory_info['cached'] / (1024**3):.1f} GB")
        if memory_info.get('buffers'):
            details.append(f"Buffers: {memory_info['buffers'] / (1024**3):.1f} GB")
        if memory_info.get('shared'):
            details.append(f"Compartida: {memory_info['shared'] / (1024**3):.1f} GB")
            
        self.memory_details_text.setText('\n'.join(details) if details else "No hay detalles adicionales disponibles")
        
    def update_storage_info(self, storage_info):
        """Actualizar información de almacenamiento"""
        partitions = storage_info.get('partitions', [])
        self.storage_table.setRowCount(len(partitions))
        
        for row, partition in enumerate(partitions):
            # Dispositivo
            device_item = QTableWidgetItem(partition['device'])
            self.storage_table.setItem(row, 0, device_item)
            
            # Punto de montaje
            mount_item = QTableWidgetItem(partition['mountpoint'])
            self.storage_table.setItem(row, 1, mount_item)
            
            # Tipo de sistema de archivos
            fstype_item = QTableWidgetItem(partition['fstype'])
            self.storage_table.setItem(row, 2, fstype_item)
            
            # Tamaño
            size_gb = partition['total'] / (1024**3)
            size_item = QTableWidgetItem(f"{size_gb:.1f} GB")
            size_item.setTextAlignment(Qt.AlignCenter)
            self.storage_table.setItem(row, 3, size_item)
            
            # Porcentaje usado
            percent_item = QTableWidgetItem(f"{partition['percent']:.1f}%")
            percent_item.setTextAlignment(Qt.AlignCenter)
            
            # Colorear según uso
            if partition['percent'] > 90:
                percent_item.setBackground(QColor(255, 200, 200))
            elif partition['percent'] > 75:
                percent_item.setBackground(QColor(255, 255, 200))
                
            self.storage_table.setItem(row, 4, percent_item)
            
        # I/O de disco
        read_mb = storage_info.get('io_read_bytes', 0) / (1024**2)
        write_mb = storage_info.get('io_write_bytes', 0) / (1024**2)
        read_count = storage_info.get('io_read_count', 0)
        write_count = storage_info.get('io_write_count', 0)
        
        io_text = f"Lectura: {read_mb:.1f} MB ({read_count} ops), Escritura: {write_mb:.1f} MB ({write_count} ops)"
        self.disk_io_label.setText(f"I/O de Disco: {io_text}")
        
    def update_network_info(self, network_info):
        """Actualizar información de red"""
        interfaces = network_info.get('interfaces', [])
        # Solo mostrar interfaces principales
        main_interfaces = [iface for iface in interfaces if not iface['name'].startswith('lo')]
        
        self.network_table.setRowCount(len(main_interfaces))
        
        for row, interface in enumerate(main_interfaces):
            # Nombre de interfaz
            name_item = QTableWidgetItem(interface['name'])
            self.network_table.setItem(row, 0, name_item)
            
            # Estado
            state = "Activo" if interface['is_up'] else "Inactivo"
            state_item = QTableWidgetItem(state)
            state_item.setTextAlignment(Qt.AlignCenter)
            
            if interface['is_up']:
                state_item.setBackground(QColor(200, 255, 200))
            else:
                state_item.setBackground(QColor(255, 255, 200))
                
            self.network_table.setItem(row, 1, state_item)
            
            # Direcciones IP
            ip_addresses = []
            for addr in interface['addresses']:
                if addr['family'] in ['AF_INET', 'AF_INET6']:
                    ip_addresses.append(addr['address'])
                    
            ip_item = QTableWidgetItem(', '.join(ip_addresses) if ip_addresses else "Sin IP")
            self.network_table.setItem(row, 2, ip_item)
            
            # Estadísticas
            speed = interface.get('speed', 0)
            mtu = interface.get('mtu', 0)
            stats_text = f"Velocidad: {speed} Mbps, MTU: {mtu}" if speed > 0 else f"MTU: {mtu}"
            stats_item = QTableWidgetItem(stats_text)
            self.network_table.setItem(row, 3, stats_item)
            
        # Estadísticas globales
        bytes_sent = network_info.get('bytes_sent', 0) / (1024**2)
        bytes_recv = network_info.get('bytes_recv', 0) / (1024**2)
        packets_sent = network_info.get('packets_sent', 0)
        packets_recv = network_info.get('packets_recv', 0)
        
        stats_text = f"Enviado: {bytes_sent:.1f} MB ({packets_sent} paquetes), Recibido: {bytes_recv:.1f} MB ({packets_recv} paquetes)"
        self.network_stats_label.setText(f"Estadísticas de Red: {stats_text}")
        
    def update_uptime_info(self, uptime_info):
        """Actualizar información de uptime"""
        self.labels['uptime'].setText(uptime_info.get('uptime_formatted', 'Unknown'))
        self.labels['boot_time'].setText(uptime_info.get('boot_datetime', 'Unknown'))
        
    def update_gpu_info(self, gpu_info):
        """Actualizar información de GPU"""
        gpus = gpu_info.get('gpus', [])
        gpu_text = gpus[0] if gpus else "No disponible"
        self.labels['gpu_info'].setText(gpu_text)
        
    def update_users_info(self, users_info):
        """Actualizar información de usuarios"""
        user_count = users_info.get('user_count', 0)
        users = users_info.get('connected_users', [])
        
        if user_count > 0:
            user_names = [user['name'] for user in users]
            unique_users = list(set(user_names))
            users_text = f"{user_count} sesiones ({', '.join(unique_users)})"
        else:
            users_text = "Ninguno"
            
        self.labels['users'].setText(users_text)
        
    def on_theme_changed(self, theme):
        """Manejar cambio de tema"""
        pass