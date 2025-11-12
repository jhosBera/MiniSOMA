# -*- coding: utf-8 -*-
"""
Módulo de Gestión de Procesos
Permite ver, monitorear y gestionar los procesos del sistema
"""

import psutil
import signal
import os
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                           QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                           QMessageBox, QHeaderView, QProgressBar, QGroupBox,
                           QComboBox, QSpinBox, QCheckBox)
from PyQt5.QtCore import QTimer, Qt, QThread, pyqtSignal, QSortFilterProxyModel
from PyQt5.QtGui import QFont, QColor, QPalette


class ProcessUpdateThread(QThread):
    """Hilo para actualizar información de procesos en segundo plano"""
    processes_updated = pyqtSignal(list)
    
    def __init__(self):
        super().__init__()
        self.running = True
        
    def run(self):
        """Obtener información de procesos"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 
                                           'status', 'create_time', 'username']):
                try:
                    proc_info = proc.info
                    processes.append({
                        'pid': proc_info['pid'],
                        'name': proc_info['name'] or 'N/A',
                        'cpu_percent': proc_info['cpu_percent'] or 0.0,
                        'memory_percent': proc_info['memory_percent'] or 0.0,
                        'status': proc_info['status'],
                        'username': proc_info['username'] or 'N/A'
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            psutil.process_iter.cache_clear()        
            # Ordenar por uso de CPU descendente
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
            self.processes_updated.emit(processes)
            
        except Exception as e:
            print(f"Error al obtener procesos: {str(e)}")
            
    def stop(self):
        """Detener el hilo"""
        self.running = False


class ProcessesTab(QWidget):
    """Pestaña de gestión de procesos"""
    
    def __init__(self):
        super().__init__()
        self.processes = []
        self.filtered_processes = []
        self.update_thread = None
        
        # Configuración
        self.auto_update = False
        self.update_interval = 3000  # 3 segundos
        
        self.init_ui()
        self.setup_timer()
        
    def init_ui(self):
        """Inicializar la interfaz de usuario"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        # Crear controles superiores
        self.create_controls(layout)
        
        # Crear tabla de procesos
        self.create_process_table(layout)
        
        # Crear controles inferiores
        self.create_bottom_controls(layout)
        
    def create_controls(self, layout):
        """Crear controles superiores"""
        controls_group = QGroupBox("Controles")
        controls_layout = QHBoxLayout(controls_group)
        
        # Búsqueda
        search_label = QLabel("Buscar:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Filtrar por nombre de proceso...")
        self.search_input.textChanged.connect(self.filter_processes)
        
        # Actualización automática
        self.auto_update_checkbox = QCheckBox("Actualización automática")
        self.auto_update_checkbox.setChecked(True)
        self.auto_update_checkbox.toggled.connect(self.toggle_auto_update)
        
        # Intervalo de actualización
        interval_label = QLabel("Intervalo (seg):")
        self.interval_spinbox = QSpinBox()
        self.interval_spinbox.setRange(1, 60)
        self.interval_spinbox.setValue(3)
        self.interval_spinbox.valueChanged.connect(self.change_update_interval)
        
        # Botón actualizar manual
        self.refresh_button = QPushButton("🔄 Actualizar")
        self.refresh_button.clicked.connect(self.update_data)
        
        # Agregar al layout
        controls_layout.addWidget(search_label)
        controls_layout.addWidget(self.search_input)
        controls_layout.addStretch()
        controls_layout.addWidget(self.auto_update_checkbox)
        controls_layout.addWidget(interval_label)
        controls_layout.addWidget(self.interval_spinbox)
        controls_layout.addWidget(self.refresh_button)
        
        layout.addWidget(controls_group)
        
    def create_process_table(self, layout):
        """Crear tabla de procesos"""
        table_group = QGroupBox("Procesos del Sistema")
        table_layout = QVBoxLayout(table_group)
        
        # Información superior
        info_layout = QHBoxLayout()
        self.process_count_label = QLabel("Total de procesos: 0")
        self.process_count_label.setFont(QFont("Arial", 10, QFont.Bold))
        
        info_layout.addWidget(self.process_count_label)
        info_layout.addStretch()
        
        table_layout.addLayout(info_layout)
        
        # Tabla
        self.process_table = QTableWidget()
        self.process_table.setColumnCount(6)
        self.process_table.setHorizontalHeaderLabels([
            "PID", "Nombre del Proceso", "% CPU", "% Memoria", "Estado", "Usuario"
        ])
        
        # Configurar tabla
        header = self.process_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # PID
        header.setSectionResizeMode(1, QHeaderView.Stretch)           # Nombre
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # CPU
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Memoria
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Estado
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Usuario
        
        # Configurar selección
        self.process_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.process_table.setAlternatingRowColors(True)
        self.process_table.setSortingEnabled(True)
        
        table_layout.addWidget(self.process_table)
        layout.addWidget(table_group)
        
    def create_bottom_controls(self, layout):
        """Crear controles inferiores"""
        controls_group = QGroupBox("Acciones")
        controls_layout = QHBoxLayout(controls_group)
        
        # Botones de acción
        self.end_process_button = QPushButton("🛑 Terminar Proceso")
        self.end_process_button.clicked.connect(self.end_process)
        self.end_process_button.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
        """)
        
        self.kill_process_button = QPushButton("⚠️ Forzar Cierre")
        self.kill_process_button.clicked.connect(self.kill_process)
        self.kill_process_button.setStyleSheet("""
            QPushButton {
                background-color: #fd7e14;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e8661d;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
        """)
        
        self.process_info_button = QPushButton("ℹ️ Información")
        self.process_info_button.clicked.connect(self.show_process_info)
        
        # Estado
        self.status_label = QLabel("Selecciona un proceso para ver las acciones disponibles")
        
        controls_layout.addWidget(self.end_process_button)
        controls_layout.addWidget(self.kill_process_button)
        controls_layout.addWidget(self.process_info_button)
        controls_layout.addStretch()
        controls_layout.addWidget(self.status_label)
        
        layout.addWidget(controls_group)
        
        # Conectar señal de selección
        self.process_table.itemSelectionChanged.connect(self.on_selection_changed)
        
        # Deshabilitar botones inicialmente
        self.update_button_states()
        
    def setup_timer(self):
        """Configurar timer de actualización"""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_data)
        if self.auto_update:
            self.timer.start(self.update_interval)
            
    def toggle_auto_update(self, enabled):
        """Activar/desactivar actualización automática"""
        self.auto_update = enabled
        if enabled:
            self.timer.start(self.update_interval)
        else:
            self.timer.stop()
            
    def change_update_interval(self, value):
        """Cambiar intervalo de actualización"""
        self.update_interval = value * 1000  # Convertir a milisegundos
        if self.auto_update:
            self.timer.start(self.update_interval)
            
    def update_data(self):
        """Actualizar datos de procesos"""
        if self.update_thread and self.update_thread.isRunning():
            return
            
        self.update_thread = ProcessUpdateThread()
        self.update_thread.processes_updated.connect(self.update_process_table)
        self.update_thread.start()
        
        self.status_label.setText("Actualizando procesos...")
        
    def update_process_table(self, processes):
        """Actualizar tabla con nuevos datos de procesos"""
        self.processes = processes
        self.filter_processes()  # Aplicar filtro actual
        
        self.status_label.setText(f"Última actualización: {psutil.boot_time()}")
        
    def filter_processes(self):
        """Filtrar procesos por término de búsqueda"""
        search_term = self.search_input.text().lower()
        
        if not search_term:
            self.filtered_processes = self.processes
        else:
            self.filtered_processes = [
                proc for proc in self.processes
                if search_term in proc['name'].lower()
            ]
            
        self.populate_table()
        
    def populate_table(self):
        """Poblar la tabla con procesos filtrados"""
        self.process_table.setRowCount(len(self.filtered_processes))
        
        for row, process in enumerate(self.filtered_processes):
            # PID
            pid_item = QTableWidgetItem(str(process['pid']))
            pid_item.setTextAlignment(Qt.AlignCenter)
            self.process_table.setItem(row, 0, pid_item)
            
            # Nombre del proceso
            name_item = QTableWidgetItem(process['name'])
            self.process_table.setItem(row, 1, name_item)
            
            # CPU %
            cpu_item = QTableWidgetItem(f"{process['cpu_percent']:.1f}%")
            cpu_item.setTextAlignment(Qt.AlignCenter)
            
            # Colorear según uso de CPU
            cpu_percent = process['cpu_percent']
            if cpu_percent > 50:
                cpu_item.setBackground(QColor(255, 200, 200))  # Rojo claro
            elif cpu_percent > 20:
                cpu_item.setBackground(QColor(255, 255, 200))  # Amarillo claro
                
            self.process_table.setItem(row, 2, cpu_item)
            
            # Memoria %
            mem_item = QTableWidgetItem(f"{process['memory_percent']:.1f}%")
            mem_item.setTextAlignment(Qt.AlignCenter)
            
            # Colorear según uso de memoria
            mem_percent = process['memory_percent']
            if mem_percent > 10:
                mem_item.setBackground(QColor(200, 255, 200))  # Verde claro
                
            self.process_table.setItem(row, 3, mem_item)
            
            # Estado
            status_item = QTableWidgetItem(process['status'])
            status_item.setTextAlignment(Qt.AlignCenter)
            self.process_table.setItem(row, 4, status_item)
            
            # Usuario
            user_item = QTableWidgetItem(process['username'])
            user_item.setTextAlignment(Qt.AlignCenter)
            self.process_table.setItem(row, 5, user_item)
            
        # Actualizar contador
        self.process_count_label.setText(f"Total de procesos: {len(self.filtered_processes)}")
        #process_count_label.setText(len(self.filtered_processes))
        
                
    def on_selection_changed(self):
        """Manejar cambio de selección en la tabla"""
        self.update_button_states()
        
    def update_button_states(self):
        """Actualizar estado de botones según selección"""
        has_selection = len(self.process_table.selectedItems()) > 0
        
        self.end_process_button.setEnabled(has_selection)
        self.kill_process_button.setEnabled(has_selection)
        self.process_info_button.setEnabled(has_selection)
        
        if has_selection:
            selected_pid = self.get_selected_pid()
            self.status_label.setText(f"Proceso seleccionado: PID {selected_pid}")
        else:
            self.status_label.setText("Selecciona un proceso para ver las acciones disponibles")
            
    def get_selected_pid(self):
        """Obtener PID del proceso seleccionado"""
        current_row = self.process_table.currentRow()
        if current_row >= 0:
            pid_item = self.process_table.item(current_row, 0)
            if pid_item:
                return int(pid_item.text())
        return None
        
    def end_process(self):
        """Terminar proceso seleccionado (SIGTERM)"""
        pid = self.get_selected_pid()
        if not pid:
            return
            
        # Confirmar acción
        reply = QMessageBox.question(
            self, 
            "Confirmar acción",
            f"¿Estás seguro de que quieres terminar el proceso PID {pid}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                process = psutil.Process(pid)
                process.terminate()
                
                self.status_label.setText(f"Proceso PID {pid} terminado correctamente")
                QMessageBox.information(self, "Éxito", f"Proceso PID {pid} terminado correctamente")
                
                # Actualizar tabla después de un breve retraso
                QTimer.singleShot(1000, self.update_data)
                
            except psutil.NoSuchProcess:
                QMessageBox.warning(self, "Error", f"El proceso PID {pid} ya no existe")
            except psutil.AccessDenied:
                QMessageBox.warning(self, "Error", f"Sin permisos para terminar el proceso PID {pid}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error al terminar proceso: {str(e)}")
                
    def kill_process(self):
        """Forzar cierre del proceso seleccionado (SIGKILL)"""
        pid = self.get_selected_pid()
        if not pid:
            return
            
        # Confirmar acción con advertencia
        reply = QMessageBox.warning(
            self,
            "⚠️ Confirmar acción peligrosa",
            f"¿Estás seguro de que quieres FORZAR el cierre del proceso PID {pid}?\n\n"
            "Esta acción terminará el proceso inmediatamente sin permitir "
            "que guarde datos o cierre correctamente.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                process = psutil.Process(pid)
                process.kill()
                
                self.status_label.setText(f"Proceso PID {pid} terminado forzosamente")
                QMessageBox.information(self, "Éxito", f"Proceso PID {pid} terminado forzosamente")
                
                # Actualizar tabla después de un breve retraso
                QTimer.singleShot(1000, self.update_data)
                
            except psutil.NoSuchProcess:
                QMessageBox.warning(self, "Error", f"El proceso PID {pid} ya no existe")
            except psutil.AccessDenied:
                QMessageBox.warning(self, "Error", f"Sin permisos para terminar el proceso PID {pid}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error al terminar proceso: {str(e)}")
                
    def show_process_info(self):
        """Mostrar información detallada del proceso seleccionado"""
        pid = self.get_selected_pid()
        if not pid:
            return
            
        try:
            process = psutil.Process(pid)
            
            # Obtener información detallada
            info = []
            info.append(f"<h3>Información del Proceso PID {pid}</h3>")
            info.append(f"<b>Nombre:</b> {process.name()}")
            info.append(f"<b>Línea de comando:</b> {' '.join(process.cmdline()) if process.cmdline() else 'N/A'}")
            info.append(f"<b>Estado:</b> {process.status()}")
            info.append(f"<b>Usuario:</b> {process.username()}")
            info.append(f"<b>Proceso padre PID:</b> {process.ppid()}")
            info.append(f"<b>Tiempo de creación:</b> {process.create_time()}")
            
            # Información de memoria
            memory_info = process.memory_info()
            info.append(f"<b>Memoria RSS:</b> {memory_info.rss / 1024 / 1024:.2f} MB")
            info.append(f"<b>Memoria VMS:</b> {memory_info.vms / 1024 / 1024:.2f} MB")
            
            # Información de CPU
            info.append(f"<b>% CPU:</b> {process.cpu_percent():.2f}%")
            info.append(f"<b>Número de hilos:</b> {process.num_threads()}")
            
            # Archivos abiertos (limitado)
            try:
                open_files = process.open_files()
                if open_files:
                    info.append(f"<b>Archivos abiertos:</b> {len(open_files)}")
                else:
                    info.append(f"<b>Archivos abiertos:</b> 0")
            except psutil.AccessDenied:
                info.append(f"<b>Archivos abiertos:</b> Sin permisos")
            
            info_text = "<br>".join(info)
            
            QMessageBox.information(self, f"Información del Proceso", info_text)
            
        except psutil.NoSuchProcess:
            QMessageBox.warning(self, "Error", f"El proceso PID {pid} ya no existe")
        except psutil.AccessDenied:
            QMessageBox.warning(self, "Error", f"Sin permisos para acceder al proceso PID {pid}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al obtener información: {str(e)}")
            
    def on_theme_changed(self, theme):
        """Manejar cambio de tema"""
        # Aplicar estilos específicos del tema si es necesario
        pass