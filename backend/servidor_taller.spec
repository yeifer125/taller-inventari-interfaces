# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec — Servidor del Taller Hermanos Ugalde (Windows .exe)

Compilar EN WINDOWS con:
    pip install pyinstaller
    pyinstaller servidor_taller.spec

Resultado: dist/ServidorTaller/ServidorTaller.exe
Los datos (base de datos, reportes, .env) se guardan JUNTO al .exe.
"""

import os

block_cipher = None

BACKEND = os.path.abspath('.')
RAIZ = os.path.abspath('..')

a = Analysis(
    ['app.py'],
    pathex=[BACKEND],
    binaries=[],
    datas=[
        # Dashboard web empaquetado dentro del .exe
        (os.path.join(RAIZ, 'web_dashboard'), 'web_dashboard'),
    ],
    hiddenimports=[
        # Flask-SocketIO y sus backends
        'engineio.async_drivers.threading',
        'socketio',
        'flask_socketio',
        # SQLAlchemy dialects
        'sqlalchemy.dialects.sqlite',
        # Reportes
        'reportlab.graphics.barcode',
        'openpyxl',
        # Módulos locales cargados dinámicamente (import dentro de funciones)
        'analytics',
        'reportes',
        'models',
        'db',
        'paths',
        'hacienda',
        'hacienda.catalogos',
        'hacienda.clave',
        'hacienda.cliente_api',
        'hacienda.config',
        'hacienda.emisor',
        'hacienda.firma',
        'hacienda.xml_factura',
        'hacienda_integracion',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'pytest'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='ServidorTaller',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,   # ventana de consola: muestra la IP para los celulares
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='ServidorTaller',
)
