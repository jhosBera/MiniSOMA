# -*- coding: utf-8 -*-
"""
Gestor de Temas para Monitor del Sistema
Maneja la aplicación de temas claro y oscuro en toda la aplicación
"""

from PyQt5.QtCore import QObject
from PyQt5.QtGui import QPalette, QColor
from PyQt5.QtWidgets import QApplication


class ThemeManager(QObject):
    """Gestor de temas de la aplicación"""
    
    def __init__(self):
        super().__init__()
        
        # Definir colores para tema claro
        self.light_colors = {
            'window': '#f0f0f0',
            'window_text': '#000000',
            'base': '#ffffff',
            'alternate_base': '#f5f5f5',
            'text': '#000000',
            'button': '#e1e1e1',
            'button_text': '#000000',
            'bright_text': '#ff0000',
            'link': '#0000ff',
            'highlight': '#308cc6',
            'highlight_text': '#ffffff',
            'disabled_text': '#808080'
        }
        
        # Definir colores para tema oscuro
        self.dark_colors = {
            'window': '#353535',
            'window_text': '#ffffff',
            'base': '#2b2b2b',
            'alternate_base': '#414141',
            'text': '#ffffff',
            'button': '#353535',
            'button_text': '#ffffff',
            'bright_text': '#ff0000',
            'link': '#2a82da',
            'highlight': '#2a82da',
            'highlight_text': '#ffffff',
            'disabled_text': '#808080'
        }
        
        # Estilos CSS adicionales
        self.light_stylesheet = """
            QMainWindow {
                background-color: #f0f0f0;
                color: #000000;
            }
            
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 1ex;
                padding-top: 5px;
            }
            
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            
            QTableWidget {
                gridline-color: #d0d0d0;
                selection-background-color: #308cc6;
                alternate-background-color: #f5f5f5;
            }
            
            QTableWidget::item:selected {
                background-color: #308cc6;
                color: white;
            }
            
            QHeaderView::section {
                background-color: #e0e0e0;
                padding: 5px;
                border: 1px solid #c0c0c0;
                font-weight: bold;
            }
            
            QTabWidget::pane {
                border: 1px solid #c0c0c0;
                background-color: #ffffff;
            }
            
            QTabBar::tab {
                background-color: #e0e0e0;
                border: 1px solid #c0c0c0;
                padding: 8px 16px;
                margin-right: 2px;
            }
            
            QTabBar::tab:selected {
                background-color: #ffffff;
                border-bottom-color: #ffffff;
            }
            
            QTabBar::tab:hover {
                background-color: #f0f0f0;
            }
            
            QProgressBar {
                border: 2px solid #c0c0c0;
                border-radius: 5px;
                text-align: center;
            }
            
            QProgressBar::chunk {
                background-color: #308cc6;
                border-radius: 3px;
            }
            
            QTextEdit, QLineEdit {
                border: 1px solid #c0c0c0;
                border-radius: 3px;
                padding: 2px;
                background-color: #ffffff;
            }
            
            QComboBox {
                border: 1px solid #c0c0c0;
                border-radius: 3px;
                padding: 2px;
                background-color: #ffffff;
            }
            
            QComboBox::drop-down {
                border-left: 1px solid #c0c0c0;
                background-color: #e0e0e0;
            }
            
            QPushButton {
                border: 1px solid #c0c0c0;
                border-radius: 4px;
                padding: 6px 12px;
                background-color: #f0f0f0;
            }
            
            QPushButton:hover {
                background-color: #e0e0e0;
            }
            
            QPushButton:pressed {
                background-color: #d0d0d0;
            }
            
            QPushButton:disabled {
                background-color: #f5f5f5;
                color: #808080;
            }
        """
        
        self.dark_stylesheet = """
            QMainWindow {
                background-color: #353535;
                color: #ffffff;
            }
            
            QGroupBox {
                font-weight: bold;
                border: 2px solid #555555;
                border-radius: 5px;
                margin-top: 1ex;
                padding-top: 5px;
                color: #ffffff;
            }
            
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #ffffff;
            }
            
            QTableWidget {
                gridline-color: #555555;
                selection-background-color: #2a82da;
                alternate-background-color: #414141;
                background-color: #2b2b2b;
                color: #ffffff;
            }
            
            QTableWidget::item:selected {
                background-color: #2a82da;
                color: white;
            }
            
            QHeaderView::section {
                background-color: #404040;
                padding: 5px;
                border: 1px solid #555555;
                font-weight: bold;
                color: #ffffff;
            }
            
            QTabWidget::pane {
                border: 1px solid #555555;
                background-color: #2b2b2b;
            }
            
            QTabBar::tab {
                background-color: #404040;
                border: 1px solid #555555;
                padding: 8px 16px;
                margin-right: 2px;
                color: #ffffff;
            }
            
            QTabBar::tab:selected {
                background-color: #2b2b2b;
                border-bottom-color: #2b2b2b;
            }
            
            QTabBar::tab:hover {
                background-color: #505050;
            }
            
            QProgressBar {
                border: 2px solid #555555;
                border-radius: 5px;
                text-align: center;
                background-color: #2b2b2b;
                color: #ffffff;
            }
            
            QProgressBar::chunk {
                background-color: #2a82da;
                border-radius: 3px;
            }
            
            QTextEdit, QLineEdit {
                border: 1px solid #555555;
                border-radius: 3px;
                padding: 2px;
                background-color: #2b2b2b;
                color: #ffffff;
            }
            
            QComboBox {
                border: 1px solid #555555;
                border-radius: 3px;
                padding: 2px;
                background-color: #2b2b2b;
                color: #ffffff;
            }
            
            QComboBox::drop-down {
                border-left: 1px solid #555555;
                background-color: #404040;
            }
            
            QComboBox QAbstractItemView {
                background-color: #2b2b2b;
                color: #ffffff;
                selection-background-color: #2a82da;
            }
            
            QPushButton {
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 6px 12px;
                background-color: #404040;
                color: #ffffff;
            }
            
            QPushButton:hover {
                background-color: #505050;
            }
            
            QPushButton:pressed {
                background-color: #606060;
            }
            
            QPushButton:disabled {
                background-color: #353535;
                color: #808080;
            }
            
            QLabel {
                color: #ffffff;
            }
            
            QCheckBox {
                color: #ffffff;
            }
            
            QCheckBox::indicator:checked {
                background-color: #2a82da;
                border: 1px solid #555555;
            }
            
            QCheckBox::indicator:unchecked {
                background-color: #2b2b2b;
                border: 1px solid #555555;
            }
            
            QSpinBox {
                border: 1px solid #555555;
                border-radius: 3px;
                padding: 2px;
                background-color: #2b2b2b;
                color: #ffffff;
            }
            
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: #404040;
                border: 1px solid #555555;
            }
            
            QScrollBar:vertical {
                background-color: #2b2b2b;
                width: 12px;
                border-radius: 6px;
            }
            
            QScrollBar::handle:vertical {
                background-color: #555555;
                border-radius: 6px;
                min-height: 20px;
            }
            
            QScrollBar::handle:vertical:hover {
                background-color: #666666;
            }
            
            QScrollBar:horizontal {
                background-color: #2b2b2b;
                height: 12px;
                border-radius: 6px;
            }
            
            QScrollBar::handle:horizontal {
                background-color: #555555;
                border-radius: 6px;
                min-width: 20px;
            }
            
            QScrollBar::handle:horizontal:hover {
                background-color: #666666;
            }
            
            QMenuBar {
                background-color: #353535;
                color: #ffffff;
            }
            
            QMenuBar::item:selected {
                background-color: #2a82da;
            }
            
            QMenu {
                background-color: #353535;
                color: #ffffff;
                border: 1px solid #555555;
            }
            
            QMenu::item:selected {
                background-color: #2a82da;
            }
            
            QStatusBar {
                background-color: #353535;
                color: #ffffff;
                border-top: 1px solid #555555;
            }
        """
        
    def apply_theme(self, app_or_widget, theme_name='light'):
        """Aplicar tema a la aplicación o widget"""
        if theme_name == 'dark':
            self.apply_dark_theme(app_or_widget)
        else:
            self.apply_light_theme(app_or_widget)
            
    def apply_light_theme(self, app_or_widget):
        """Aplicar tema claro"""
        # Aplicar paleta de colores
        palette = self.create_palette(self.light_colors)
        
        if hasattr(app_or_widget, 'setPalette'):
            app_or_widget.setPalette(palette)
            
        # Aplicar stylesheet
        if hasattr(app_or_widget, 'setStyleSheet'):
            app_or_widget.setStyleSheet(self.light_stylesheet)
            
    def apply_dark_theme(self, app_or_widget):
        """Aplicar tema oscuro"""
        # Aplicar paleta de colores
        palette = self.create_palette(self.dark_colors)
        
        if hasattr(app_or_widget, 'setPalette'):
            app_or_widget.setPalette(palette)
            
        # Aplicar stylesheet
        if hasattr(app_or_widget, 'setStyleSheet'):
            app_or_widget.setStyleSheet(self.dark_stylesheet)
            
    def create_palette(self, colors):
        """Crear paleta de colores a partir de un diccionario"""
        palette = QPalette()
        
        # Mapear colores a roles de la paleta
        color_mappings = [
            (QPalette.Window, colors['window']),
            (QPalette.WindowText, colors['window_text']),
            (QPalette.Base, colors['base']),
            (QPalette.AlternateBase, colors['alternate_base']),
            (QPalette.Text, colors['text']),
            (QPalette.Button, colors['button']),
            (QPalette.ButtonText, colors['button_text']),
            (QPalette.BrightText, colors['bright_text']),
            (QPalette.Link, colors['link']),
            (QPalette.Highlight, colors['highlight']),
            (QPalette.HighlightedText, colors['highlight_text'])
        ]
        
        for role, color_hex in color_mappings:
            color = QColor(color_hex)
            palette.setColor(role, color)
            
            # También establecer para estados deshabilitados
            if role in [QPalette.WindowText, QPalette.Text, QPalette.ButtonText]:
                disabled_color = QColor(colors['disabled_text'])
                palette.setColor(QPalette.Disabled, role, disabled_color)
                
        return palette
        
    def get_color(self, theme_name, color_key):
        """Obtener color específico para un tema"""
        if theme_name == 'dark':
            return self.dark_colors.get(color_key, '#ffffff')
        else:
            return self.light_colors.get(color_key, '#000000')
            
    def get_stylesheet_for_widget(self, theme_name, widget_type):
        """Obtener stylesheet específico para un tipo de widget"""
        base_stylesheet = self.dark_stylesheet if theme_name == 'dark' else self.light_stylesheet
        
        # Aquí se podrían agregar estilos específicos por widget si es necesario
        widget_specific_styles = {
            'QMessageBox': """
                QMessageBox {
                    background-color: {window};
                    color: {window_text};
                }
                QMessageBox QPushButton {{
                    min-width: 80px;
                    min-height: 25px;
                }}
            """,
            'QFileDialog': """
                QFileDialog {
                    background-color: {window};
                    color: {window_text};
                }
            """
        }
        
        if widget_type in widget_specific_styles:
            colors = self.dark_colors if theme_name == 'dark' else self.light_colors
            specific_style = widget_specific_styles[widget_type].format(**colors)
            return base_stylesheet + "\n" + specific_style
            
        return base_stylesheet
        
    def is_dark_theme(self, theme_name):
        """Verificar si el tema es oscuro"""
        return theme_name == 'dark'
        
    def get_available_themes(self):
        """Obtener lista de temas disponibles"""
        return ['light', 'dark']
        
    def get_theme_display_name(self, theme_name):
        """Obtener nombre para mostrar del tema"""
        names = {
            'light': 'Tema Claro',
            'dark': 'Tema Oscuro'
        }
        return names.get(theme_name, theme_name.title())