#!/bin/bash
# -*- coding: utf-8 -*-
"""
Script de ejecución para Monitor del Sistema
Verifica dependencias y ejecuta la aplicación
"""

set -e  # Salir en caso de error

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Información del script
SCRIPT_NAME="Monitor del Sistema"
SCRIPT_VERSION="1.0.0"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Funciones de utilidad
print_header() {
    echo -e "${BLUE}=================================${NC}"
    echo -e "${BLUE}  $SCRIPT_NAME v$SCRIPT_VERSION${NC}"
    echo -e "${BLUE}=================================${NC}"
    echo
}

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[OK]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Verificar si el comando existe
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Verificar versión de Python
check_python() {
    print_info "Verificando Python..."
    
    if ! command_exists python3; then
        print_error "Python 3 no está instalado"
        return 1
    fi
    
    PYTHON_VERSION=$(python3 -c "import sys; print('.'.join(map(str, sys.version_info[:2])))")
    REQUIRED_VERSION="3.7"
    
    if python3 -c "import sys; exit(0 if sys.version_info >= (3, 7) else 1)"; then
        print_success "Python $PYTHON_VERSION OK"
        return 0
    else
        print_error "Python $PYTHON_VERSION encontrado, se requiere $REQUIRED_VERSION o superior"
        return 1
    fi
}

# Verificar dependencias Python
check_python_deps() {
    print_info "Verificando dependencias Python..."
    
    local deps_ok=true
    
    # PyQt5
    if python3 -c "import PyQt5" 2>/dev/null; then
        print_success "PyQt5 OK"
    else
        print_error "PyQt5 no encontrado"
        deps_ok=false
    fi
    
    # psutil
    if python3 -c "import psutil" 2>/dev/null; then
        print_success "psutil OK"
    else
        print_error "psutil no encontrado"
        deps_ok=false
    fi
    
    # matplotlib (opcional)
    if python3 -c "import matplotlib" 2>/dev/null; then
        print_success "matplotlib OK"
    else
        print_warning "matplotlib no encontrado (opcional, para gráficos avanzados)"
    fi
    
    if [ "$deps_ok" = true ]; then
        return 0
    else
        return 1
    fi
}

# Instalar dependencias automáticamente
install_deps() {
    print_info "Intentando instalar dependencias automáticamente..."
    
    # Detectar distribución
    if command_exists apt-get; then
        # Debian/Ubuntu
        print_info "Detectado sistema basado en Debian/Ubuntu"
        sudo apt-get update
        sudo apt-get install -y python3-pyqt5 python3-psutil python3-matplotlib
    elif command_exists dnf; then
        # Fedora
        print_info "Detectado Fedora"
        sudo dnf install -y python3-PyQt5 python3-psutil python3-matplotlib
    elif command_exists yum; then
        # CentOS/RHEL
        print_info "Detectado CentOS/RHEL"
        sudo yum install -y python3-PyQt5 python3-psutil python3-matplotlib
    elif command_exists pacman; then
        # Arch Linux
        print_info "Detectado Arch Linux"
        sudo pacman -S --noconfirm python-pyqt5 python-psutil python-matplotlib
    elif command_exists zypper; then
        # openSUSE
        print_info "Detectado openSUSE"
        sudo zypper install -y python3-qt5 python3-psutil python3-matplotlib
    else
        print_warning "Distribución no reconocida, intentando con pip..."
        if command_exists pip3; then
            pip3 install --user PyQt5 psutil matplotlib
        else
            print_error "No se pudo instalar dependencias automáticamente"
            return 1
        fi
    fi
}

# Verificar permisos del sistema
check_permissions() {
    print_info "Verificando permisos del sistema..."
    
    # Verificar acceso a /proc
    if [ -r "/proc/cpuinfo" ]; then
        print_success "Acceso a /proc OK"
    else
        print_warning "Acceso limitado a /proc"
    fi
    
    # Verificar systemctl
    if command_exists systemctl; then
        print_success "systemctl disponible"
    else
        print_warning "systemctl no disponible (algunas funciones estarán limitadas)"
    fi
    
    # Verificar pkexec para privilegios
    if command_exists pkexec; then
        print_success "pkexec disponible para elevación de privilegios"
    else
        print_warning "pkexec no disponible (control de servicios del sistema limitado)"
    fi
}

