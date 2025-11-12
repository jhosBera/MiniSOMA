#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Monitoreo del Sistema - Aplicación Principal
Autor: Generado por IA
Fecha: 2025
Descripción: Aplicación de escritorio para monitorear y gestionar el sistema Linux
"""

import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTabWidget, 
                           QVBoxLayout, QWidget, QMenuBar, QStatusBar, 
                           QAction, QMessageBox, QSystemTrayIcon, QMenu)
from PyQt5.QtCore import QTimer, Qt, QThread, pyqtSignal
from PyQt5.QtGui import QIcon, QFont, QPalette, QColor

# Importar módulos de pestañas
from modules.processes_tab import ProcessesTab
from modules.resources_tab import ResourcesTab
from modules.services_tab import ServicesTab
from modules.startup_tab import StartupTab
from modules.system_info_tab import SystemInfoTab
from utils.config import Config
from utils.theme_manager import ThemeManager


class SystemMonitor(QMainWindow):
    """Clase principal de la aplicación Sistema Monitor"""
    
    def __init__(self):
        super().__init__()
        self.config = Config()
        self.theme_manager = ThemeManager()
        
        # Variables de la aplicación
        self.update_timer = QTimer()
        self.tray_icon = None
        
        # Inicializar la interfaz
        self.init_ui()
        self.setup_system_tray()
        self.setup_menu_bar()
        self.setup_status_bar()
        self.setup_timers()
        
        # Aplicar tema
        self.apply_theme()
        
    def init_ui(self):
        """Inicializar la interfaz de usuario"""
        self.setWindowTitle("Monitor del Sistema v1.0")
        self.setGeometry(100, 100, 1200, 800)
        self.setMinimumSize(800, 600)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)
        
        # Crear el widget de pestañas
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabPosition(QTabWidget.North)
        self.tab_widget.setMovable(False)
        
        # Crear las pestañas
        self.create_tabs()
        
        # Agregar al layout
        main_layout.addWidget(self.tab_widget)
        
    def create_tabs(self):
        """Crear todas las pestañas de la aplicación"""
        try:
            # Pestaña de Procesos
            self.processes_tab = ProcessesTab()
            self.tab_widget.addTab(self.processes_tab, "🔧 Procesos")
            
            # Pestaña de Recursos
            self.resources_tab = ResourcesTab()
            self.tab_widget.addTab(self.resources_tab, "📊 Recursos")
            
            # Pestaña de Servicios
            self.services_tab = ServicesTab()
            self.tab_widget.addTab(self.services_tab, "⚙️ Servicios")
            
            # Pestaña de Inicio Automático
            self.startup_tab = StartupTab()
            self.tab_widget.addTab(self.startup_tab, "🚀 Inicio")
            
            # Pestaña de Información del Sistema
            self.system_info_tab = SystemInfoTab()
            self.tab_widget.addTab(self.system_info_tab, "💻 Sistema")
            
        except Exception as e:
            self.show_error(f"Error al crear pestañas: {str(e)}")
            
    def setup_menu_bar(self):
        """Configurar la barra de menú"""
        menubar = self.menuBar()
        
        # Menú Archivo
        file_menu = menubar.addMenu('&Archivo')
        
        # Acción Salir
        exit_action = QAction('&Salir', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.setStatusTip('Salir de la aplicación')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Menú Ver
        view_menu = menubar.addMenu('&Ver')
        
        # Acción Actualizar
        refresh_action = QAction('&Actualizar', self)
        refresh_action.setShortcut('F5')
        refresh_action.setStatusTip('Actualizar datos')
        refresh_action.triggered.connect(self.refresh_all_tabs)
        view_menu.addAction(refresh_action)
        
        view_menu.addSeparator()
        
        # Acción Tema
        theme_action = QAction('Cambiar &Tema', self)
        theme_action.setShortcut('Ctrl+T')
        theme_action.setStatusTip('Cambiar entre tema claro y oscuro')
        theme_action.triggered.connect(self.toggle_theme)
        view_menu.addAction(theme_action)
        
        # Menú Ayuda
        help_menu = menubar.addMenu('&Ayuda')
        
        # Acción Acerca de
        about_action = QAction('&Acerca de', self)
        about_action.setStatusTip('Información sobre la aplicación')
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
    def setup_status_bar(self):
        """Configurar la barra de estado"""
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("Sistema Monitor iniciado correctamente")
        
    def setup_timers(self):
        """Configurar los temporizadores de actualización"""
        # Timer para actualización automática
        self.update_timer.timeout.connect(self.update_all_tabs)
        update_interval = self.config.get('update_interval', 5000)  # 5 segundos por defecto
        self.update_timer.start(update_interval)
        
    def setup_system_tray(self):
        """Configurar el icono en la bandeja del sistema"""
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray_icon = QSystemTrayIcon(self)
            
            # Crear menú del tray
            tray_menu = QMenu()
            
            show_action = tray_menu.addAction("Mostrar")
            show_action.triggered.connect(self.show)
            
            hide_action = tray_menu.addAction("Ocultar")
            hide_action.triggered.connect(self.hide)
            
            tray_menu.addSeparator()
            
            quit_action = tray_menu.addAction("Salir")
            quit_action.triggered.connect(self.quit_application)
            
            self.tray_icon.setContextMenu(tray_menu)
            self.tray_icon.activated.connect(self.tray_icon_activated)
            
            # Mostrar el icono
            self.tray_icon.show()
            
    def apply_theme(self):
        """Aplicar el tema actual"""
        theme = self.config.get('theme', 'light')
        self.theme_manager.apply_theme(self, theme)
        
    def toggle_theme(self):
        """Cambiar entre tema claro y oscuro"""
        current_theme = self.config.get('theme', 'light')
        new_theme = 'dark' if current_theme == 'light' else 'light'
        
        self.config.set('theme', new_theme)
        self.config.save()
        self.apply_theme()
        
        # Notificar a todas las pestañas
        for i in range(self.tab_widget.count()):
            tab = self.tab_widget.widget(i)
            if hasattr(tab, 'on_theme_changed'):
                tab.on_theme_changed(new_theme)
                
    def refresh_all_tabs(self):
        """Actualizar todas las pestañas manualmente"""
        self.update_all_tabs()
        self.status_bar.showMessage("Datos actualizados", 2000)
        
    def update_all_tabs(self):
        """Actualizar datos de todas las pestañas"""
        try:
            current_tab = self.tab_widget.currentWidget()
            
            # Solo actualizar la pestaña actual para mejorar rendimiento
            if hasattr(current_tab, 'update_data'):
                current_tab.update_data()
                
        except Exception as e:
            print(f"Error al actualizar pestañas: {str(e)}")
            
    def tray_icon_activated(self, reason):
        """Manejar activación del icono en la bandeja"""
        if reason == QSystemTrayIcon.DoubleClick:
            if self.isVisible():
                self.hide()
            else:
                self.show()
                self.raise_()
                self.activateWindow()
                
    def closeEvent(self, event):
        """Manejar el cierre de la aplicación"""
        if self.tray_icon and self.tray_icon.isVisible():
            # Minimizar a la bandeja en lugar de cerrar
            self.hide()
            event.ignore()
            
            # Mostrar notificación la primera vez
            if not hasattr(self, 'tray_notification_shown'):
                self.tray_icon.showMessage(
                    "Monitor del Sistema",
                    "La aplicación se minimizó a la bandeja del sistema.",
                    QSystemTrayIcon.Information,
                    2000
                )
                self.tray_notification_shown = True
        else:
            self.quit_application()
            
    def quit_application(self):
        """Salir completamente de la aplicación"""
        # Detener timers
        self.update_timer.stop()
        
        # Guardar configuración
        self.config.save()
        
        # Salir
        QApplication.quit()
        
    def show_about(self):
        """Mostrar ventana Acerca de"""
        about_text = """
        <h2>Monitor del Sistema v1.0</h2>
        <p>Aplicación de monitoreo y gestión del sistema para Linux</p>
        
        <p><b>Características:</b></p>
        <ul>
        <li>Gestión de procesos del sistema</li>
        <li>Monitoreo de recursos (CPU, RAM, Red, Discos)</li>
        <li>Control de servicios systemd</li>
        <li>Gestión de programas de inicio automático</li>
        <li>Información detallada del sistema</li>
        </ul>
        
        <p><b>Tecnologías utilizadas:</b></p>
        <p>Python 3, PyQt5, psutil</p>
        
        <p><b>Autor:</b> Desarrollado con IA</p>
        <p><b>Licencia:</b> MIT</p>
        """
        
        QMessageBox.about(self, "Acerca de Monitor del Sistema", about_text)
        
    def show_error(self, message):
        """Mostrar mensaje de error"""
        QMessageBox.critical(self, "Error", message)
        
    def show_info(self, message):
        """Mostrar mensaje informativo"""
        QMessageBox.information(self, "Información", message)


def main():
    """Función principal de la aplicación"""
    # Crear aplicación
    app = QApplication(sys.argv)
    app.setApplicationName("Monitor del Sistema")
    app.setApplicationVersion("1.0")
    app.setOrganizationName("SystemMonitor")
    
    # Configurar fuente por defecto
    font = QFont("Ubuntu", 10)
    app.setFont(font)
    
    # Verificar si ya hay una instancia ejecutándose
    app.setQuitOnLastWindowClosed(False)
    
    # Crear y mostrar la ventana principal
    try:
        window = SystemMonitor()
        window.show()
        
        # Ejecutar la aplicación
        sys.exit(app.exec_())
        
    except Exception as e:
        print(f"Error fatal: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()