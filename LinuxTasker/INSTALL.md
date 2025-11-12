# 🛠️ Guía de Instalación - Monitor del Sistema

Esta guía detalla los diferentes métodos para instalar Monitor del Sistema en tu distribución Linux.

## 📋 Requisitos Previos

### Requisitos del Sistema
- **Sistema Operativo**: Linux (cualquier distribución moderna)
- **Python**: 3.7 o superior
- **Arquitectura**: x86_64 (amd64) recomendado
- **Memoria**: 512 MB RAM disponible
- **Espacio**: 100 MB de almacenamiento libre

### Verificar Requisitos
```bash
# Verificar versión de Python
python3 --version

# Verificar arquitectura del sistema
uname -m

# Verificar memoria disponible
free -h

# Verificar espacio en disco
df -h /
```

## 🐧 Instalación por Distribución

### Ubuntu / Debian

#### Método 1: Repositorios del Sistema (Recomendado)
```bash
# Actualizar repositorios
sudo apt update

# Instalar dependencias del sistema
sudo apt install python3 python3-pip python3-venv python3-dev
sudo apt install python3-pyqt5 python3-psutil python3-matplotlib
sudo apt install systemd policykit-1 lspci

# Instalar aplicación
pip3 install system-monitor
```

#### Método 2: Código Fuente
```bash
# Clonar repositorio
git clone https://github.com/systemmonitor/system-monitor.git
cd system-monitor

# Instalar dependencias
sudo apt install python3-pyqt5-dev python3-psutil python3-matplotlib
pip3 install -r requirements.txt

# Ejecutar
python3 main.py
```

#### Método 3: Paquete .deb
```bash
# Descargar paquete desde GitHub Releases
wget https://github.com/systemmonitor/system-monitor/releases/download/v1.0.0/system-monitor_1.0.0_amd64.deb

# Instalar paquete
sudo dpkg -i system-monitor_1.0.0_amd64.deb
sudo apt-get install -f  # Resolver dependencias automáticamente
```

### Fedora / CentOS / RHEL

#### Método 1: DNF/YUM (Recomendado)
```bash
# Fedora
sudo dnf install python3 python3-pip python3-devel
sudo dnf install python3-PyQt5 python3-psutil python3-matplotlib
sudo dnf install systemd polkit pciutils

# CentOS/RHEL (habilitar EPEL primero)
sudo yum install epel-release
sudo yum install python3 python3-pip python3-devel
sudo yum install python3-PyQt5 python3-psutil python3-matplotlib

# Instalar aplicación
pip3 install --user system-monitor
```

#### Método 2: Código Fuente
```bash
# Clonar repositorio
git clone https://github.com/systemmonitor/system-monitor.git
cd system-monitor

# Instalar dependencias de desarrollo
sudo dnf groupinstall "Development Tools"
sudo dnf install python3-PyQt5-devel python3-psutil python3-matplotlib

# Instalar dependencias Python
pip3 install --user -r requirements.txt

# Ejecutar
python3 main.py
```

#### Método 3: Paquete RPM
```bash
# Descargar paquete
wget https://github.com/systemmonitor/system-monitor/releases/download/v1.0.0/system-monitor-1.0.0-1.x86_64.rpm

# Instalar
sudo rpm -ivh system-monitor-1.0.0-1.x86_64.rpm
# o con dnf para resolver dependencias automáticamente
sudo dnf install system-monitor-1.0.0-1.x86_64.rpm
```

### Arch Linux / Manjaro

#### Método 1: Pacman (Recomendado)
```bash
# Instalar dependencias
sudo pacman -S python python-pip python-pyqt5 python-psutil python-matplotlib
sudo pacman -S systemd polkit pciutils

# Instalar desde AUR (si está disponible)
yay -S system-monitor
# o
paru -S system-monitor
```

#### Método 2: Código Fuente
```bash
# Instalar herramientas de desarrollo
sudo pacman -S base-devel git

# Clonar repositorio
git clone https://github.com/systemmonitor/system-monitor.git
cd system-monitor

# Instalar dependencias
sudo pacman -S python-pyqt5 python-psutil python-matplotlib
pip install --user -r requirements.txt

# Ejecutar
python main.py
```

