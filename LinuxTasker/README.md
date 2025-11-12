# 🖥️ Monitor del Sistema

Una aplicación de escritorio completa para monitoreo y gestión del sistema Linux, desarrollada con Python y PyQt5.

## 📋 Descripción

Monitor del Sistema es una aplicación de escritorio que ofrece una interfaz gráfica moderna y fácil de usar para supervisar y gestionar diferentes aspectos del sistema operativo Linux. Similar al Administrador de Tareas de Windows, pero diseñado específicamente para sistemas Linux con funcionalidades avanzadas.

## ✨ Características Principales

### 🔧 Gestión de Procesos
- **Vista detallada de procesos**: PID, nombre, uso de CPU, memoria, estado y usuario
- **Terminación de procesos**: Terminar (SIGTERM) o forzar cierre (SIGKILL)
- **Filtrado y búsqueda**: Buscar procesos por nombre
- **Actualización en tiempo real**: Monitoreo automático con intervalo configurable
- **Información detallada**: Ver información completa de cada proceso

### 📊 Monitoreo de Recursos
- **CPU**: Uso total y por núcleo con gráficos en tiempo real
- **Memoria RAM**: Uso actual, disponible, caché y buffers
- **SWAP**: Monitoreo del espacio de intercambio
- **Red**: Velocidad de subida/bajada, estadísticas de tráfico
- **Discos**: Uso de almacenamiento, I/O de lectura/escritura
- **Temperatura**: Monitoreo de sensores térmicos (si están disponibles)

### ⚙️ Servicios del Sistema (systemd)
- **Lista completa de servicios**: Servicios del sistema y usuario
- **Control de servicios**: Iniciar, detener, reiniciar servicios
- **Gestión de autoarranque**: Habilitar/deshabilitar servicios
- **Filtros avanzados**: Por estado, tipo y búsqueda por nombre
- **Información detallada**: Estado, descripción y configuración

### 🚀 Programas de Inicio Automático
- **Gestión de autostart**: Archivos .desktop y servicios systemd
- **Control granular**: Habilitar/deshabilitar programas de inicio
- **Creación de entradas**: Asistente para crear nuevas entradas de autostart
- **Múltiples fuentes**: Aplicaciones del usuario y del sistema
- **Edición segura**: Modificación segura de entradas existentes

### 💻 Información del Sistema
- **Hardware**: CPU, memoria, GPU, almacenamiento
- **Sistema operativo**: Distribución, kernel, arquitectura
- **Uptime**: Tiempo de actividad y última fecha de arranque
- **Usuarios**: Sesiones activas y usuarios conectados
- **Red**: Interfaces de red, direcciones IP, estadísticas

## 🛠️ Requisitos del Sistema

### Requisitos Mínimos
- **Sistema Operativo**: Linux (Ubuntu 18.04+, Fedora 30+, Arch Linux, etc.)
- **Python**: 3.7 o superior
- **Memoria RAM**: 512 MB disponible
- **Espacio en disco**: 100 MB para la aplicación
- **Resolución**: 1024x768 píxeles mínima

### Dependencias Principales
- **PyQt5**: Framework de interfaz gráfica
- **psutil**: Librería para información del sistema
- **matplotlib**: Gráficos y visualización (opcional)

## 📦 Instalación

### Método 1: Instalación desde Código Fuente

#### 1. Clonar el repositorio
```bash
git clone https://github.com/systemmonitor/system-monitor.git
cd system-monitor
```

#### 2. Instalar dependencias del sistema
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip python3-venv python3-pyqt5 python3-psutil

# Fedora/CentOS
sudo dnf install python3 python3-pip python3-PyQt5 python3-psutil

