# -*- coding: utf-8 -*-
"""
Módulo de Gestión de Servicios systemd
Permite listar, iniciar, detener, habilitar y deshabilitar servicios del sistema
"""

import subprocess
import re
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                           QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                           QMessageBox, QHeaderView, QGroupBox, QComboBox,
                           QCheckBox, QProgressBar, QTextEdit, QSplitter,
                           QFrame)
from PyQt5.QtCore import QTimer, Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QIcon


class ServiceInfo:
    """Clase para almacenar información de servicios"""
    def __init__(self, name, loaded, active, sub, description):
        self.name = name
        self.loaded = loaded
        self.active = active
        self.sub = sub
        self.description = description
        self.enabled = None  # Se carga por separado


class ServiceManagerThread(QThread):
    """Hilo para gestionar servicios del sistema"""
    services_updated = pyqtSignal(list)
    operation_completed = pyqtSignal(str, bool, str)  # operation, success, message
    
    def __init__(self, operation=None, service_name=None):
        super().__init__()
        self.operation = operation
        self.service_name = service_name
        
    def run(self):
        """Ejecutar operación"""
        if self.operation == 'list_services':
            self.list_services()
        elif self.operation in ['start', 'stop', 'enable', 'disable', 'restart']:
            self.manage_service()
            
    def list_services(self):
        """Listar todos los servicios del sistema"""
        try:
            # Obtener lista de servicios
            cmd = ['systemctl', 'list-units', '--type=service', '--all', '--no-pager', '--plain']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            services = []
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                
                # Parsear la salida
                for line in lines[1:]:  # Saltar la primera línea (encabezado)
                    if line.strip() and not line.startswith('UNIT'):
                        parts = line.split()
                        if len(parts) >= 4:
                            name = parts[0]
                            loaded = parts[1]
                            active = parts[2] 
                            sub = parts[3]
                            description = ' '.join(parts[4:]) if len(parts) > 4 else ''
                            
                            # Solo servicios .service
                            if name.endswith('.service'):
                                service = ServiceInfo(name, loaded, active, sub, description)
                                services.append(service)
                
                # Obtener estado de habilitado para cada servicio
                self.get_enabled_status(services)
                
            self.services_updated.emit(services)
            
        except subprocess.TimeoutExpired:
            self.services_updated.emit([])
            print("Timeout al obtener lista de servicios")
        except Exception as e:
            self.services_updated.emit([])
            print(f"Error al obtener servicios: {str(e)}")
            
    def get_enabled_status(self, services):
        """Obtener estado de habilitado para los servicios"""
        try:
            # Obtener todos los servicios habilitados
            cmd = ['systemctl', 'list-unit-files', '--type=service', '--no-pager', '--plain']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
            
            enabled_services = {}
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if line.strip() and not line.startswith('UNIT'):
                        parts = line.split()
                        if len(parts) >= 2:
                            service_name = parts[0]
                            state = parts[1]
                            enabled_services[service_name] = state
                            
            # Actualizar servicios con información de habilitado
            for service in services:
                service.enabled = enabled_services.get(service.name, 'unknown')
                
        except Exception as e:
            print(f"Error al obtener estado de habilitado: {str(e)}")
            # Dejar todos como unknown
            for service in services:
                service.enabled = 'unknown'
                
    def manage_service(self):
        """Gestionar servicio (iniciar, detener, etc.)"""
        try:
            if not self.service_name:
                self.operation_completed.emit(self.operation, False, "Nombre de servicio no especificado")
                return
                
            cmd = ['systemctl', self.operation, self.service_name]
            
            # Para operaciones que requieren privilegios, usar pkexec si está disponible
            if self.operation in ['start', 'stop', 'enable', 'disable', 'restart']:
                # Intentar con pkexec primero
                try:
                    cmd = ['pkexec'] + cmd
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                except FileNotFoundError:
                    # Si pkexec no está disponible, intentar con sudo
                    cmd = ['sudo'] + cmd[1:]  # Quitar pkexec y agregar sudo
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            else:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                
            if result.returncode == 0:
                self.operation_completed.emit(
                    self.operation, 
                    True, 
                    f"Operación '{self.operation}' completada exitosamente para {self.service_name}"
                )
            else:
                error_msg = result.stderr.strip() if result.stderr else "Error desconocido"
                self.operation_completed.emit(
                    self.operation,
                    False,
                    f"Error en operación '{self.operation}': {error_msg}"
                )
                
        except subprocess.TimeoutExpired:
            self.operation_completed.emit(
                self.operation,
                False,
                f"Timeout en operación '{self.operation}' para {self.service_name}"
            )
        except Exception as e:
            self.operation_completed.emit(
                self.operation,
                False,
                f"Error en operación '{self.operation}': {str(e)}"
            )


