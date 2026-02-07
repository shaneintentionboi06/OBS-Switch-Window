import ctypes
from ctypes import wintypes
import time

# Load the necessary User32 DLL functions
user32 = ctypes.windll.user32
ole32 = ctypes.windll.ole32

# Define constants for Windows Events
EVENT_SYSTEM_FOREGROUND = 0x0003
WINEVENT_OUTOFCONTEXT = 0x0000
PM_REMOVE = 0x0001
# Define the callback function prototype
WinEventProcType = ctypes.WINFUNCTYPE(
    None, 
    wintypes.HANDLE, 
    wintypes.DWORD, 
    wintypes.HWND, 
    wintypes.LONG, 
    wintypes.LONG, 
    wintypes.DWORD, 
    wintypes.DWORD
)

def get_window_title(hwnd):
    """Helper to read the title from a window handle (HWND)."""
    length = user32.GetWindowTextLengthW(hwnd)
    if length > 0:
        buff = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buff, length + 1)
        return buff.value
    return "<No Title/System Window>"

# This is the function Windows will call when the window changes
def callback(hWinEventHook, event, hwnd, idObject, idChild, dwEventThread, dwmsEventTime):
    
    title = get_window_title(hwnd)
    print(f"Active Window Changed: {title}")

def start_monitoring():
    print("Hook installed. Waiting for system events... (Ctrl+C to stop)")
    
    # 1. Create the C-compatible callback function
    WinEventProc = WinEventProcType(callback)

    # 2. Register the hook for 'EVENT_SYSTEM_FOREGROUND'
    hook = user32.SetWinEventHook(
        EVENT_SYSTEM_FOREGROUND, 
        EVENT_SYSTEM_FOREGROUND, 
        0, 
        WinEventProc, 
        0, 
        0, 
        WINEVENT_OUTOFCONTEXT
    )

    if not hook:
        print("Failed to install hook.")
        return

    # 3. Start the Windows Message Loop (Required to receive events)
    # This loop blocks execution and waits for Windows messages
    msg = wintypes.MSG()
    try:
        while user32.GetMessageW(ctypes.byref(msg), 0, 0, 0) != 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
    except KeyboardInterrupt:
        print("\nStopping...")
        user32.UnhookWinEvent(hook)

if __name__ == "__main__":
    start_monitoring()