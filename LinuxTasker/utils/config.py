# -*- coding: utf-8 -*-
"""
Gestor de Configuración para Monitor del Sistema
Maneja la carga, guardado y gestión de configuraciones de la aplicación
"""

import os
import json
from pathlib import Path
from PyQt5.QtCore import QObject


class Config(QObject):
    """Gestor de configuración de la aplicación"""
    
    def __init__(self):
        super().__init__()
        self.config_dir = self.get_config_directory()
        self.config_file = os.path.join(self.config_dir, 'system_monitor.json')
        self.settings = {}
        
        # Configuraciones por defecto
        self.default_settings = {
            'window': {
                'width': 1200,
                'height': 800,
                'x': 100,
                'y': 100,
                'maximized': False
            },
            'theme': 'light',
            'update_intervals': {
                'processes': 3000,      # 3 segundos
                'resources': 2000,      # 2 segundos
                'services': 10000,      # 10 segundos
                'startup': 0,           # solo manual
                'system_info': 0        # solo manual
            },
            'auto_update': {
                'processes': True,
                'resources': True,
                'services': True,
                'startup': False,
                'system_info': False
            },
            'display': {
                'show_system_tray': True,
                'minimize_to_tray': True,
                'start_minimized': False,
                'show_notifications': True
            },
            'filters': {
                'processes': {
                    'show_user_processes_only': False,
                    'show_tree_view': False
                },
                'services': {
                    'show_user_services': True,
                    'show_system_services': True
                }
            },
            'advanced': {
                'enable_debug_logging': False,
                'log_file': 'system_monitor.log',
                'max_log_size_mb': 10,
                'resource_chart_points': 60,
                'enable_matplotlib': True
            }
        }
        
        # Cargar configuración
        self.load()
        
    def get_config_directory(self):
        """Obtener directorio de configuración"""
        if os.name == 'nt':  # Windows
            config_dir = os.path.join(os.environ.get('APPDATA', ''), 'SystemMonitor')
        else:  # Linux/Mac
            config_dir = os.path.join(os.path.expanduser('~'), '.config', 'system-monitor')
            
        # Crear directorio si no existe
        Path(config_dir).mkdir(parents=True, exist_ok=True)
        return config_dir
        
    def load(self):
        """Cargar configuración desde archivo"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_settings = json.load(f)
                    
                # Combinar con configuración por defecto
                self.settings = self.merge_settings(self.default_settings, loaded_settings)
            else:
                # Usar configuración por defecto
                self.settings = self.default_settings.copy()
                
        except Exception as e:
            print(f"Error al cargar configuración: {str(e)}")
            self.settings = self.default_settings.copy()
            
    def save(self):
        """Guardar configuración a archivo"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error al guardar configuración: {str(e)}")
            return False
            
    def merge_settings(self, default, loaded):
        """Combinar configuraciones manteniendo estructura por defecto"""
        merged = default.copy()
        
        for key, value in loaded.items():
            if key in merged:
                if isinstance(value, dict) and isinstance(merged[key], dict):
                    merged[key] = self.merge_settings(merged[key], value)
                else:
                    merged[key] = value
                    
        return merged
        
    def get(self, path, default_value=None):
        """Obtener valor de configuración usando path con puntos"""
        try:
            keys = path.split('.')
            current = self.settings
            
            for key in keys:
                if isinstance(current, dict) and key in current:
                    current = current[key]
                else:
                    return default_value
                    
            return current
        except Exception:
            return default_value
            
    def set(self, path, value):
        """Establecer valor de configuración usando path con puntos"""
        try:
            keys = path.split('.')
            current = self.settings
            
            # Navegar hasta el penúltimo nivel
            for key in keys[:-1]:
                if key not in current:
                    current[key] = {}
                current = current[key]
                
            # Establecer el valor
            current[keys[-1]] = value
            return True
        except Exception as e:
            print(f"Error al establecer configuración {path}: {str(e)}")
            return False
            
    def get_window_geometry(self):
        """Obtener geometría de la ventana"""
        return {
            'width': self.get('window.width', 1200),
            'height': self.get('window.height', 800),
            'x': self.get('window.x', 100),
            'y': self.get('window.y', 100),
            'maximized': self.get('window.maximized', False)
        }
        
    def set_window_geometry(self, width, height, x, y, maximized=False):
        """Establecer geometría de la ventana"""
        self.set('window.width', width)
        self.set('window.height', height)
        self.set('window.x', x)
        self.set('window.y', y)
        self.set('window.maximized', maximized)
        
    def get_update_interval(self, tab_name):
        """Obtener intervalo de actualización para una pestaña"""
        return self.get(f'update_intervals.{tab_name}', 5000)
        
    def set_update_interval(self, tab_name, interval):
        """Establecer intervalo de actualización para una pestaña"""
        self.set(f'update_intervals.{tab_name}', interval)
        
    def is_auto_update_enabled(self, tab_name):
        """Verificar si la actualización automática está habilitada"""
        return self.get(f'auto_update.{tab_name}', True)
        
    def set_auto_update(self, tab_name, enabled):
        """Habilitar/deshabilitar actualización automática"""
        self.set(f'auto_update.{tab_name}', enabled)
        
    def reset_to_defaults(self):
        """Restablecer configuración a valores por defecto"""
        self.settings = self.default_settings.copy()
        
    def export_config(self, file_path):
        """Exportar configuración a archivo"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error al exportar configuración: {str(e)}")
            return False
            
    def import_config(self, file_path):
        """Importar configuración desde archivo"""
        try:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    imported_settings = json.load(f)
                    
                self.settings = self.merge_settings(self.default_settings, imported_settings)
                return True
            else:
                return False
        except Exception as e:
            print(f"Error al importar configuración: {str(e)}")
            return False
            
    def get_log_file_path(self):
        """Obtener ruta del archivo de log"""
        log_file = self.get('advanced.log_file', 'system_monitor.log')
        
        if os.path.isabs(log_file):
            return log_file
        else:
            return os.path.join(self.config_dir, log_file)
            
    def is_debug_enabled(self):
        """Verificar si el debug está habilitado"""
        return self.get('advanced.enable_debug_logging', False)
        
    def get_max_log_size(self):
        """Obtener tamaño máximo del archivo de log en bytes"""
        size_mb = self.get('advanced.max_log_size_mb', 10)
        return size_mb * 1024 * 1024
        
    def get_chart_max_points(self):
        """Obtener número máximo de puntos en gráficos"""
        return self.get('advanced.resource_chart_points', 60)
        
    def is_matplotlib_enabled(self):
        """Verificar si matplotlib está habilitado"""
        return self.get('advanced.enable_matplotlib', True)
        
    def should_show_system_tray(self):
        """Verificar si debe mostrar icono en bandeja del sistema"""
        return self.get('display.show_system_tray', True)
        
    def should_minimize_to_tray(self):
        """Verificar si debe minimizar a la bandeja"""
        return self.get('display.minimize_to_tray', True)
        
    def should_start_minimized(self):
        """Verificar si debe iniciar minimizado"""
        return self.get('display.start_minimized', False)
        
    def should_show_notifications(self):
        """Verificar si debe mostrar notificaciones"""
        return self.get('display.show_notifications', True)
        
    def __str__(self):
        """Representación en string de la configuración"""
        return f"Config(file={self.config_file}, theme={self.get('theme')})"
        
    def __repr__(self):
        return self.__str__()