class ServicesTab(QWidget):
    """Pestaña de gestión de servicios systemd"""
    
    def __init__(self):
        super().__init__()
        self.services = []
        self.filtered_services = []
        
        self.init_ui()
        self.setup_timer()
        
    def init_ui(self):
        """Inicializar interfaz de usuario"""
        layout = QVBoxLayout(self)
        
        # Crear splitter principal
        splitter = QSplitter(Qt.Vertical)
        
        # Panel superior: controles y tabla
        top_widget = QWidget()
        self.create_main_panel(top_widget)
        splitter.addWidget(top_widget)
        
        # Panel inferior: detalles del servicio
        bottom_widget = QWidget()
        self.create_details_panel(bottom_widget)
        splitter.addWidget(bottom_widget)
        
        # Configurar splitter
        splitter.setSizes([500, 200])
        layout.addWidget(splitter)
        
    def create_main_panel(self, parent):
        """Crear panel principal con controles y tabla"""
        layout = QVBoxLayout(parent)
        
        # Crear controles superiores
        self.create_controls(layout)
        
        # Crear tabla de servicios
        self.create_services_table(layout)
        
        # Crear controles inferiores
        self.create_action_controls(layout)
        
    def create_controls(self, layout):
        """Crear controles superiores"""
        controls_group = QGroupBox("Filtros y Controles")
        controls_layout = QHBoxLayout(controls_group)
        
        # Búsqueda
        search_label = QLabel("Buscar:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Filtrar por nombre de servicio...")
        self.search_input.textChanged.connect(self.filter_services)
        
        # Filtro por estado
        state_label = QLabel("Estado:")
        self.state_filter = QComboBox()
        self.state_filter.addItems(['Todos', 'Activo', 'Inactivo', 'Fallido', 'Habilitado', 'Deshabilitado'])
        self.state_filter.currentTextChanged.connect(self.filter_services)
        
        # Solo servicios del usuario
        self.user_services_checkbox = QCheckBox("Solo servicios de usuario")
        self.user_services_checkbox.toggled.connect(self.toggle_user_services)
        
        # Botón actualizar
        self.refresh_button = QPushButton("🔄 Actualizar")
        self.refresh_button.clicked.connect(self.update_data)
        
        # Agregar al layout
        controls_layout.addWidget(search_label)
        controls_layout.addWidget(self.search_input)
        controls_layout.addWidget(state_label)
        controls_layout.addWidget(self.state_filter)
        controls_layout.addWidget(self.user_services_checkbox)
        controls_layout.addStretch()
        controls_layout.addWidget(self.refresh_button)
        
        layout.addWidget(controls_group)
        
    def create_services_table(self, layout):
        """Crear tabla de servicios"""
        table_group = QGroupBox("Servicios del Sistema")
        table_layout = QVBoxLayout(table_group)
        
        # Información superior
        info_layout = QHBoxLayout()
        self.service_count_label = QLabel("Total de servicios: 0")
        self.service_count_label.setFont(QFont("Arial", 10, QFont.Bold))
        
        info_layout.addWidget(self.service_count_label)
        info_layout.addStretch()
        
        table_layout.addLayout(info_layout)
        
        # Tabla
        self.services_table = QTableWidget()
        self.services_table.setColumnCount(6)
        self.services_table.setHorizontalHeaderLabels([
            "Nombre del Servicio", "Cargado", "Activo", "Sub-estado", "Habilitado", "Descripción"
        ])
        
        # Configurar tabla
        header = self.services_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # Nombre
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Cargado
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Activo
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Sub-estado
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Habilitado
        header.setSectionResizeMode(5, QHeaderView.Stretch)           # Descripción
        
        # Configurar selección
        self.services_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.services_table.setAlternatingRowColors(True)
        self.services_table.setSortingEnabled(True)
        
        # Conectar selección
        self.services_table.itemSelectionChanged.connect(self.on_service_selected)
        
        table_layout.addWidget(self.services_table)
        layout.addWidget(table_group)
        
    def create_action_controls(self, layout):
        """Crear controles de acción"""
        controls_group = QGroupBox("Acciones del Servicio")
        controls_layout = QHBoxLayout(controls_group)
        
        # Botones de acción
        self.start_button = QPushButton("▶️ Iniciar")
        self.start_button.clicked.connect(self.start_service)
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
        """)
        
        self.stop_button = QPushButton("⏹️ Detener")
        self.stop_button.clicked.connect(self.stop_service)
        self.stop_button.setStyleSheet("""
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
        
        self.restart_button = QPushButton("🔄 Reiniciar")
        self.restart_button.clicked.connect(self.restart_service)
        self.restart_button.setStyleSheet("""
            QPushButton {
                background-color: #ffc107;
                color: black;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e0a800;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
        """)
        
        self.enable_button = QPushButton("✅ Habilitar")
        self.enable_button.clicked.connect(self.enable_service)
        
        self.disable_button = QPushButton("❌ Deshabilitar")
        self.disable_button.clicked.connect(self.disable_service)
        
        # Status
        self.status_label = QLabel("Selecciona un servicio para ver las acciones disponibles")
        
        # Agregar botones
        controls_layout.addWidget(self.start_button)
        controls_layout.addWidget(self.stop_button)
        controls_layout.addWidget(self.restart_button)
        controls_layout.addWidget(self.enable_button)
        controls_layout.addWidget(self.disable_button)
        controls_layout.addStretch()
        controls_layout.addWidget(self.status_label)
        
        layout.addWidget(controls_group)
        
        # Deshabilitar botones inicialmente
        self.update_button_states()
        
    def create_details_panel(self, parent):
        """Crear panel de detalles del servicio"""
        layout = QVBoxLayout(parent)
        
        details_group = QGroupBox("Detalles del Servicio")
        details_layout = QVBoxLayout(details_group)
        
        # Información del servicio seleccionado
        self.service_details_text = QTextEdit()
        self.service_details_text.setReadOnly(True)
        self.service_details_text.setMaximumHeight(150)
        self.service_details_text.setPlaceholderText("Selecciona un servicio para ver sus detalles...")
        
        details_layout.addWidget(self.service_details_text)
        layout.addWidget(details_group)
        
    def setup_timer(self):
        """Configurar timer de actualización"""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_data)
        self.timer.start(10000)  # Actualizar cada 10 segundos
        
        # Cargar datos inicialmente
        self.update_data()
        
    def toggle_user_services(self, enabled):
        """Alternar entre servicios de sistema y usuario"""
        # Por ahora solo mostramos servicios del sistema
        # En el futuro se podría implementar --user para servicios de usuario
        self.update_data()
        
    def update_data(self):
        """Actualizar datos de servicios"""
        self.status_label.setText("Cargando servicios...")
        self.refresh_button.setEnabled(False)
        
        self.service_thread = ServiceManagerThread('list_services')
        self.service_thread.services_updated.connect(self.update_services_table)
        self.service_thread.start()
        
    def update_services_table(self, services):
        """Actualizar tabla con nuevos datos de servicios"""
        self.services = services
        self.filter_services()
        
        self.status_label.setText(f"Servicios cargados: {len(services)}")
        self.refresh_button.setEnabled(True)
        
    def filter_services(self):
        """Filtrar servicios según criterios"""
        search_term = self.search_input.text().lower()
        state_filter = self.state_filter.currentText()
        
        filtered = self.services
        
        # Filtrar por búsqueda
        if search_term:
            filtered = [s for s in filtered if search_term in s.name.lower() or search_term in s.description.lower()]
            
        # Filtrar por estado
        if state_filter != 'Todos':
            if state_filter == 'Activo':
                filtered = [s for s in filtered if s.active == 'active']
            elif state_filter == 'Inactivo':
                filtered = [s for s in filtered if s.active == 'inactive']
            elif state_filter == 'Fallido':
                filtered = [s for s in filtered if s.active == 'failed']
            elif state_filter == 'Habilitado':
                filtered = [s for s in filtered if s.enabled == 'enabled']
            elif state_filter == 'Deshabilitado':
                filtered = [s for s in filtered if s.enabled == 'disabled']
                
        self.filtered_services = filtered
        self.populate_table()
        
    def populate_table(self):
        """Poblar tabla con servicios filtrados"""
        self.services_table.setRowCount(len(self.filtered_services))
        
        for row, service in enumerate(self.filtered_services):
            # Nombre del servicio
            name_item = QTableWidgetItem(service.name)
            self.services_table.setItem(row, 0, name_item)
            
            # Cargado
            loaded_item = QTableWidgetItem(service.loaded)
            loaded_item.setTextAlignment(Qt.AlignCenter)
            if service.loaded != 'loaded':
                loaded_item.setBackground(QColor(255, 200, 200))
            self.services_table.setItem(row, 1, loaded_item)
            
            # Activo
            active_item = QTableWidgetItem(service.active)
            active_item.setTextAlignment(Qt.AlignCenter)
            
            # Colorear según estado activo
            if service.active == 'active':
                active_item.setBackground(QColor(200, 255, 200))  # Verde claro
            elif service.active == 'failed':
                active_item.setBackground(QColor(255, 200, 200))  # Rojo claro
            elif service.active == 'inactive':
                active_item.setBackground(QColor(255, 255, 200))  # Amarillo claro
                
            self.services_table.setItem(row, 2, active_item)
            
            # Sub-estado
            sub_item = QTableWidgetItem(service.sub)
            sub_item.setTextAlignment(Qt.AlignCenter)
            self.services_table.setItem(row, 3, sub_item)
            
            # Habilitado
            enabled_item = QTableWidgetItem(service.enabled)
            enabled_item.setTextAlignment(Qt.AlignCenter)
            
            if service.enabled == 'enabled':
                enabled_item.setBackground(QColor(200, 255, 200))  # Verde claro
            elif service.enabled == 'disabled':
                enabled_item.setBackground(QColor(255, 255, 200))  # Amarillo claro
                
            self.services_table.setItem(row, 4, enabled_item)
            
            # Descripción
            desc_item = QTableWidgetItem(service.description)
            self.services_table.setItem(row, 5, desc_item)
            
        # Actualizar contador
        self.service_count_label.setText(f"Total de servicios: {len(self.filtered_services)}")
        
    def on_service_selected(self):
        """Manejar selección de servicio"""
        self.update_button_states()
        self.update_service_details()
        
    def update_button_states(self):
        """Actualizar estado de botones según servicio seleccionado"""
        has_selection = len(self.services_table.selectedItems()) > 0
        service = self.get_selected_service()
        
        if has_selection and service:
            # Habilitar/deshabilitar botones según estado del servicio
            self.start_button.setEnabled(service.active != 'active')
            self.stop_button.setEnabled(service.active == 'active')
            self.restart_button.setEnabled(service.active == 'active')
            self.enable_button.setEnabled(service.enabled != 'enabled')
            self.disable_button.setEnabled(service.enabled == 'enabled')
            
            self.status_label.setText(f"Servicio seleccionado: {service.name}")
        else:
            # Deshabilitar todos los botones
            for button in [self.start_button, self.stop_button, self.restart_button, 
                          self.enable_button, self.disable_button]:
                button.setEnabled(False)
                
            self.status_label.setText("Selecciona un servicio para ver las acciones disponibles")
            
    def get_selected_service(self):
        """Obtener servicio seleccionado"""
        current_row = self.services_table.currentRow()
        if 0 <= current_row < len(self.filtered_services):
            return self.filtered_services[current_row]
        return None
        
    def update_service_details(self):
        """Actualizar detalles del servicio seleccionado"""
        service = self.get_selected_service()
        
        if service:
            details = []
            details.append(f"Nombre: {service.name}")
            details.append(f"Descripción: {service.description}")
            details.append(f"Estado de carga: {service.loaded}")
            details.append(f"Estado activo: {service.active}")
            details.append(f"Sub-estado: {service.sub}")
            details.append(f"Habilitado: {service.enabled}")
            
            self.service_details_text.setText('\n'.join(details))
        else:
            self.service_details_text.setText("Selecciona un servicio para ver sus detalles...")
            
    def execute_service_operation(self, operation):
        """Ejecutar operación en servicio"""
        service = self.get_selected_service()
        if not service:
            return
            
        # Confirmar operaciones peligrosas
        if operation in ['stop', 'disable']:
            reply = QMessageBox.question(
                self,
                "Confirmar acción",
                f"¿Estás seguro de que quieres {operation} el servicio {service.name}?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if reply != QMessageBox.Yes:
                return
                
        self.status_label.setText(f"Ejecutando {operation} en {service.name}...")
        
        # Deshabilitar botones durante la operación
        for button in [self.start_button, self.stop_button, self.restart_button,
                      self.enable_button, self.disable_button]:
            button.setEnabled(False)
            
        self.operation_thread = ServiceManagerThread(operation, service.name)
        self.operation_thread.operation_completed.connect(self.on_operation_completed)
        self.operation_thread.start()
        
    def start_service(self):
        """Iniciar servicio"""
        self.execute_service_operation('start')
        
    def stop_service(self):
        """Detener servicio"""
        self.execute_service_operation('stop')
        
    def restart_service(self):
        """Reiniciar servicio"""
        self.execute_service_operation('restart')
        
    def enable_service(self):
        """Habilitar servicio"""
        self.execute_service_operation('enable')
        
    def disable_service(self):
        """Deshabilitar servicio"""
        self.execute_service_operation('disable')
        
    def on_operation_completed(self, operation, success, message):
        """Manejar finalización de operación"""
        if success:
            QMessageBox.information(self, "Éxito", message)
            
            # Actualizar datos después de un breve retraso
            QTimer.singleShot(2000, self.update_data)
        else:
            QMessageBox.warning(self, "Error", message)
            
        self.status_label.setText(message)
        self.update_button_states()
        
    def on_theme_changed(self, theme):
        """Manejar cambio de tema"""
        pass