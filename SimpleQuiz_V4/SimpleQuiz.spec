# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['C:\\Users\\Alexa\\CascadeProjects\\Protondrive\\My files\\SimpleQuiz_Development_v2.0\\SimpleQuiz_V4\\app_mvc.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('C:\\Users\\Alexa\\CascadeProjects\\Protondrive\\My files\\SimpleQuiz_Development_v2.0\\SimpleQuiz_V4\\data', 'data'),
        ('C:\\Users\\Alexa\\CascadeProjects\\Protondrive\\My files\\SimpleQuiz_Development_v2.0\\SimpleQuiz_V4\\screenshots', 'screenshots'),
        ('C:\\Users\\Alexa\\CascadeProjects\\Protondrive\\My files\\SimpleQuiz_Development_v2.0\\SimpleQuiz_V4\\VERSION.txt', '.'),
        ('C:\\Users\\Alexa\\CascadeProjects\\Protondrive\\My files\\SimpleQuiz_Development_v2.0\\SimpleQuiz_V4\\CHANGELOG.md', '.'),
        ('C:\\Users\\Alexa\\CascadeProjects\\Protondrive\\My files\\SimpleQuiz_Development_v2.0\\SimpleQuiz_V4\\icon.ico', '.'),
    ],
    hiddenimports=['PIL', 'PIL.Image', 'PIL.ImageTk'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'numpy', 'pandas', 'scipy', 'pytest', 'setuptools', 'distutils', 'email', 'xml.etree', 'unittest', 'pydoc', 'doctest', 'asyncio', 'multiprocessing', 'concurrent', 'ctypes.test', 'lib2to3', 'tkinter.test', 'test'],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='SimpleQuiz',
    debug=False,
    bootloader_ignore_signals=False,
    strip=True,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['C:\\Users\\Alexa\\OneDrive\\Bilder\\AD Logo.png'],
)
