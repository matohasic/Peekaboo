import subprocess
import sys
import winreg
from pathlib import Path


RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
VALUE_NAME = "Peekaboo"


def _startup_command():
    if getattr(sys, "frozen", False):
        executable = Path(sys.executable).resolve()
    else:
        executable = (
            Path(__file__).resolve().parent.parent / "dist" / "Peekaboo.exe"
        )
        if not executable.is_file():
            raise FileNotFoundError(
                f"Packaged application not found: {executable}"
            )

    return subprocess.list2cmdline([str(executable)])


def is_startup_enabled():
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_QUERY_VALUE
        ) as key:
            winreg.QueryValueEx(key, VALUE_NAME)
    except FileNotFoundError:
        return False

    return True


def set_startup_enabled(enabled):
    if enabled:
        with winreg.CreateKeyEx(
            winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE
        ) as key:
            winreg.SetValueEx(
                key, VALUE_NAME, 0, winreg.REG_SZ, _startup_command()
            )
        return

    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE
        ) as key:
            winreg.DeleteValue(key, VALUE_NAME)
    except FileNotFoundError:
        pass
