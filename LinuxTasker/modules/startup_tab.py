# -*- coding: utf-8 -*-
"""
Módulo de Gestión de Programas de Inicio Automático
Gestiona aplicaciones que se ejecutan al inicio del sistema y sesión
"""

import os
import glob
import subprocess
import configparser
from pathlib import Path
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                           QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                           QMessageBox, QHeaderView, QGroupBox, QComboBox,
                           QCheckBox, QTextEdit, QSplitter, QFrame, QFileDialog,
                           QTabWidget)
from PyQt5.QtCore import QTimer, Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QIcon


class StartupEntry:
    """Clase para representar una entrada de inicio automático"""
    def __init__(self, name, command, enabled, entry_type, path, description=""):
        self.name = name
        self.command = command
        self.enabled = enabled
        self.entry_type = entry_type  # 'desktop', 'systemd_user', 'systemd_system'
        self.path = path
        self.description = description


class StartupManagerThread(QThread):
    """Hilo para gestionar programas de inicio automático"""
    entries_updated = pyqtSignal(list)
    operation_completed = pyqtSignal(str, bool, str)
    
    def __init__(self, operation=None, entry=None, new_state=None):
        super().__init__()
        self.operation = operation
        self.entry = entry
        self.new_state = new_state
        
    def run(self):
        """Ejecutar operación"""
        if self.operation == 'scan_startup':
            self.scan_startup_entries()
        elif self.operation == 'toggle_entry':
            self.toggle_startup_entry()
            
    def scan_startup_entries(self):
        """Escanear todas las entradas de inicio automático"""
        entries = []
        
        # 1. Archivos .desktop del sistema
        entries.extend(self.scan_desktop_files('/etc/xdg/autostart/', 'system'))
        
        # 2. Archivos .desktop del usuario
        user_autostart = os.path.expanduser('~/.config/autostart/')
        entries.extend(self.scan_desktop_files(user_autostart, 'user'))
        
        # 3. Servicios systemd del usuario
        entries.extend(self.scan_systemd_user_services())
        
        # 4. Servicios systemd del sistema (solo los habilitados)
        entries.extend(self.scan_systemd_system_services())
        
        self.entries_updated.emit(entries)
        
    def scan_desktop_files(self, directory, source_type):
        """Escanear archivos .desktop en un directorio"""
        entries = []
        
        if not os.path.exists(directory):
            return entries
            
        try:
            desktop_files = glob.glob(os.path.join(directory, '*.desktop'))
            
            for desktop_file in desktop_files:
                try:
                    config = configparser.ConfigParser()
                    config.read(desktop_file, encoding='utf-8')
                    
                    if 'Desktop Entry' in config:
                        section = config['Desktop Entry']
                        
                        name = section.get('Name', os.path.basename(desktop_file))
                        command = section.get('Exec', '')
                        description = section.get('Comment', '')
                        
                        # Verificar si está habilitado
                        hidden = section.getboolean('Hidden', False)
                        x_gnome_autostart_enabled = section.getboolean('X-GNOME-Autostart-enabled', True)
                        
                        enabled = not hidden and x_gnome_autostart_enabled
                        
                        # Determinar el tipo
                        if source_type == 'user':
                            entry_type = 'desktop_user'
                        else:
                            entry_type = 'desktop_system'
                            
                        entry = StartupEntry(
                            name=name,
                            command=command,
                            enabled=enabled,
                            entry_type=entry_type,
                            path=desktop_file,
                            description=description
                        )
                        
                        entries.append(entry)
                        
                except Exception as e:
                    print(f"Error al procesar {desktop_file}: {str(e)}")
                    continue
                    
        except Exception as e:
            print(f"Error al escanear directorio {directory}: {str(e)}")
            
        return entries
        
    def scan_systemd_user_services(self):
        """Escanear servicios systemd del usuario"""
        entries = []
        
        try:
            # Obtener servicios habilitados del usuario
            cmd = ['systemctl', '--user', 'list-unit-files', '--type=service', '--state=enabled', '--no-pager', '--plain']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                
                for line in lines:
                    if line.strip() and not line.startswith('UNIT'):
                        parts = line.split()
                        if len(parts) >= 2 and parts[1] == 'enabled':
                            service_name = parts[0]
                            
                            # Obtener información del servicio
                            try:
                                show_cmd = ['systemctl', '--user', 'show', service_name, '--no-pager']
                                show_result = subprocess.run(show_cmd, capture_output=True, text=True, timeout=5)
                                
                                if show_result.returncode == 0:
                                    exec_start = ""
                                    description = ""
                                    
                                    for show_line in show_result.stdout.split('\n'):
                                        if show_line.startswith('ExecStart='):
                                            exec_start = show_line.split('=', 1)[1]
                                        elif show_line.startswith('Description='):
                                            description = show_line.split('=', 1)[1]
                                    
                                    entry = StartupEntry(
                                        name=service_name,
                                        command=exec_start,
                                        enabled=True,
                                        entry_type='systemd_user',
                                        path=service_name,
                                        description=description
                                    )
                                    
                                    entries.append(entry)
                                    
                            except subprocess.TimeoutExpired:
                                continue
                            except Exception as e:
                                print(f"Error al obtener info de {service_name}: {str(e)}")
                                continue
                                
        except Exception as e:
            print(f"Error al escanear servicios systemd usuario: {str(e)}")
            
        return entries
        
    def scan_systemd_system_services(self):
        """Escanear servicios systemd del sistema (solo algunos relevantes)"""
        entries = []
        
        # Lista de servicios comunes que afectan el inicio
        common_startup_services = [
            'NetworkManager.service',
            'bluetooth.service', 
            'cups.service',
            'ssh.service',
            'apache2.service',
            'nginx.service',
            'docker.service',
            'postgresql.service',
            'mysql.service',
            'firewalld.service',
        ]
        
        try:
            for service_name in common_startup_services:
                try:
                    # Verificar si el servicio existe y está habilitado
                    is_enabled_cmd = ['systemctl', 'is-enabled', service_name]
                    enabled_result = subprocess.run(is_enabled_cmd, capture_output=True, text=True, timeout=5)
                    
                    if enabled_result.returncode == 0 and enabled_result.stdout.strip() == 'enabled':
                        # Obtener información del servicio
                        show_cmd = ['systemctl', 'show', service_name, '--no-pager']
                        show_result = subprocess.run(show_cmd, capture_output=True, text=True, timeout=5)
                        
                        if show_result.returncode == 0:
                            exec_start = ""
                            description = ""
                            
                            for show_line in show_result.stdout.split('\n'):
                                if show_line.startswith('ExecStart='):
                                    exec_start = show_line.split('=', 1)[1]
                                elif show_line.startswith('Description='):
                                    description = show_line.split('=', 1)[1]
                            
                            entry = StartupEntry(
                                name=service_name,
                                command=exec_start,
                                enabled=True,
                                entry_type='systemd_system',
                                path=service_name,
                                description=description
                            )
                            
                            entries.append(entry)
                            
                except subprocess.TimeoutExpired:
                    continue
                except Exception:
                    continue  # Servicio no existe o no accesible
                    
        except Exception as e:
            print(f"Error al escanear servicios systemd sistema: {str(e)}")
            
        return entries
        
    def toggle_startup_entry(self):
        """Cambiar estado de una entrada de inicio automático"""
        if not self.entry:
            self.operation_completed.emit('toggle', False, "Entrada no especificada")
            return
            
        try:
            if self.entry.entry_type.startswith('desktop'):
                self.toggle_desktop_entry()
            elif self.entry.entry_type == 'systemd_user':
                self.toggle_systemd_user_entry()
            elif self.entry.entry_type == 'systemd_system':
                self.toggle_systemd_system_entry()
            else:
                self.operation_completed.emit('toggle', False, f"Tipo de entrada no soportado: {self.entry.entry_type}")
                
        except Exception as e:
            self.operation_completed.emit('toggle', False, f"Error al cambiar estado: {str(e)}")
            
    def toggle_desktop_entry(self):
        """Cambiar estado de entrada .desktop"""
        try:
            config = configparser.ConfigParser()
            config.read(self.entry.path, encoding='utf-8')
            
            if 'Desktop Entry' not in config:
                config.add_section('Desktop Entry')
                
            section = config['Desktop Entry']
            
            if self.new_state:
                # Habilitar
                section['Hidden'] = 'false'
                section['X-GNOME-Autostart-enabled'] = 'true'
            else:
                # Deshabilitar
                section['Hidden'] = 'true'
                section['X-GNOME-Autostart-enabled'] = 'false'
                
            # Para entradas del sistema, crear copia en directorio del usuario
            if self.entry.entry_type == 'desktop_system':
                user_autostart_dir = os.path.expanduser('~/.config/autostart/')
                os.makedirs(user_autostart_dir, exist_ok=True)
                
                user_file_path = os.path.join(user_autostart_dir, os.path.basename(self.entry.path))
                
                with open(user_file_path, 'w', encoding='utf-8') as f:
                    config.write(f)
                    
                self.operation_completed.emit(
                    'toggle', 
                    True, 
                    f"Entrada {self.entry.name} {'habilitada' if self.new_state else 'deshabilitada'} correctamente"
                )
            else:
                # Entrada del usuario, modificar directamente
                with open(self.entry.path, 'w', encoding='utf-8') as f:
                    config.write(f)
                    
                self.operation_completed.emit(
                    'toggle',
                    True,
                    f"Entrada {self.entry.name} {'habilitada' if self.new_state else 'deshabilitada'} correctamente"
                )
                
        except Exception as e:
            self.operation_completed.emit('toggle', False, f"Error al modificar archivo .desktop: {str(e)}")
            
    def toggle_systemd_user_entry(self):
        """Cambiar estado de servicio systemd del usuario"""
        try:
            if self.new_state:
                cmd = ['systemctl', '--user', 'enable', self.entry.path]
            else:
                cmd = ['systemctl', '--user', 'disable', self.entry.path]
                
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                self.operation_completed.emit(
                    'toggle',
                    True,
                    f"Servicio {self.entry.name} {'habilitado' if self.new_state else 'deshabilitado'} correctamente"
                )
            else:
                error_msg = result.stderr.strip() if result.stderr else "Error desconocido"
                self.operation_completed.emit('toggle', False, f"Error: {error_msg}")
                
        except subprocess.TimeoutExpired:
            self.operation_completed.emit('toggle', False, "Timeout al ejecutar systemctl")
        except Exception as e:
            self.operation_completed.emit('toggle', False, f"Error al cambiar servicio: {str(e)}")
            
    def toggle_systemd_system_entry(self):
        """Cambiar estado de servicio systemd del sistema"""
        try:
            if self.new_state:
                cmd = ['pkexec', 'systemctl', 'enable', self.entry.path]
            else:
                cmd = ['pkexec', 'systemctl', 'disable', self.entry.path]
                
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                self.operation_completed.emit(
                    'toggle',
                    True,
                    f"Servicio {self.entry.name} {'habilitado' if self.new_state else 'deshabilitado'} correctamente"
                )
            else:
                error_msg = result.stderr.strip() if result.stderr else "Error desconocido"
                self.operation_completed.emit('toggle', False, f"Error: {error_msg}")
                
        except FileNotFoundError:
            self.operation_completed.emit('toggle', False, "pkexec no disponible. Requiere privilegios administrativos.")
        except subprocess.TimeoutExpired:
            self.operation_completed.emit('toggle', False, "Timeout al ejecutar systemctl con pkexec")
        except Exception as e:
            self.operation_completed.emit('toggle', False, f"Error al cambiar servicio del sistema: {str(e)}")