# Crear directorio de configuración
create_config_dir() {
    CONFIG_DIR="$HOME/.config/system-monitor"
    if [ ! -d "$CONFIG_DIR" ]; then
        print_info "Creando directorio de configuración..."
        mkdir -p "$CONFIG_DIR"
        print_success "Directorio de configuración creado: $CONFIG_DIR"
    fi
}

# Función principal de ejecución
run_application() {
    print_info "Iniciando Monitor del Sistema..."
    
    cd "$PROJECT_DIR"
    
    # Verificar si existe main.py
    if [ ! -f "main.py" ]; then
        print_error "main.py no encontrado en $PROJECT_DIR"
        exit 1
    fi
    
    # Ejecutar aplicación
    python3 main.py "$@"
}

# Mostrar ayuda de uso
show_usage() {
    echo "Uso: $0 [opciones]"
    echo
    echo "Opciones:"
    echo "  -h, --help          Mostrar esta ayuda"
    echo "  -c, --check         Solo verificar dependencias"
    echo "  -i, --install       Instalar dependencias automáticamente"
    echo "  -v, --version       Mostrar versión"
    echo "  --debug             Ejecutar en modo debug"
    echo "  --no-check          Omitir verificación de dependencias"
    echo
    echo "Ejemplos:"
    echo "  $0                  Ejecutar aplicación normalmente"
    echo "  $0 --check         Solo verificar sistema"
    echo "  $0 --install       Instalar dependencias y ejecutar"
    echo "  $0 --debug         Ejecutar con información de debug"
}

# Función principal
main() {
    local check_only=false
    local install_deps_flag=false
    local skip_check=false
    local debug_mode=false
    
    # Procesar argumentos
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_usage
                exit 0
                ;;
            -c|--check)
                check_only=true
                shift
                ;;
            -i|--install)
                install_deps_flag=true
                shift
                ;;
            -v|--version)
                echo "$SCRIPT_NAME v$SCRIPT_VERSION"
                exit 0
                ;;
            --debug)
                debug_mode=true
                shift
                ;;
            --no-check)
                skip_check=true
                shift
                ;;
            *)
                # Pasar argumentos desconocidos a la aplicación
                break
                ;;
        esac
    done
    
    print_header
    
    # Verificar dependencias (a menos que se omita)
    if [ "$skip_check" = false ]; then
        if ! check_python; then
            print_error "Verificación de Python falló"
            exit 1
        fi
        
        if ! check_python_deps; then
            if [ "$install_deps_flag" = true ]; then
                install_deps
                # Verificar nuevamente después de la instalación
                if ! check_python_deps; then
                    print_error "La instalación de dependencias falló"
                    exit 1
                fi
            else
                print_error "Dependencias faltantes. Usa --install para instalar automáticamente"
                print_info "O instala manualmente:"
                print_info "  Ubuntu/Debian: sudo apt install python3-pyqt5 python3-psutil"
                print_info "  Fedora: sudo dnf install python3-PyQt5 python3-psutil"
                print_info "  Arch Linux: sudo pacman -S python-pyqt5 python-psutil"
                exit 1
            fi
        fi
        
        check_permissions
        create_config_dir
    fi
    
    # Si solo verificar, salir aquí
    if [ "$check_only" = true ]; then
        print_success "Verificación completada"
        exit 0
    fi
    
    # Configurar modo debug
    if [ "$debug_mode" = true ]; then
        export SYSTEM_MONITOR_DEBUG=1
        print_info "Modo debug activado"
    fi
    
    # Ejecutar aplicación
    print_success "Sistema verificado, iniciando aplicación..."
    echo
    
    run_application "$@"
}

# Manejo de señales
trap 'print_error "Ejecución interrumpida"; exit 1' INT TERM

# Ejecutar función principal
main "$@"