#### Método 3: PKGBUILD
```bash
# Crear PKGBUILD personalizado o usar desde AUR
git clone https://aur.archlinux.org/system-monitor.git
cd system-monitor
makepkg -si
```

### openSUSE

#### Método 1: Zypper
```bash
# openSUSE Leap/Tumbleweed
sudo zypper install python3 python3-pip python3-devel
sudo zypper install python3-qt5 python3-psutil python3-matplotlib
sudo zypper install systemd pciutils-devel

# Instalar aplicación
pip3 install --user system-monitor
```

#### Método 2: Código Fuente
```bash
# Instalar herramientas de desarrollo
sudo zypper install -t pattern devel_basis
sudo zypper install git

# Clonar e instalar
git clone https://github.com/systemmonitor/system-monitor.git
cd system-monitor
pip3 install --user -r requirements.txt
python3 main.py
```

### Otras Distribuciones

#### Distribuciones basadas en Debian
```bash
# Linux Mint, Elementary OS, etc.
sudo apt update
sudo apt install python3-pyqt5 python3-psutil python3-matplotlib
pip3 install system-monitor
```

#### Distribuciones basadas en Red Hat
```bash
# Rocky Linux, AlmaLinux, etc.
sudo dnf install python3-PyQt5 python3-psutil python3-matplotlib
pip3 install --user system-monitor
```

## 🐍 Instalación con pip

### Instalación Global
```bash
# Instalar globalmente (requiere sudo)
sudo pip3 install system-monitor

# Ejecutar
system-monitor
```

### Instalación de Usuario
```bash
# Instalar solo para el usuario actual
pip3 install --user system-monitor

# Agregar ~/.local/bin al PATH si es necesario
echo 'export PATH=$HOME/.local/bin:$PATH' >> ~/.bashrc
source ~/.bashrc

# Ejecutar
system-monitor
```

### Entorno Virtual (Recomendado para Desarrollo)
```bash
# Crear entorno virtual
python3 -m venv system-monitor-env

# Activar entorno
source system-monitor-env/bin/activate

# Instalar
pip install system-monitor

# Ejecutar
system-monitor

# Desactivar cuando termine
deactivate
```

## 📦 Instalación desde Código Fuente

### Método Detallado
```bash
# 1. Clonar repositorio
git clone https://github.com/systemmonitor/system-monitor.git
cd system-monitor

# 2. Verificar requisitos del sistema
python3 scripts/check_requirements.py

# 3. Instalar dependencias del sistema (según distribución)
# Ver secciones anteriores

# 4. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# 5. Actualizar pip
pip install --upgrade pip

# 6. Instalar dependencias Python
pip install -r requirements.txt

# 7. Instalar en modo desarrollo (opcional)
pip install -e .

# 8. Ejecutar aplicación
python main.py

# 9. O instalar y ejecutar
python setup.py install
system-monitor
```

### Instalación para Desarrollo
```bash
# Clonar con submódulos
git clone --recursive https://github.com/systemmonitor/system-monitor.git
cd system-monitor

# Instalar dependencias de desarrollo
pip install -r requirements-dev.txt

# Instalar en modo editable
pip install -e .

# Ejecutar tests
pytest

# Formatear código
black .
flake8 .

# Generar documentación
cd docs
make html
```

## 🔧 Configuración Post-Instalación

### Permisos del Sistema
```bash
# Verificar grupo de usuario (opcional, para funciones avanzadas)
groups $USER

# Agregar usuario a grupos relevantes si es necesario
sudo usermod -a -G adm,systemd-journal $USER

# Cerrar sesión y volver a iniciarla para aplicar cambios
```

### Crear Acceso Directo en el Escritorio
```bash
# Crear archivo .desktop
cat > ~/.local/share/applications/system-monitor.desktop << EOF
[Desktop Entry]
Name=Monitor del Sistema
Comment=Aplicación de monitoreo y gestión del sistema
Exec=system-monitor
Icon=system-monitor
Terminal=false
Type=Application
Categories=System;Monitor;
Keywords=system;monitor;processes;resources;
EOF

# Hacer ejecutable
chmod +x ~/.local/share/applications/system-monitor.desktop
```

