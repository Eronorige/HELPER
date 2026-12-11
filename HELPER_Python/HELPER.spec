# PyInstaller spec for Windows x64
from PyInstaller.utils.hooks import collect_all
datas, binaries, hiddenimports = [], [], []
for pkg in ("PIL", "pytesseract", "win32gui", "win32ui", "win32con"):
    try:
        d, b, h = collect_all(pkg)
        datas += d; binaries += b; hiddenimports += h
    except Exception:
        pass
a = Analysis(["src/helper.py"], pathex=[], binaries=binaries, datas=datas,
             hiddenimports=hiddenimports, hookspath=[], hooksconfig={},
             runtime_hooks=[], excludes=[], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="HELPER",
          debug=False, bootloader_ignore_signals=False, strip=False,
          upx=True, console=False, disable_windowed_traceback=False)
