"""Opens LaneFuse."""
import ctypes

try:
    from lanefuse.app import main

    main()
except Exception as error:          # there is no console to show it in
    ctypes.windll.user32.MessageBoxW(None, f"LaneFuse couldn't start ({type(error).__name__}: {error}).", "LaneFuse", 0x10)
