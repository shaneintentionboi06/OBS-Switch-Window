import os
import subprocess as sp
import ctypes
import threading
from ctypes import wintypes
import time
import obs_logic as obs
# print(pygetwindow.getAllTitles())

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


class Switcher():
    def __init__(self, host : str,password : str,port: int =4455,scene="Present (SRS)"):
        self.OBS = obs.OBS_Connection(host,password,port,scene)
        self.timeout = 3
        self.Apps = ['verseview',"openlp"]
    
    def get_window_title(self,hwnd):
        """Helper to read the title from a window handle (HWND)."""
        length = user32.GetWindowTextLengthW(hwnd)
        if length > 0:
            buff = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buff, length + 1)
            return buff.value
        return None

    def callback(self,hWinEventHook, event, hwnd, idObject, idChild, dwEventThread, dwmsEventTime):
        title = self.get_window_title(hwnd)
        print(f"Active Window Changed: {title}")
        if title:
            for word in title.lower().split(): 
                if word in self.Apps:
                    print(f"Detected Potential Match: {word} in {title}")
                    timer = threading.Timer(self.timeout,self.active_window,args=[hwnd,word])
                    timer.start()
                    return
                    # print(f"Waiting for {self.timeout} Seconds")
                    # time.sleep(self.timeout)
                    # print(f"The window is {self.get_window_title(hwnd)}")
                    # if title == self.get_window_title(hwnd): 
                    #     self.OBS.make_it_visible(word)
                    #     print(f"Changed to {word}")
                    # else: print("Window Changed")
    def active_window(self,original_hwnd,word):
        current_hwnd = user32.GetForegroundWindow()
        if current_hwnd == original_hwnd:
            print(f"Still here. Triggiring OBS to Switch to {word}")
            self.OBS.make_it_visible(word)
        else: print("You Switched")
    def monitor(self): 
        # 1. Create the C-compatible callback function
        WinEventProc = WinEventProcType(self.callback)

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
    Candy = Switcher('localhost','lBpCeXP8bgnBJdTC',port=4456,scene="Present (SRS)")
    Candy.monitor()