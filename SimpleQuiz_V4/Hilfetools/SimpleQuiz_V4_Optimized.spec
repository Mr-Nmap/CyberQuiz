# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# Nur benötigte Packages
excludes = [
    'torch', 'torchvision', 'torchaudio',  # PyTorch - NICHT BENÖTIGT
    'numpy', 'pandas', 'scipy',             # Data Science - NICHT BENÖTIGT
    'matplotlib', 'seaborn', 'plotly',      # Plotting - NICHT BENÖTIGT
    'cv2', 'opencv',                        # OpenCV - NICHT BENÖTIGT
    'PyQt5', 'PyQt6', 'PySide2', 'PySide6', # Qt - NICHT BENÖTIGT
    'pygame',                               # Pygame - NICHT BENÖTIGT
    'sklearn', 'tensorflow',                # ML - NICHT BENÖTIGT
    'numba', 'llvmlite',                    # Numba - NICHT BENÖTIGT
    'pyarrow',                              # Arrow - NICHT BENÖTIGT
    'cryptography',                         # Crypto - NICHT BENÖTIGT (außer für HTTPS)
    'win32com', 'pythoncom', 'pywintypes',  # Win32 - NICHT BENÖTIGT
]

a = Analysis(
    ['app_mvc.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('data', 'data'),
        ('screenshots', 'screenshots'),
        ('VERSION.txt', '.'),
        ('config.json', '.'),
        ('src', 'src'),
    ],
    hiddenimports=[
        'PIL._tkinter_finder',
        'tkinter',
        'tkinter.ttk',
        'PIL.Image',
        'PIL.ImageTk',
        'PyPDF2',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='SimpleQuiz_V4',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # UPX Kompression aktivieren
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Kein Console-Fenster
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='app_icon.ico',
)
