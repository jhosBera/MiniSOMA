#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de instalación de dependencias para Monitor del Sistema
Detecta la distribución y instala las dependencias necesarias automáticamente
"""

import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path


class DependencyInstaller:
    """Instalador de dependencias automático"""
    
    def __init__(self):
        self.system_info = self.detect_system()
        self.required_packages = {
            'python_packages': ['PyQt5>=5.15.0', 'psutil>=5.8.0', 'matplotlib>=3.5.0'],
            'system_packages': {
                'debian': ['python3', 'python3-pip', 'python3-pyqt5', 'python3-psutil', 'python3-matplotlib', 'policykit-1'],
                'fedora': ['python3', 'python3-pip', 'python3-PyQt5', 'python3-psutil', 'python3-matplotlib', 'polkit'],
                'arch': ['python', 'python-pip', 'python-pyqt5', 'python-psutil', 'python-matplotlib', 'polkit'],
                'opensuse': ['python3', 'python3-pip', 'python3-qt5', 'python3-psutil', 'python3-matplotlib', 'polkit']
            }
        }
        
    def detect_system(self):
        """Detectar información del sistema"""
        info = {
            'os': platform.system(),
            'distribution': 'unknown',
            'version': platform.release(),
            'architecture': platform.machine()
        }
        
        # Detectar distribución Linux
        if info['os'] == 'Linux':
            info['distribution'] = self.detect_linux_distribution()
            
        return info
        
    def detect_linux_distribution(self):
        """Detectar distribución específica de Linux"""
        # Intentar leer /etc/os-release
        try:
            with open('/etc/os-release', 'r') as f:
                content = f.read()
                
            for line in content.split('\n'):
                if line.startswith('ID='):
                    distro_id = line.split('=')[1].strip('"').lower()
                    
                    # Mapear IDs a familias de distribuciones
                    if distro_id in ['ubuntu', 'debian', 'linuxmint', 'elementary']:
                        return 'debian'
                    elif distro_id in ['fedora', 'centos', 'rhel', 'rocky', 'almalinux']:
                        return 'fedora'
                    elif distro_id in ['arch', 'manjaro', 'endeavouros']:
                        return 'arch'
                    elif distro_id in ['opensuse', 'opensuse-leap', 'opensuse-tumbleweed']:
                        return 'opensuse'
                    else:
                        return distro_id
                        
        except FileNotFoundError:
            pass
            
        # Intentar otros métodos
        if shutil.which('apt-get'):
            return 'debian'
        elif shutil.which('dnf') or shutil.which('yum'):
            return 'fedora'
        elif shutil.which('pacman'):
            return 'arch'
        elif shutil.which('zypper'):
            return 'opensuse'
            
        return 'unknown'
        
    def print_info(self, message):
        """Imprimir mensaje informativo"""
        print(f"[INFO] {message}")
        
    def print_success(self, message):
        """Imprimir mensaje de éxito"""
        print(f"[OK] {message}")
        
    def print_warning(self, message):
        """Imprimir advertencia"""
        print(f"[WARN] {message}")
        
    def print_error(self, message):
        """Imprimir error"""
        print(f"[ERROR] {message}")
        
    def run_command(self, command, check=True, shell=False):
        """Ejecutar comando del sistema"""
        try:
            self.print_info(f"Ejecutando: {' '.join(command) if isinstance(command, list) else command}")
            result = subprocess.run(
                command, 
                shell=shell, 
                check=check, 
                capture_output=True, 
                text=True
            )
            return result
        except subprocess.CalledProcessError as e:
            self.print_error(f"Error ejecutando comando: {e}")
            self.print_error(f"stdout: {e.stdout}")
            self.print_error(f"stderr: {e.stderr}")
            return None
            
    def check_python_version(self):
        """Verificar versión de Python"""
        self.print_info("Verificando versión de Python...")
        
        version = sys.version_info
        if version.major == 3 and version.minor >= 7:
            self.print_success(f"Python {version.major}.{version.minor}.{version.micro} OK")
            return True
        else:
            self.print_error(f"Python {version.major}.{version.minor} encontrado, se requiere 3.7+")
            return False
            
    def check_package_manager(self):
        """Verificar que el gestor de paquetes esté disponible"""
        distribution = self.system_info['distribution']
        
        managers = {
            'debian': ['apt-get', 'apt'],
            'fedora': ['dnf', 'yum'],
            'arch': ['pacman'],
            'opensuse': ['zypper']
        }
        
        if distribution in managers:
            for manager in managers[distribution]:
                if shutil.which(manager):
                    self.print_success(f"Gestor de paquetes {manager} encontrado")
                    return manager
                    
        self.print_error("No se encontró gestor de paquetes compatible")
        return None
        
    def install_system_packages(self):
        """Instalar paquetes del sistema"""
        distribution = self.system_info['distribution']
        
        if distribution not in self.required_packages['system_packages']:
            self.print_error(f"Distribución {distribution} no soportada automáticamente")
            return False
            
        packages = self.required_packages['system_packages'][distribution]
        package_manager = self.check_package_manager()
        
        if not package_manager:
            return False
            
        # Comandos de instalación por distribución
        install_commands = {
            'debian': {
                'update': ['sudo', 'apt-get', 'update'],
                'install': ['sudo', 'apt-get', 'install', '-y'] + packages
            },
            'fedora': {
                'update': ['sudo', package_manager, 'check-update'],
                'install': ['sudo', package_manager, 'install', '-y'] + packages
            },
            'arch': {
                'update': ['sudo', 'pacman', '-Sy'],
                'install': ['sudo', 'pacman', '-S', '--noconfirm'] + packages
            },
            'opensuse': {
                'update': ['sudo', 'zypper', 'refresh'],
                'install': ['sudo', 'zypper', 'install', '-y'] + packages
            }
        }
        
        commands = install_commands.get(distribution)
        if not commands:
            return False
            
        # Actualizar repositorios
        self.print_info("Actualizando repositorios...")
        if distribution != 'fedora':  # dnf check-update puede fallar sin ser error
            result = self.run_command(commands['update'], check=False)
        else:
            self.run_command(commands['update'], check=False)
            
        # Instalar paquetes
        self.print_info(f"Instalando paquetes del sistema: {', '.join(packages)}")
        result = self.run_command(commands['install'])
        
        if result and result.returncode == 0:
            self.print_success("Paquetes del sistema instalados correctamente")
            return True
        else:
            self.print_error("Error instalando paquetes del sistema")
            return False
            
    def check_python_packages(self):
        """Verificar paquetes Python"""
        self.print_info("Verificando paquetes Python...")
        
        missing_packages = []
        
        # Verificar PyQt5
        try:
            import PyQt5
            self.print_success("PyQt5 OK")
        except ImportError:
            missing_packages.append('PyQt5')
            
        # Verificar psutil
        try:
            import psutil
            self.print_success("psutil OK")
        except ImportError:
            missing_packages.append('psutil')
            
        # Verificar matplotlib (opcional)
        try:
            import matplotlib
            self.print_success("matplotlib OK")
        except ImportError:
            self.print_warning("matplotlib no encontrado (opcional)")
            
        return missing_packages
        
    def install_python_packages(self, packages=None):
        """Instalar paquetes Python con pip"""
        if packages is None:
            packages = self.required_packages['python_packages']
            
        self.print_info(f"Instalando paquetes Python: {', '.join(packages)}")
        
        # Intentar instalación con --user primero
        cmd = [sys.executable, '-m', 'pip', 'install', '--user'] + packages
        result = self.run_command(cmd, check=False)
        
        if result and result.returncode == 0:
            self.print_success("Paquetes Python instalados correctamente")
            return True
        else:
            # Intentar instalación global
            self.print_warning("Instalación de usuario falló, intentando instalación global...")
            cmd = ['sudo', sys.executable, '-m', 'pip', 'install'] + packages
            result = self.run_command(cmd, check=False)
            
            if result and result.returncode == 0:
                self.print_success("Paquetes Python instalados globalmente")
                return True
            else:
                self.print_error("Error instalando paquetes Python")
                return False
                
    def create_virtual_environment(self):
        """Crear entorno virtual"""
        venv_path = Path.home() / '.local' / 'share' / 'system-monitor' / 'venv'
        
        if venv_path.exists():
            self.print_info(f"Entorno virtual ya existe en {venv_path}")
            return str(venv_path)
            
        self.print_info(f"Creando entorno virtual en {venv_path}")
        
        try:
            venv_path.parent.mkdir(parents=True, exist_ok=True)
            result = self.run_command([sys.executable, '-m', 'venv', str(venv_path)])
            
            if result and result.returncode == 0:
                self.print_success(f"Entorno virtual creado en {venv_path}")
                
                # Instalar paquetes en el entorno virtual
                pip_path = venv_path / 'bin' / 'pip'
                if not pip_path.exists():
                    pip_path = venv_path / 'Scripts' / 'pip.exe'  # Windows
                    
                if pip_path.exists():
                    cmd = [str(pip_path), 'install'] + self.required_packages['python_packages']
                    result = self.run_command(cmd)
                    
                    if result and result.returncode == 0:
                        self.print_success("Paquetes instalados en entorno virtual")
                        return str(venv_path)
                        
                self.print_error("Error instalando paquetes en entorno virtual")
                return None
            else:
                self.print_error("Error creando entorno virtual")
                return None
                
        except Exception as e:
            self.print_error(f"Error creando entorno virtual: {e}")
            return None
            
    def create_launcher_script(self):
        """Crear script de lanzamiento"""
        launcher_dir = Path.home() / '.local' / 'bin'
        launcher_dir.mkdir(parents=True, exist_ok=True)
        
        launcher_path = launcher_dir / 'system-monitor'
        
        # Determinar ruta de Python a usar
        venv_path = Path.home() / '.local' / 'share' / 'system-monitor' / 'venv'
        if venv_path.exists():
            python_path = venv_path / 'bin' / 'python'
        else:
            python_path = sys.executable
            
        # Script de lanzamiento
        launcher_content = f"""#!/bin/bash
