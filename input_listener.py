from PySide6.QtCore import QThread, Signal
from pynput import keyboard

class KeyboardListenerThread(QThread):
    keyPressed = Signal(object)
    keyReleased = Signal(object)

    def __init__(self):
        super().__init__()
        self.listener = None

    def run(self):
        # Start the pynput keyboard listener
        with keyboard.Listener(
            on_press=self.on_press,
            on_release=self.on_release) as listener:
            self.listener = listener
            listener.join()

    def on_press(self, key):
        # Emit signal when a key is pressed
        self.keyPressed.emit(key)

    def on_release(self, key):
        # Emit signal when a key is released
        self.keyReleased.emit(key)
        
    def stop(self):
        # Stop the listener gracefully
        if self.listener is not None:
            self.listener.stop()
        self.quit()
        self.wait()
