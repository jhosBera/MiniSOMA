# -*- coding: utf-8 -*-
"""
Sistema de Logging para Monitor del Sistema
Maneja el registro de eventos, errores y debug de la aplicación
"""

import logging
import os
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler
from PyQt5.QtCore import QObject, pyqtSignal


class LogHandler(logging.Handler):
    """Handler personalizado para emitir logs como señales Qt"""
    
    def __init__(self):
        super().__init__()
        self.log_signal = None
        
    def emit(self, record):
        if self.log_signal:
            msg = self.format(record)
            self.log_signal.emit(record.levelname, msg)


class Logger(QObject):
    """Sistema de logging principal"""
    
    # Señal emitida cuando se registra un nuevo mensaje
    log_message = pyqtSignal(str, str)  # level, message
    
    def __init__(self, config=None):
        super().__init__()
        self.config = config
        self.logger = logging.getLogger('SystemMonitor')
        self.logger.setLevel(logging.DEBUG)
        
        # Handler personalizado para señales Qt
        self.qt_handler = LogHandler()
        self.qt_handler.log_signal = self.log_message
        
        self.setup_logging()
        
    def setup_logging(self):
        """Configurar el sistema de logging"""
        # Limpiar handlers existentes
        self.logger.handlers.clear()
        
        # Formato de mensajes
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Handler para consola (siempre activo)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        
        # Nivel para consola
        if self.config and self.config.is_debug_enabled():
            console_handler.setLevel(logging.DEBUG)
        else:
            console_handler.setLevel(logging.INFO)
            
        self.logger.addHandler(console_handler)
        
        # Handler para archivo (si está configurado)
        if self.config:
            log_file_path = self.config.get_log_file_path()
            max_size = self.config.get_max_log_size()
            
            try:
                # Crear directorio del log si no existe
                log_dir = os.path.dirname(log_file_path)
                if log_dir and not os.path.exists(log_dir):
                    os.makedirs(log_dir, exist_ok=True)
                    
                # Handler rotativo para archivo
                file_handler = RotatingFileHandler(
                    log_file_path,
                    maxBytes=max_size,
                    backupCount=3,
                    encoding='utf-8'
                )
                file_handler.setFormatter(formatter)
                
                # Nivel para archivo
                if self.config.is_debug_enabled():
                    file_handler.setLevel(logging.DEBUG)
                else:
                    file_handler.setLevel(logging.WARNING)
                    
                self.logger.addHandler(file_handler)
                
            except Exception as e:
                print(f"Error al configurar logging a archivo: {str(e)}")
                
        # Handler para señales Qt
        self.qt_handler.setFormatter(formatter)
        self.qt_handler.setLevel(logging.INFO)
        self.logger.addHandler(self.qt_handler)
        
    def debug(self, message):
        """Registrar mensaje de debug"""
        self.logger.debug(message)
        
    def info(self, message):
        """Registrar mensaje informativo"""
        self.logger.info(message)
        
    def warning(self, message):
        """Registrar advertencia"""
        self.logger.warning(message)
        
    def error(self, message):
        """Registrar error"""
        self.logger.error(message)
        
    def critical(self, message):
        """Registrar error crítico"""
        self.logger.critical(message)
        
    def exception(self, message):
        """Registrar excepción con traceback"""
        self.logger.exception(message)
        
    def log_system_info(self):
        """Registrar información del sistema al inicio"""
        try:
            import platform
            import psutil
            
            self.info("=== Sistema Monitor Iniciado ===")
            self.info(f"Fecha/Hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            self.info(f"Python: {platform.python_version()}")
            self.info(f"Sistema: {platform.system()} {platform.release()}")
            self.info(f"Arquitectura: {platform.architecture()[0]}")
            self.info(f"Procesador: {platform.processor()}")
            
            # Información de memoria
            memory = psutil.virtual_memory()
            self.info(f"Memoria RAM: {memory.total / (1024**3):.1f} GB")
            
            # Información de CPU
            self.info(f"CPU Núcleos: {psutil.cpu_count()} lógicos, {psutil.cpu_count(logical=False)} físicos")
            
            self.info("=== Configuración Cargada ===")
            
        except Exception as e:
            self.error(f"Error al registrar información del sistema: {str(e)}")
            
    def log_application_event(self, event_type, details=""):
        """Registrar evento de aplicación"""
        message = f"[{event_type}]"
        if details:
            message += f" {details}"
        self.info(message)
        
    def log_error_with_context(self, error, context=""):
        """Registrar error con contexto adicional"""
        message = f"Error: {str(error)}"
        if context:
            message = f"{context} - {message}"
        self.error(message)
        
    def log_performance_metric(self, operation, duration, details=""):
        """Registrar métrica de rendimiento"""
        message = f"Performance: {operation} completado en {duration:.3f}s"
        if details:
            message += f" ({details})"
        self.debug(message)
        
    def log_user_action(self, action, target="", result="success"):
        """Registrar acción del usuario"""
        message = f"User Action: {action}"
        if target:
            message += f" -> {target}"
        message += f" [{result}]"
        self.info(message)
        
    def log_system_resource_usage(self):
        """Registrar uso de recursos del sistema"""
        try:
            import psutil
            
            # CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memoria
            memory = psutil.virtual_memory()
            
            # Procesos
            process_count = len(psutil.pids())
            
            self.debug(f"Resources: CPU {cpu_percent:.1f}%, RAM {memory.percent:.1f}%, Processes {process_count}")
            
        except Exception as e:
            self.error(f"Error al registrar uso de recursos: {str(e)}")
            
    def get_log_file_path(self):
        """Obtener ruta del archivo de log"""
        if self.config:
            return self.config.get_log_file_path()
        return None
        
    def get_log_file_size(self):
        """Obtener tamaño del archivo de log en bytes"""
        log_file = self.get_log_file_path()
        if log_file and os.path.exists(log_file):
            return os.path.getsize(log_file)
        return 0
        
    def clear_log_file(self):
        """Limpiar archivo de log"""
        log_file = self.get_log_file_path()
        if log_file and os.path.exists(log_file):
            try:
                with open(log_file, 'w', encoding='utf-8') as f:
                    f.write("")
                self.info("Archivo de log limpiado")
                return True
            except Exception as e:
                self.error(f"Error al limpiar archivo de log: {str(e)}")
                return False
        return False
        
    def get_recent_logs(self, lines=50):
        """Obtener líneas recientes del log"""
        log_file = self.get_log_file_path()
        if log_file and os.path.exists(log_file):
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    all_lines = f.readlines()
                    return all_lines[-lines:] if len(all_lines) > lines else all_lines
            except Exception as e:
                self.error(f"Error al leer archivo de log: {str(e)}")
                return []
        return []
        
    def set_debug_mode(self, enabled):
        """Activar/desactivar modo debug"""
        level = logging.DEBUG if enabled else logging.INFO
        
        for handler in self.logger.handlers:
            if isinstance(handler, logging.StreamHandler) and handler.stream == sys.stdout:
                handler.setLevel(level)
            elif isinstance(handler, RotatingFileHandler):
                handler.setLevel(logging.DEBUG if enabled else logging.WARNING)
                
        self.info(f"Modo debug {'activado' if enabled else 'desactivado'}")


# Instancia global del logger
_logger_instance = None

def get_logger(config=None):
    """Obtener instancia global del logger"""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = Logger(config)
    return _logger_instance

def setup_global_logger(config):
    """Configurar logger global con configuración"""
    global _logger_instance
    _logger_instance = Logger(config)
    return _logger_instance

# Funciones de conveniencia
def debug(message):
    """Log debug usando logger global"""
    logger = get_logger()
    logger.debug(message)

def info(message):
    """Log info usando logger global"""
    logger = get_logger()
    logger.info(message)

def warning(message):
    """Log warning usando logger global"""
    logger = get_logger()
    logger.warning(message)

def error(message):
    """Log error usando logger global"""
    logger = get_logger()
    logger.error(message)

def critical(message):
    """Log critical usando logger global"""
    logger = get_logger()
    logger.critical(message)

def exception(message):
    """Log exception usando logger global"""
    logger = get_logger()
    logger.exception(message)