# Launcher script for System Monitor

export PYTHONPATH="$PYTHONPATH:{Path(__file__).parent.parent}"
cd "{Path(__file__).parent.parent}"
exec "{python_path}" main.py "$@"
"""

        try:
            with open(launcher_path, 'w') as f:
                f.write(launcher_content)
                
            # Hacer ejecutable
            os.chmod(launcher_path, 0o755)
            
            self.print_success(f"Script de lanzamiento creado en {launcher_path}")
            return str(launcher_path)
            
        except Exception as e:
            self.print_error(f"Error creando script de lanzamiento: {e}")
            return None
            
    def create_desktop_entry(self):
        """Crear entrada de escritorio"""
        desktop_dir = Path.home() / '.local' / 'share' / 'applications'
        desktop_dir.mkdir(parents=True, exist_ok=True)
        
        desktop_path = desktop_dir / 'system-monitor.desktop'
        
        launcher_path = Path.home() / '.local' / 'bin' / 'system-monitor'
        
        desktop_content = f"""[Desktop Entry]
Name=Monitor del Sistema
Name[en]=System Monitor
Comment=Aplicación de monitoreo y gestión del sistema
Comment[en]=System monitoring and management application
Exec={launcher_path}
Icon=utilities-system-monitor
Terminal=false
Type=Application
Categories=System;Monitor;
Keywords=system;monitor;processes;resources;
StartupNotify=true
"""

        try:
            with open(desktop_path, 'w') as f:
                f.write(desktop_content)
                
            # Hacer ejecutable
            os.chmod(desktop_path, 0o755)
            
            self.print_success(f"Entrada de escritorio creada en {desktop_path}")
            return str(desktop_path)
            
        except Exception as e:
            self.print_error(f"Error creando entrada de escritorio: {e}")
            return None
            
    def install(self, use_system_packages=True, create_venv=False):
        """Proceso principal de instalación"""
        print("=" * 50)
        print("Instalador de Monitor del Sistema")
        print("=" * 50)
        
        # Verificar Python
        if not self.check_python_version():
            return False
            
        # Mostrar información del sistema
        self.print_info(f"Sistema: {self.system_info['os']}")
        self.print_info(f"Distribución: {self.system_info['distribution']}")
        self.print_info(f"Arquitectura: {self.system_info['architecture']}")
        
        success = True
        
        # Instalar paquetes del sistema si se solicita
        if use_system_packages:
            if not self.install_system_packages():
                self.print_warning("Error instalando paquetes del sistema, intentando con pip...")
                success = False
                
        # Verificar paquetes Python
        missing_packages = self.check_python_packages()
        
        if missing_packages:
            if create_venv:
                # Crear entorno virtual e instalar ahí
                venv_path = self.create_virtual_environment()
                if not venv_path:
                    success = False
            else:
                # Instalar con pip
                if not self.install_python_packages(missing_packages):
                    success = False
                    
        # Crear scripts de lanzamiento
        if success:
            self.create_launcher_script()
            self.create_desktop_entry()
            
        print("\n" + "=" * 50)
        if success:
            self.print_success("Instalación completada exitosamente!")
            print("\nPuedes ejecutar la aplicación con:")
            print("  system-monitor")
            print("o desde el menú de aplicaciones")
        else:
            self.print_error("La instalación tuvo errores")
            
        return success


def main():
    """Función principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Instalador de dependencias para Monitor del Sistema')
    parser.add_argument('--no-system-packages', action='store_true', 
                       help='No instalar paquetes del sistema, solo Python')
    parser.add_argument('--create-venv', action='store_true',
                       help='Crear entorno virtual para la instalación')
    parser.add_argument('--check-only', action='store_true',
                       help='Solo verificar dependencias, no instalar')
    
    args = parser.parse_args()
    
    installer = DependencyInstaller()
    
    if args.check_only:
        print("Verificando dependencias...")
        installer.check_python_version()
        missing = installer.check_python_packages()
        if missing:
            print(f"Paquetes faltantes: {', '.join(missing)}")
            sys.exit(1)
        else:
            print("Todas las dependencias están instaladas")
            sys.exit(0)
    else:
        success = installer.install(
            use_system_packages=not args.no_system_packages,
            create_venv=args.create_venv
        )
        sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()