# Arch Linux
sudo pacman -S python python-pip python-pyqt5 python-psutil
```

#### 3. Crear entorno virtual
```bash
python3 -m venv venv
source venv/bin/activate  # En Linux/Mac
# venv\\Scripts\\activate  # En Windows
```

#### 4. Instalar dependencias de Python
```bash
pip install -r requirements.txt
```

#### 5. Ejecutar la aplicación
```bash
python main.py
```

### Método 2: Instalación con pip
```bash
pip install system-monitor
system-monitor
```

### Método 3: Instalación desde .deb (Ubuntu/Debian)
```bash
# Descargar el paquete .deb desde releases
sudo dpkg -i system-monitor_1.0.0_amd64.deb
sudo apt-get install -f  # Resolver dependencias si es necesario
```

## 🚀 Uso

### Inicio de la Aplicación
```bash
# Desde código fuente
python main.py

# Si se instaló globalmente
system-monitor
```

### Navegación por Pestañas

#### 🔧 Pestaña Procesos
1. **Ver procesos**: Lista automáticamente todos los procesos del sistema
2. **Buscar**: Utiliza el campo de búsqueda para filtrar por nombre
3. **Seleccionar proceso**: Haz clic en una fila para seleccionar un proceso
4. **Terminar proceso**: Usa los botones "Terminar" o "Forzar Cierre"
5. **Ver detalles**: Haz clic en "Información" para detalles completos

#### 📊 Pestaña Recursos
1. **Monitoreo en tiempo real**: Los gráficos se actualizan automáticamente
2. **Ver detalles**: Información detallada en las tablas inferiores
3. **Interpretar colores**: 
   - Verde: Uso normal
   - Amarillo: Uso moderado
   - Rojo: Uso alto o crítico

#### ⚙️ Pestaña Servicios
1. **Explorar servicios**: Lista todos los servicios systemd
2. **Filtrar**: Usa los filtros por estado o tipo
3. **Controlar servicios**: Selecciona un servicio y usa los botones de control
4. **Gestionar autoarranque**: Habilitar/deshabilitar inicio automático

#### 🚀 Pestaña Inicio
1. **Gestión**: Pestaña principal para ver entradas existentes
2. **Crear nueva**: Pestaña para agregar nuevas entradas de autostart
3. **Modificar**: Habilitar/deshabilitar programas de inicio
4. **Eliminar**: Remover entradas de usuario (no del sistema)

#### 💻 Pestaña Sistema
1. **Información general**: Panel izquierdo con datos básicos
2. **Detalles técnicos**: Panel derecho con información avanzada
3. **Actualizar**: Botón para refrescar toda la información

### Funciones Avanzadas

#### Cambio de Tema
- **Acceso**: Menú Ver → Cambiar Tema (Ctrl+T)
- **Opciones**: Tema claro y tema oscuro
- **Persistencia**: Se guarda automáticamente

#### Configuración de Actualización
- **Intervalos**: Configurable por pestaña
- **Auto-actualización**: Activar/desactivar por módulo
- **Manual**: Botón F5 o Actualizar para refrescar

#### Icono en Bandeja del Sistema
- **Minimizar**: La aplicación se minimiza a la bandeja
- **Menú contextual**: Clic derecho para opciones
- **Restaurar**: Doble clic para restaurar ventana

## ⚙️ Configuración

### Archivo de Configuración
La aplicación guarda su configuración en:
- **Linux**: `~/.config/system-monitor/system_monitor.json`
- **Windows**: `%APPDATA%/SystemMonitor/system_monitor.json`

### Opciones Configurables
```json
{
    "theme": "light",
    "update_intervals": {
        "processes": 3000,
        "resources": 2000,
        "services": 10000
    },
    "display": {
        "show_system_tray": true,
        "minimize_to_tray": true,
        "show_notifications": true
    }
}
```

### Personalización
- **Intervalos de actualización**: Modificar en Configuración
- **Filtros por defecto**: Se guardan automáticamente
- **Tamaño de ventana**: Se recuerda entre sesiones
- **Posición de paneles**: Divisores ajustables

## 🔧 Solución de Problemas

### Problemas Comunes

#### La aplicación no inicia
```bash
# Verificar Python
python3 --version  # Debe ser 3.7+

# Verificar PyQt5
python3 -c "import PyQt5; print('PyQt5 OK')"

# Verificar psutil
python3 -c "import psutil; print('psutil OK')"