class StartupTab(QWidget):
    """Pestaña de gestión de programas de inicio automático"""
    
    def __init__(self):
        super().__init__()
        self.entries = []
        self.filtered_entries = []
        
        self.init_ui()
        self.setup_timer()
        
    def init_ui(self):
        """Inicializar interfaz de usuario"""
        layout = QVBoxLayout(self)
        
        # Crear pestañas para diferentes tipos de entrada
        self.tab_widget = QTabWidget()
        
        # Pestaña principal: Gestión de entradas
        main_tab = QWidget()
        self.create_main_tab(main_tab)
        self.tab_widget.addTab(main_tab, "📋 Entradas de Inicio")
        
        # Pestaña de creación: Crear nueva entrada
        create_tab = QWidget()
        self.create_new_entry_tab(create_tab)
        self.tab_widget.addTab(create_tab, "➕ Crear Nueva")
        
        layout.addWidget(self.tab_widget)
        
    def create_main_tab(self, parent):
        """Crear pestaña principal de gestión"""
        layout = QVBoxLayout(parent)
        
        # Crear controles superiores
        self.create_controls(layout)
        
        # Crear tabla de entradas
        self.create_entries_table(layout)
        
        # Crear controles de acción
        self.create_action_controls(layout)
        
    def create_controls(self, layout):
        """Crear controles superiores"""
        controls_group = QGroupBox("Filtros y Controles")
        controls_layout = QHBoxLayout(controls_group)
        
        # Búsqueda
        search_label = QLabel("Buscar:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Filtrar por nombre...")
        self.search_input.textChanged.connect(self.filter_entries)
        
        # Filtro por tipo
        type_label = QLabel("Tipo:")
        self.type_filter = QComboBox()
        self.type_filter.addItems(['Todos', 'Aplicaciones (.desktop)', 'Servicios Usuario', 'Servicios Sistema'])
        self.type_filter.currentTextChanged.connect(self.filter_entries)
        
        # Filtro por estado
        state_label = QLabel("Estado:")
        self.state_filter = QComboBox()
        self.state_filter.addItems(['Todos', 'Habilitado', 'Deshabilitado'])
        self.state_filter.currentTextChanged.connect(self.filter_entries)
        
        # Botón actualizar
        self.refresh_button = QPushButton("🔄 Actualizar")
        self.refresh_button.clicked.connect(self.update_data)
        
        # Agregar al layout
        controls_layout.addWidget(search_label)
        controls_layout.addWidget(self.search_input)
        controls_layout.addWidget(type_label)
        controls_layout.addWidget(self.type_filter)
        controls_layout.addWidget(state_label)
        controls_layout.addWidget(self.state_filter)
        controls_layout.addStretch()
        controls_layout.addWidget(self.refresh_button)
        
        layout.addWidget(controls_group)
        
    def create_entries_table(self, layout):
        """Crear tabla de entradas"""
        table_group = QGroupBox("Programas de Inicio Automático")
        table_layout = QVBoxLayout(table_group)
        
        # Información superior
        info_layout = QHBoxLayout()
        self.entry_count_label = QLabel("Total de entradas: 0")
        self.entry_count_label.setFont(QFont("Arial", 10, QFont.Bold))
        
        info_layout.addWidget(self.entry_count_label)
        info_layout.addStretch()
        
        table_layout.addLayout(info_layout)
        
        # Tabla
        self.entries_table = QTableWidget()
        self.entries_table.setColumnCount(5)
        self.entries_table.setHorizontalHeaderLabels([
            "Nombre", "Tipo", "Estado", "Comando/Ruta", "Descripción"
        ])
        
        # Configurar tabla
        header = self.entries_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # Nombre
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Tipo
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Estado
        header.setSectionResizeMode(3, QHeaderView.Stretch)           # Comando
        header.setSectionResizeMode(4, QHeaderView.Stretch)           # Descripción
        
        # Configurar selección
        self.entries_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.entries_table.setAlternatingRowColors(True)
        self.entries_table.setSortingEnabled(True)
        
        # Conectar selección
        self.entries_table.itemSelectionChanged.connect(self.on_entry_selected)
        
        table_layout.addWidget(self.entries_table)
        layout.addWidget(table_group)
        
    def create_action_controls(self, layout):
        """Crear controles de acción"""
        controls_group = QGroupBox("Acciones")
        controls_layout = QHBoxLayout(controls_group)
        
        # Botones de acción
        self.enable_button = QPushButton("✅ Habilitar")
        self.enable_button.clicked.connect(self.enable_entry)
        self.enable_button.setStyleSheet("""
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
        
        self.disable_button = QPushButton("❌ Deshabilitar")
        self.disable_button.clicked.connect(self.disable_entry)
        self.disable_button.setStyleSheet("""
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
        
        self.delete_button = QPushButton("🗑️ Eliminar")
        self.delete_button.clicked.connect(self.delete_entry)
        self.delete_button.setStyleSheet("""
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
        
        # Status
        self.status_label = QLabel("Selecciona una entrada para ver las acciones disponibles")
        
        # Agregar botones
        controls_layout.addWidget(self.enable_button)
        controls_layout.addWidget(self.disable_button)
        controls_layout.addWidget(self.delete_button)
        controls_layout.addStretch()
        controls_layout.addWidget(self.status_label)
        
        layout.addWidget(controls_group)
        
        # Deshabilitar botones inicialmente
        self.update_button_states()
        
    def create_new_entry_tab(self, parent):
        """Crear pestaña para crear nuevas entradas"""
        layout = QVBoxLayout(parent)
        
        form_group = QGroupBox("Crear Nueva Entrada de Inicio Automático")
        form_layout = QVBoxLayout(form_group)
        
        # Instrucciones
        instructions = QLabel(
            "Crea una nueva entrada .desktop para que una aplicación se ejecute al iniciar sesión.\n"
            "Completa los campos requeridos y haz clic en 'Crear Entrada'."
        )
        instructions.setWordWrap(True)
        form_layout.addWidget(instructions)
        
        # Campos del formulario
        # Nombre
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("Nombre *:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Nombre de la aplicación")
        name_layout.addWidget(self.name_input)
        form_layout.addLayout(name_layout)
        
        # Comando
        command_layout = QHBoxLayout()
        command_layout.addWidget(QLabel("Comando *:"))
        self.command_input = QLineEdit()
        self.command_input.setPlaceholderText("/usr/bin/mi-aplicacion --parametros")
        command_layout.addWidget(self.command_input)
        
        self.browse_button = QPushButton("📂 Examinar")
        self.browse_button.clicked.connect(self.browse_for_executable)
        command_layout.addWidget(self.browse_button)
        form_layout.addLayout(command_layout)
        
        # Descripción
        desc_layout = QHBoxLayout()
        desc_layout.addWidget(QLabel("Descripción:"))
        self.description_input = QLineEdit()
        self.description_input.setPlaceholderText("Descripción de la aplicación (opcional)")
        desc_layout.addWidget(self.description_input)
        form_layout.addLayout(desc_layout)
        
        # Habilitado por defecto
        self.enabled_checkbox = QCheckBox("Habilitado por defecto")
        self.enabled_checkbox.setChecked(True)
        form_layout.addWidget(self.enabled_checkbox)
        
        # Botón crear
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.create_entry_button = QPushButton("➕ Crear Entrada")
        self.create_entry_button.clicked.connect(self.create_new_entry)
        self.create_entry_button.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)
        
        button_layout.addWidget(self.create_entry_button)
        button_layout.addStretch()
        form_layout.addLayout(button_layout)
        
        layout.addWidget(form_group)
        layout.addStretch()
        
    def setup_timer(self):
        """Configurar timer de actualización"""
        # No actualización automática para esta pestaña
        # Solo cuando el usuario lo solicite
        self.update_data()
        
    def update_data(self):
        """Actualizar datos de entradas"""
        self.status_label.setText("Escaneando entradas de inicio...")
        self.refresh_button.setEnabled(False)
        
        self.scanner_thread = StartupManagerThread('scan_startup')
        self.scanner_thread.entries_updated.connect(self.update_entries_table)
        self.scanner_thread.start()
        
    def update_entries_table(self, entries):
        """Actualizar tabla con nuevas entradas"""
        self.entries = entries
        self.filter_entries()
        
        self.status_label.setText(f"Entradas cargadas: {len(entries)}")
        self.refresh_button.setEnabled(True)
        
    def filter_entries(self):
        """Filtrar entradas según criterios"""
        search_term = self.search_input.text().lower()
        type_filter = self.type_filter.currentText()
        state_filter = self.state_filter.currentText()
        
        filtered = self.entries
        
        # Filtrar por búsqueda
        if search_term:
            filtered = [e for e in filtered if search_term in e.name.lower() or search_term in e.description.lower()]
            
        # Filtrar por tipo
        if type_filter != 'Todos':
            if type_filter == 'Aplicaciones (.desktop)':
                filtered = [e for e in filtered if e.entry_type.startswith('desktop')]
            elif type_filter == 'Servicios Usuario':
                filtered = [e for e in filtered if e.entry_type == 'systemd_user']
            elif type_filter == 'Servicios Sistema':
                filtered = [e for e in filtered if e.entry_type == 'systemd_system']
                
        # Filtrar por estado
        if state_filter != 'Todos':
            if state_filter == 'Habilitado':
                filtered = [e for e in filtered if e.enabled]
            elif state_filter == 'Deshabilitado':
                filtered = [e for e in filtered if not e.enabled]
                
        self.filtered_entries = filtered
        self.populate_table()
        
    def populate_table(self):
        """Poblar tabla con entradas filtradas"""
        self.entries_table.setRowCount(len(self.filtered_entries))
        
        for row, entry in enumerate(self.filtered_entries):
            # Nombre
            name_item = QTableWidgetItem(entry.name)
            self.entries_table.setItem(row, 0, name_item)
            
            # Tipo
            type_display = {
                'desktop_user': 'Aplicación (Usuario)',
                'desktop_system': 'Aplicación (Sistema)',
                'systemd_user': 'Servicio (Usuario)',
                'systemd_system': 'Servicio (Sistema)'
            }.get(entry.entry_type, entry.entry_type)
            
            type_item = QTableWidgetItem(type_display)
            type_item.setTextAlignment(Qt.AlignCenter)
            self.entries_table.setItem(row, 1, type_item)
            
            # Estado
            state_text = "Habilitado" if entry.enabled else "Deshabilitado"
            state_item = QTableWidgetItem(state_text)
            state_item.setTextAlignment(Qt.AlignCenter)
            
            # Colorear según estado
            if entry.enabled:
                state_item.setBackground(QColor(200, 255, 200))  # Verde claro
            else:
                state_item.setBackground(QColor(255, 255, 200))  # Amarillo claro
                
            self.entries_table.setItem(row, 2, state_item)
            
            # Comando/Ruta
            command_item = QTableWidgetItem(entry.command[:100] + "..." if len(entry.command) > 100 else entry.command)
            self.entries_table.setItem(row, 3, command_item)
            
            # Descripción
            desc_item = QTableWidgetItem(entry.description)
            self.entries_table.setItem(row, 4, desc_item)
            
        # Actualizar contador
        self.entry_count_label.setText(f"Total de entradas: {len(self.filtered_entries)}")
        
    def on_entry_selected(self):
        """Manejar selección de entrada"""
        self.update_button_states()
        
    def update_button_states(self):
        """Actualizar estado de botones según entrada seleccionada"""
        entry = self.get_selected_entry()
        
        if entry:
            # Habilitar/deshabilitar botones según estado de la entrada
            self.enable_button.setEnabled(not entry.enabled)
            self.disable_button.setEnabled(entry.enabled)
            
            # Solo permitir eliminar entradas de usuario
            self.delete_button.setEnabled(entry.entry_type.endswith('_user') or entry.entry_type == 'desktop_user')
            
            self.status_label.setText(f"Entrada seleccionada: {entry.name}")
        else:
            # Deshabilitar todos los botones
            for button in [self.enable_button, self.disable_button, self.delete_button]:
                button.setEnabled(False)
                
            self.status_label.setText("Selecciona una entrada para ver las acciones disponibles")
            
    def get_selected_entry(self):
        """Obtener entrada seleccionada"""
        current_row = self.entries_table.currentRow()
        if 0 <= current_row < len(self.filtered_entries):
            return self.filtered_entries[current_row]
        return None
        
    def enable_entry(self):
        """Habilitar entrada"""
        self.toggle_entry_state(True)
        
    def disable_entry(self):
        """Deshabilitar entrada"""
        self.toggle_entry_state(False)
        
    def toggle_entry_state(self, new_state):
        """Cambiar estado de entrada"""
        entry = self.get_selected_entry()
        if not entry:
            return
            
        # Confirmar acción
        action = "habilitar" if new_state else "deshabilitar"
        reply = QMessageBox.question(
            self,
            "Confirmar acción",
            f"¿Estás seguro de que quieres {action} '{entry.name}'?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
            
        self.status_label.setText(f"Cambiando estado de {entry.name}...")
        
        # Deshabilitar botones durante la operación
        for button in [self.enable_button, self.disable_button, self.delete_button]:
            button.setEnabled(False)
            
        self.toggle_thread = StartupManagerThread('toggle_entry', entry, new_state)
        self.toggle_thread.operation_completed.connect(self.on_operation_completed)
        self.toggle_thread.start()
        
    def delete_entry(self):
        """Eliminar entrada"""
        entry = self.get_selected_entry()
        if not entry:
            return
            
        # Solo permitir eliminar entradas de usuario
        if not (entry.entry_type.endswith('_user') or entry.entry_type == 'desktop_user'):
            QMessageBox.warning(
                self,
                "Operación no permitida",
                "Solo se pueden eliminar entradas de usuario.\n"
                "Las entradas del sistema no se pueden eliminar por seguridad."
            )
            return
            
        # Confirmar eliminación
        reply = QMessageBox.warning(
            self,
            "Confirmar eliminación",
            f"¿Estás seguro de que quieres eliminar '{entry.name}'?\n\n"
            "Esta acción no se puede deshacer.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
            
        try:
            if entry.entry_type == 'desktop_user' and os.path.exists(entry.path):
                os.remove(entry.path)
                QMessageBox.information(self, "Éxito", f"Entrada '{entry.name}' eliminada correctamente")
                
                # Actualizar lista
                QTimer.singleShot(1000, self.update_data)
            else:
                QMessageBox.warning(self, "Error", "No se pudo eliminar la entrada")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al eliminar entrada: {str(e)}")
            
    def browse_for_executable(self):
        """Examinar archivos ejecutables"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar Ejecutable",
            "/usr/bin",
            "Todos los archivos (*)"
        )
        
        if file_path:
            self.command_input.setText(file_path)
            
            # Si no hay nombre, usar el nombre del archivo
            if not self.name_input.text():
                self.name_input.setText(os.path.basename(file_path))
                
    def create_new_entry(self):
        """Crear nueva entrada de inicio automático"""
        name = self.name_input.text().strip()
        command = self.command_input.text().strip()
        description = self.description_input.text().strip()
        enabled = self.enabled_checkbox.isChecked()
        
        # Validaciones
        if not name:
            QMessageBox.warning(self, "Error", "El nombre es requerido")
            return
            
        if not command:
            QMessageBox.warning(self, "Error", "El comando es requerido")
            return
            
        try:
            # Crear directorio de autostart si no existe
            autostart_dir = os.path.expanduser('~/.config/autostart/')
            os.makedirs(autostart_dir, exist_ok=True)
            
            # Generar nombre de archivo
            safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in name.lower())
            desktop_file_path = os.path.join(autostart_dir, f"{safe_name}.desktop")
            
            # Verificar si ya existe
            if os.path.exists(desktop_file_path):
                reply = QMessageBox.question(
                    self,
                    "Archivo existe",
                    f"Ya existe una entrada con nombre similar. ¿Sobrescribir?",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.No
                )
                if reply != QMessageBox.Yes:
                    return
                    
            # Crear archivo .desktop
            desktop_content = f"""[Desktop Entry]
Type=Application
Name={name}
Exec={command}
Hidden={'false' if enabled else 'true'}
X-GNOME-Autostart-enabled={'true' if enabled else 'false'}
"""
            
            if description:
                desktop_content += f"Comment={description}\n"
                
            with open(desktop_file_path, 'w', encoding='utf-8') as f:
                f.write(desktop_content)
                
            QMessageBox.information(
                self,
                "Éxito",
                f"Entrada '{name}' creada correctamente en {desktop_file_path}"
            )
            
            # Limpiar formulario
            self.name_input.clear()
            self.command_input.clear()
            self.description_input.clear()
            self.enabled_checkbox.setChecked(True)
            
            # Actualizar lista
            QTimer.singleShot(1000, self.update_data)
            
            # Cambiar a pestaña principal
            self.tab_widget.setCurrentIndex(0)
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al crear entrada: {str(e)}")
            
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