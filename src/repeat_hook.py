"""The process that keeps the repeats of a held key from the screen reader;
repeats.py starts it and says why. It reads "on" and "off" lines and ends when
its input closes. It writes only what went wrong.

It uses nothing else of the mod or the kit: every key of the computer waits for
it while it is on, so it has to stay small."""

import ctypes
import os
import queue
import sys
import threading
from ctypes import wintypes as w

EMULATORS = ("retroarch.exe", "azahar.exe", "emuhawk.exe")
SHIFT, CONTROL, ALT, CAPS_LOCK, INSERT, NUMPAD_0 = 0x10, 0x11, 0x12, 0x14, 0x2D, 0x60
WINDOWS = (0x5B, 0x5C)
# Modifiers (the range: left and right apart) and the screen reader's keys
NEVER_TAKEN = (SHIFT, CONTROL, ALT, CAPS_LOCK, INSERT, NUMPAD_0, *WINDOWS, *range(0xA0, 0xA6))


class Gate:
    """Which key events to take. No Windows here, so it can be tested."""

    def __init__(self, held=()):
        """held: the keys down as it starts."""
        self.held = set(held)

    def take(self, code, down, in_front):
        """Only a key that was down already and is still held. in_front(): is
        the emulator? Asked only when it matters."""
        if not down:
            self.held.discard(code)
            return False
        if code not in self.held:
            self.held.add(code)
            return False
        return code not in NEVER_TAKEN and in_front()


class KeyEvent(ctypes.Structure):       # KBDLLHOOKSTRUCT
    _fields_ = [("code", w.DWORD), ("scan", w.DWORD), ("flags", w.DWORD), ("time", w.DWORD),
                ("extra", ctypes.c_size_t)]


HOOK_KEYBOARD, KEY_DOWN, SYSTEM_KEY_DOWN = 13, 0x100, 0x104
ON, OFF, QUIT = 0x8001, 0x8002, 0x12        # messages to the hook's own thread
ASK_NAME = 0x1000       # the right to ask for a program's path

HOOK_TYPE = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, ctypes.c_int, w.WPARAM, w.LPARAM)
USER = ctypes.WinDLL("user32", use_last_error=True)
KERNEL = ctypes.WinDLL("kernel32", use_last_error=True)
USER.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOK_TYPE, w.HINSTANCE, w.DWORD]
USER.SetWindowsHookExW.restype = w.HHOOK
USER.UnhookWindowsHookEx.argtypes = [w.HHOOK]
USER.CallNextHookEx.argtypes = [w.HHOOK, ctypes.c_int, w.WPARAM, w.LPARAM]
USER.CallNextHookEx.restype = ctypes.c_ssize_t
USER.GetAsyncKeyState.restype = ctypes.c_short
USER.GetForegroundWindow.restype = w.HWND
USER.GetWindowThreadProcessId.argtypes = [w.HWND, ctypes.POINTER(w.DWORD)]
USER.PostThreadMessageW.argtypes = [w.DWORD, w.UINT, w.WPARAM, w.LPARAM]
KERNEL.GetModuleHandleW.argtypes, KERNEL.GetModuleHandleW.restype = [w.LPCWSTR], w.HMODULE
KERNEL.OpenProcess.argtypes, KERNEL.OpenProcess.restype = [w.DWORD, w.BOOL, w.DWORD], w.HANDLE
KERNEL.QueryFullProcessImageNameW.argtypes = [w.HANDLE, w.DWORD, w.LPWSTR, ctypes.POINTER(w.DWORD)]
KERNEL.CloseHandle.argtypes = [w.HANDLE]


def program_in_front():
    """The name of the program whose window is in front; "" when Windows
    doesn't tell (a window of the system)."""
    pid = w.DWORD()
    USER.GetWindowThreadProcessId(USER.GetForegroundWindow(), ctypes.byref(pid))
    process = KERNEL.OpenProcess(ASK_NAME, False, pid.value)
    if not process:
        return ""
    path, size = ctypes.create_unicode_buffer(1024), w.DWORD(1024)
    found = KERNEL.QueryFullProcessImageNameW(process, 0, path, ctypes.byref(size))
    KERNEL.CloseHandle(process)
    return os.path.basename(path.value).lower() if found else ""


class Hook:
    def __init__(self, programs):
        self.programs = programs
        self.gate, self.hook = Gate(), None
        self.out = queue.SimpleQueue()      # written by a thread: a full pipe never holds up a key
        self.callback = HOOK_TYPE(self.on_key)      # kept: Windows calls it
        self.thread = KERNEL.GetCurrentThreadId()

    def write(self):
        while True:
            print(self.out.get(), flush=True)

    def read(self):
        for line in sys.stdin:
            USER.PostThreadMessageW(self.thread, ON if line.strip() == "on" else OFF, 0, 0)
        USER.PostThreadMessageW(self.thread, QUIT, 0, 0)

    def on_key(self, code, message, at):
        try:
            if code >= 0:
                key = ctypes.cast(at, ctypes.POINTER(KeyEvent)).contents.code
                if self.gate.take(key, message in (KEY_DOWN, SYSTEM_KEY_DOWN),
                                  lambda: program_in_front() in self.programs):
                    return 1
        except Exception as e:      # the key goes on to the screen reader
            self.out.put("a key failed: %s: %s" % (type(e).__name__, e))
        return USER.CallNextHookEx(None, code, message, at)

    def on(self):
        """Put in anew each time: the last hook put in gets a key first, before
        the screen reader's."""
        self.off()
        self.gate = Gate(c for c in range(8, 256) if USER.GetAsyncKeyState(c) & 0x8000)
        self.hook = USER.SetWindowsHookExW(HOOK_KEYBOARD, self.callback, KERNEL.GetModuleHandleW(None), 0)
        if not self.hook:
            self.out.put("Windows refused the hook: %s" % ctypes.WinError(ctypes.get_last_error()))

    def off(self):
        if self.hook:
            USER.UnhookWindowsHookEx(self.hook)
            self.hook = None

    def run(self):
        message = w.MSG()
        USER.PeekMessageW(ctypes.byref(message), None, 0, 0, 0)     # makes the message queue
        for work in (self.write, self.read):
            threading.Thread(target=work, daemon=True).start()
        while USER.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
            if message.message == ON:
                self.on()
            elif message.message == OFF:
                self.off()
        self.off()


if __name__ == "__main__":
    Hook(tuple(sys.argv[1:]) or EMULATORS).run()
