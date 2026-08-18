# -*- mode: python ; coding: utf-8 -*-

import os

a = Analysis(
    ['startdms.py'],
    pathex=['DMS_Server', 'DMS_Client'],
    binaries=[],
    datas=[
        ('DMS_Server', 'DMS_Server'),
        ('DMS_Client', 'DMS_Client')
    ],
    hiddenimports=[
        'flask',
        'flask_cors',
        'pymysql',
        'cryptography',
        'requests',
        'werkzeug',
        'jinja2',
        'markupsafe',
        'itsdangerous',
        'click'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='startdms',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

