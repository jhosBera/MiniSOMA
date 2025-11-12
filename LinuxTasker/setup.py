#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setup script para Monitor del Sistema
"""

from setuptools import setup, find_packages
import os

# Leer el archivo README
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return ''

# Leer los requisitos
def read_requirements():
    req_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    requirements = []
    if os.path.exists(req_path):
        with open(req_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and not line.startswith('-'):
                    requirements.append(line)
    return requirements

setup(
    name='system-monitor',
    version='1.0.0',
    description='Aplicación de escritorio para monitoreo y gestión del sistema Linux',
    long_description=read_readme(),
    long_description_content_type='text/markdown',
    author='Monitor del Sistema Team',
    author_email='contact@systemmonitor.local',
    url='https://github.com/systemmonitor/system-monitor',
    
    # Paquetes
    packages=find_packages(),
    
    # Archivos de datos
    package_data={
        'system_monitor': [
            'assets/*.png',
            'assets/*.ico',
            'assets/*.svg',
        ]
    },
    
    # Dependencias
    install_requires=read_requirements(),
    
    # Dependencias opcionales
    extras_require={
        'dev': [
            'pytest>=6.0.0',
            'pytest-qt>=4.0.0',
            'black>=21.0.0',
            'flake8>=3.9.0',
            'mypy>=0.812',
        ],
        'charts': [
            'pyqtgraph>=0.12.0',
        ]
    },
    
    # Punto de entrada
    entry_points={
        'console_scripts': [
            'system-monitor=main:main',
        ],
    },
    
    # Metadatos
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: System Administrators',
        'Intended Audience :: End Users/Desktop',
        'License :: OSI Approved :: MIT License',
        'Operating System :: POSIX :: Linux',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Topic :: System :: Monitoring',
        'Topic :: System :: Systems Administration',
        'Topic :: Desktop Environment',
        'Environment :: X11 Applications :: Qt',
    ],
    
    # Requisitos de Python
    python_requires='>=3.7',
    
    # Licencia
    license='MIT',
    
    # Palabras clave
    keywords='system monitor linux desktop pyqt5 processes services resources',
    
    # Incluir archivos del manifiesto
    include_package_data=True,
    
    # ZIP seguro
    zip_safe=False,
)