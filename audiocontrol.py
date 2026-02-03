import ctypes
from pynput import mouse, keyboard
import signal
import sys

VK_VOLUME_DOWN = 0xAE
VK_VOLUME_UP = 0xAF
KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002

shiftPressed = False
altPressed = False
mouseListener = None
keyboardListener = None

def EnsureSingleInstance(name="AudioControlMutex"):
    kernel32 = ctypes.windll.kernel32
    mutex = kernel32.CreateMutexW(None, False, name)
    last_error = kernel32.GetLastError()
    if last_error == 183:
        sys.exit(0)

def PressKey(hexKeyCode):
    ctypes.windll.user32.keybd_event(hexKeyCode, 0, KEYEVENTF_EXTENDEDKEY, 0)
    ctypes.windll.user32.keybd_event(hexKeyCode, 0, KEYEVENTF_KEYUP, 0)

def OnPress(key):
    global shiftPressed, altPressed
    if key == keyboard.Key.shift_l:
        shiftPressed = True
    if key == keyboard.Key.alt_l:
        altPressed = True

def OnRelease(key):
    global shiftPressed, altPressed
    if key == keyboard.Key.shift_l:
        shiftPressed = False
    if key == keyboard.Key.alt_l:
        altPressed = False

def OnScroll(x, y, dx, dy):
    if shiftPressed and altPressed:
        if dy > 0:
            PressKey(VK_VOLUME_UP)
        else:
            PressKey(VK_VOLUME_DOWN)

def Shutdown(*args):
    global mouseListener, keyboardListener
    if mouseListener is not None:
        mouseListener.stop()
    if keyboardListener is not None:
        keyboardListener.stop()
    sys.exit(0)

def AudioControl():
    global mouseListener, keyboardListener
    mouseListener = mouse.Listener(
        on_scroll=OnScroll,
        suppress=False
    )
    mouseListener.start()
    keyboardListener = keyboard.Listener(
        on_press=OnPress,
        on_release=OnRelease,
        suppress=False
    )
    keyboardListener.start()
    keyboardListener.join()

if __name__ == "__main__":
    EnsureSingleInstance()
    signal.signal(signal.SIGINT, Shutdown)
    signal.signal(signal.SIGTERM, Shutdown)
    AudioControl()