### Configurar Inicio Automático (Opcional)
```bash
# Crear entrada de autostart
mkdir -p ~/.config/autostart
cat > ~/.config/autostart/system-monitor.desktop << EOF
[Desktop Entry]
Name=Monitor del Sistema
Exec=system-monitor --minimized
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
Type=Application
EOF
```

## ✅ Verificación de Instalación

### Prueba Básica
```bash
# Verificar instalación
system-monitor --version

# Verificar dependencias
python3 -c "
import sys
try:
    import PyQt5
    print('✓ PyQt5 OK')
except ImportError:
    print('✗ PyQt5 falta')

try:
    import psutil
    print('✓ psutil OK')
except ImportError:
    print('✗ psutil falta')

try:
    import matplotlib
    print('✓ matplotlib OK')
except ImportError:
    print('⚠ matplotlib opcional')
"

# Prueba de ejecución
system-monitor --test
```

### Script de Verificación
```bash
# Descargar script de verificación
wget https://raw.githubusercontent.com/systemmonitor/system-monitor/main/scripts/verify_installation.py

# Ejecutar verificación
python3 verify_installation.py
```

## 🔄 Actualización

### Actualizar desde pip
```bash
# Actualizar a la última versión
pip3 install --upgrade system-monitor

# Verificar nueva versión
system-monitor --version
```

### Actualizar desde Código Fuente
```bash
cd system-monitor
git pull origin main
pip install -r requirements.txt
python setup.py install
```

### Actualizar Paquete del Sistema
```bash
# Ubuntu/Debian
sudo apt update && sudo apt upgrade system-monitor

# Fedora
sudo dnf update system-monitor

# Arch Linux
sudo pacman -Syu system-monitor
```

## 🗑️ Desinstalación

### Desinstalar pip
```bash
pip3 uninstall system-monitor
```

### Desinstalar Paquete del Sistema
```bash
# Ubuntu/Debian
sudo apt remove system-monitor

# Fedora
sudo dnf remove system-monitor

# Arch Linux
sudo pacman -R system-monitor
```

### Limpieza Completa
```bash
# Remover configuración de usuario
rm -rf ~/.config/system-monitor/

# Remover accesos directos
rm -f ~/.local/share/applications/system-monitor.desktop
rm -f ~/.config/autostart/system-monitor.desktop

# Remover caché de Python
find ~/.cache -name "*system-monitor*" -exec rm -rf {} +
```

## 🆘 Solución de Problemas de Instalación

### Error: No se encuentra PyQt5
```bash
# Instalar PyQt5 específicamente
sudo apt install python3-pyqt5 python3-pyqt5-dev
# o
pip3 install PyQt5
```

### Error: Permisos insuficientes
```bash
# Usar instalación de usuario
pip3 install --user system-monitor

# O usar entorno virtual
python3 -m venv ~/system-monitor-env
source ~/system-monitor-env/bin/activate
pip install system-monitor
```

### Error: Dependencias del sistema faltantes
```bash
# Ubuntu/Debian
sudo apt install build-essential python3-dev

# Fedora
sudo dnf groupinstall "Development Tools"
sudo dnf install python3-devel

# Arch Linux
sudo pacman -S base-devel
```

### Error: matplotlib no funciona
```bash
# Instalar backend de matplotlib
sudo apt install python3-tk  # Ubuntu/Debian
sudo dnf install tkinter      # Fedora
sudo pacman -S tk             # Arch Linux

# O usar sin matplotlib
export SYSTEM_MONITOR_NO_MATPLOTLIB=1
system-monitor
```

### Problemas de Interfaz Gráfica
```bash
# Verificar servidor X
echo $DISPLAY

# Instalar fuentes necesarias
sudo apt install fonts-dejavu fonts-liberation

# Verificar tema Qt
export QT_STYLE_OVERRIDE=Fusion
system-monitor
```

---

Para más ayuda, consulta la [documentación completa](README.md) o reporta problemas en [GitHub Issues](https://github.com/systemmonitor/system-monitor/issues).