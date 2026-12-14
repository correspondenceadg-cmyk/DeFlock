import traceback
import os
from pathlib import Path
from kivy.app import App
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen, NoTransition
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.button import Button
from kivy.metrics import dp

# Path Resolution

APP_DIR = Path(__file__).resolve().parent
Window.clearcolor = (0.06, 0.04, 0.03, 1)

# Logging

def _write_log(text):
    try: Path("/sdcard/deflock_error.log").write_text(text)
    except: pass

# Error Screen

class ErrorScreen(Screen):
    def __init__(self, exc_text, **kwargs):
        super().__init__(**kwargs)
        box = BoxLayout(orientation="vertical", padding=8)
        box.add_widget(Label(text="BOOT ERROR", size_hint=(1, None), height=30, color=(1, 0.4, 0.4, 1)))
        sv = ScrollView()
        lbl = Label(text=exc_text, size_hint=(1, None), halign="left", valign="top", font_size="11sp", color=(1, 0.7, 0.7, 1))
        lbl.bind(width=lambda inst, w: setattr(inst, "text_size", (w, None)), texture_size=lambda inst, sz: setattr(inst, "height", sz[1]))
        sv.add_widget(lbl); box.add_widget(sv); self.add_widget(box)

# App

class DeFlockApp(App):
    title = "DeFlock"

    def build(self):
        try:
            from deflock.screens.main import MainScreen
            from deflock.screens.book import BookScreen
            from deflock.screens.write import WriteScreen
            from deflock.screens.reveal import RevealScreen
            from deflock.screens.menu import MenuScreen
            from deflock.screens.calibrate import CalibrateScreen
            from deflock.screens.doctrine_reveal import DoctrineRevealScreen
            
            sm = ScreenManager(transition=NoTransition())
            sm.add_widget(MenuScreen(name="menu"))
            sm.add_widget(MainScreen(name="main"))
            sm.add_widget(BookScreen(name="book"))
            sm.add_widget(WriteScreen(name="write"))
            sm.add_widget(RevealScreen(name="reveal"))
            sm.add_widget(CalibrateScreen(name="calibrate"))
            sm.add_widget(DoctrineRevealScreen(name="doctrine_reveal"))
            sm.current = "menu" 
            
            root = FloatLayout()
            root.add_widget(sm)
            
            self.quit_btn = Button(
                text="X", size_hint=(None, None), size=(dp(40), dp(40)), 
                background_color=(0.4, 0.1, 0.1, 1), color=(0.9, 0.9, 0.9, 1)
            )
            self.quit_btn.bind(on_release=lambda x: os._exit(0))
            root.add_widget(self.quit_btn)
            
            self._update_quit_pos()
            Window.bind(size=lambda *args: self._update_quit_pos())
            
            return root
        except Exception:
            err = traceback.format_exc()
            _write_log(err)
            return ErrorScreen(err)

    def _update_quit_pos(self):
        self.quit_btn.pos = (Window.width - dp(50), Window.height - dp(125))

def main():
    try: DeFlockApp().run()
    except Exception:
        _write_log(traceback.format_exc())
        raise

if __name__ == "__main__":
    main()