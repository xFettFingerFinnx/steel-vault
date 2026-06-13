import ctypes


try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("SteelVault.IndieGame.App")
except (AttributeError, OSError):
    pass

from steel_vault.canvas_ui import run_app


run_app()