# Instalar dependencias faltantes
pip install -r requirements.txt
```

#### No se pueden controlar servicios
```bash
# Verificar permisos
which pkexec  # Debe existir para elevación de privilegios

# Instalar PolicyKit
sudo apt install policykit-1  # Ubuntu/Debian
sudo dnf install polkit       # Fedora/CentOS
```

#### Gráficos no aparecen
```bash
# Instalar matplotlib
pip install matplotlib

# Verificar instalación
python3 -c "import matplotlib; print('matplotlib OK')"
```

#### Problemas de permisos
```bash
# Verificar grupo de usuario
groups $USER

# Agregar a grupos necesarios (si es necesario)
sudo usermod -a -G adm,systemd-journal $USER
```

### Logs y Debug
```bash
# Habilitar modo debug (editar config o línea de comando)
python main.py --debug

# Ver logs
tail -f ~/.config/system-monitor/system_monitor.log
```

### Reinstalación Limpia
```bash
# Remover configuración
rm -rf ~/.config/system-monitor/

# Reinstalar dependencias
pip uninstall PyQt5 psutil matplotlib
pip install -r requirements.txt
```

## 🤝 Contribuir

### Reportar Problemas
1. Usar el [sistema de issues](https://github.com/systemmonitor/system-monitor/issues)
2. Incluir información del sistema
3. Adjuntar logs si es relevante
4. Describir pasos para reproducir

### Desarrollo
```bash
# Fork del proyecto
git clone https://github.com/tu-usuario/system-monitor.git
cd system-monitor

# Crear rama para feature
git checkout -b feature/nueva-funcionalidad

# Configurar entorno de desarrollo
python3 -m venv dev-env
source dev-env/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Ejecutar tests
pytest

# Formatear código
black .
flake8 .
```

### Estructura del Proyecto
```
system-monitor/
├── main.py                 # Punto de entrada principal
├── modules/                # Módulos de pestañas
│   ├── processes_tab.py    # Gestión de procesos
│   ├── resources_tab.py    # Monitoreo de recursos
│   ├── services_tab.py     # Servicios systemd
│   ├── startup_tab.py      # Programas de inicio
│   └── system_info_tab.py  # Información del sistema
├── utils/                  # Utilidades
│   ├── config.py           # Gestor de configuración
│   ├── theme_manager.py    # Gestión de temas
│   └── logger.py           # Sistema de logging
├── assets/                 # Recursos (iconos, etc.)
├── tests/                  # Tests unitarios
└── docs/                   # Documentación
```

## 📄 Licencia

Este proyecto está licenciado bajo la Licencia MIT. Ver el archivo [LICENSE](LICENSE) para detalles.

## 👥 Autores

- **Equipo Monitor del Sistema** - *Desarrollo inicial* - [SystemMonitor](https://github.com/systemmonitor)

## 🙏 Reconocimientos

- **PyQt5**: Framework de interfaz gráfica
- **psutil**: Librería de información del sistema
- **matplotlib**: Visualización de gráficos
- **Comunidad Linux**: Inspiración y feedback

## 📞 Soporte

- **Documentación**: [Wiki del proyecto](https://github.com/systemmonitor/system-monitor/wiki)
- **Issues**: [Reportar problemas](https://github.com/systemmonitor/system-monitor/issues)
- **Discusiones**: [Foro de la comunidad](https://github.com/systemmonitor/system-monitor/discussions)
- **Email**: contact@systemmonitor.local

## 🔄 Roadmap

### Versión 1.1 (Próximamente)
- [ ] Alertas y notificaciones personalizables
- [ ] Exportación de datos a CSV/JSON
- [ ] Plugins y extensiones
- [ ] Modo servidor (web interface)

### Versión 1.2 (Futuro)
- [ ] Soporte para contenedores (Docker/LXC)
- [ ] Monitoreo de red avanzado
- [ ] Benchmarks integrados
- [ ] Comparación histórica de rendimiento

---

**Monitor del Sistema v1.0** - Una herramienta potente y fácil de usar para administradores de sistema y usuarios avanzados de Linux.