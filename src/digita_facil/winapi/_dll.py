"""Declarações ctypes compartilhadas da API do Windows."""

import ctypes
import ctypes.wintypes as wt
import sys

if sys.platform != "win32":  # pragma: no cover - guarda de plataforma
    raise ImportError("digita_facil.winapi requer Windows.")

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
try:
    dwmapi = ctypes.WinDLL("dwmapi")
except OSError:  # pragma: no cover - Windows muito antigo
    dwmapi = None

HWND = ctypes.c_void_p
HKL = ctypes.c_void_p
ULONG_PTR = ctypes.c_size_t

# --- Teclado -----------------------------------------------------------------
INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004

VK_BACK = 0x08
VK_TAB = 0x09
VK_RETURN = 0x0D
VK_SHIFT = 0x10
VK_CONTROL = 0x11
VK_MENU = 0x12
VK_CAPITAL = 0x14
VK_LWIN = 0x5B
VK_RWIN = 0x5C
VK_F7 = 0x76
VK_F8 = 0x77
VK_F9 = 0x78

# --- Mensagens / janelas -----------------------------------------------------
WM_HOTKEY = 0x0312
WM_QUIT = 0x0012
MOD_NOREPEAT = 0x4000
GWL_EXSTYLE = -20
WS_EX_NOACTIVATE = 0x08000000
GA_ROOT = 2
SM_XVIRTUALSCREEN = 76
SM_YVIRTUALSCREEN = 77
SPI_GETWORKAREA = 0x0030
DWMWA_USE_IMMERSIVE_DARK_MODE = 20
DWMWA_USE_IMMERSIVE_DARK_MODE_OLD = 19


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wt.WORD), ("wScan", wt.WORD), ("dwFlags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ULONG_PTR)]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wt.LONG), ("dy", wt.LONG), ("mouseData", wt.DWORD),
                ("dwFlags", wt.DWORD), ("time", wt.DWORD), ("dwExtraInfo", ULONG_PTR)]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [("uMsg", wt.DWORD), ("wParamL", wt.WORD), ("wParamH", wt.WORD)]


class _INPUTUNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT), ("hi", HARDWAREINPUT)]


class INPUT(ctypes.Structure):
    _anonymous_ = ("u",)
    _fields_ = [("type", wt.DWORD), ("u", _INPUTUNION)]


user32.SendInput.argtypes = (wt.UINT, ctypes.POINTER(INPUT), ctypes.c_int)
user32.SendInput.restype = wt.UINT
user32.GetForegroundWindow.restype = HWND
user32.GetAncestor.argtypes = (HWND, wt.UINT)
user32.GetAncestor.restype = HWND
user32.GetWindowThreadProcessId.argtypes = (HWND, ctypes.POINTER(wt.DWORD))
user32.GetWindowThreadProcessId.restype = wt.DWORD
user32.GetKeyboardLayout.argtypes = (wt.DWORD,)
user32.GetKeyboardLayout.restype = HKL
user32.VkKeyScanExW.argtypes = (wt.WCHAR, HKL)
user32.VkKeyScanExW.restype = ctypes.c_short
user32.GetAsyncKeyState.argtypes = (ctypes.c_int,)
user32.GetAsyncKeyState.restype = ctypes.c_short
user32.GetKeyState.argtypes = (ctypes.c_int,)
user32.GetKeyState.restype = ctypes.c_short
user32.GetWindowLongW.argtypes = (HWND, ctypes.c_int)
user32.GetWindowLongW.restype = ctypes.c_long
user32.SetWindowLongW.argtypes = (HWND, ctypes.c_int, ctypes.c_long)
user32.SetWindowLongW.restype = ctypes.c_long
user32.RegisterHotKey.argtypes = (HWND, ctypes.c_int, wt.UINT, wt.UINT)
user32.UnregisterHotKey.argtypes = (HWND, ctypes.c_int)
user32.GetMessageW.argtypes = (ctypes.POINTER(wt.MSG), HWND, wt.UINT, wt.UINT)
user32.PostThreadMessageW.argtypes = (wt.DWORD, wt.UINT, wt.WPARAM, wt.LPARAM)
user32.GetCursorPos.argtypes = (ctypes.POINTER(wt.POINT),)
user32.GetSystemMetrics.argtypes = (ctypes.c_int,)
user32.SystemParametersInfoW.argtypes = (wt.UINT, wt.UINT, ctypes.c_void_p, wt.UINT)
if dwmapi is not None:
    dwmapi.DwmSetWindowAttribute.argtypes = (HWND, wt.DWORD, ctypes.c_void_p, wt.DWORD)
