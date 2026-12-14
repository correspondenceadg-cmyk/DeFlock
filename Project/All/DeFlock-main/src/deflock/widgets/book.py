import json
import math
from pathlib import Path

from kivy.core.image import Image as CoreImage
from kivy.graphics import Color, Rectangle
from kivy.properties import BooleanProperty, NumericProperty
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget
from kivy.animation import Animation

# Path Resolution

FRAME_DIR = Path(__file__).resolve().parent.parent / "assets" / "book_frames" / "processed"

CLOSED_FRAME = 0
OPEN_FRAME = 11
FLIPPED_FRAME = 17

# Book Widget

class BookWidget(Widget):
    frame = NumericProperty(CLOSED_FRAME)
    animating = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._cb = None
        self._anim = None
        self._shown = None

        self.ui_layer = FloatLayout()
        self.add_widget(self.ui_layer)

        try:
            manifest = json.loads((FRAME_DIR / "manifest.json").read_text())
            self.frame_count = manifest["frame_count"]
        except Exception as e:
            print(f"Failed to load manifest: {e}")
            self.frame_count = 18
            
        self.textures = []
        for i in range(self.frame_count):
            try:
                tex = CoreImage(str(FRAME_DIR / f"frame_{i:02d}.png"), mipmap=False).texture
                tex.mag_filter = "linear"
                tex.min_filter = "linear"
                tex.wrap = "clamp_to_edge"
                self.textures.append(tex)
            except Exception as e:
                print(f"Failed to load frame {i}: {e}")

        with self.canvas.before:
            Color(1, 1, 1, 1)
            self.rect = Rectangle(texture=self.textures[CLOSED_FRAME] if self.textures else None)
            
        if self.textures:
            self.size = self.textures[0].size
            self.rect.pos = self.pos
            self.rect.size = self.size
            self.ui_layer.pos = (0, 0)
            self.ui_layer.size = self.size
            
        self._shown = CLOSED_FRAME
        self.bind(pos=self._fit, size=self._fit, frame=self._update_frame)

    def _fit(self, *args):
        if not self.textures:
            return
        self.rect.pos = self.pos
        self.rect.size = self.size
        self.ui_layer.pos = (0, 0)
        self.ui_layer.size = self.size

    def _update_frame(self, *args):
        i = max(0, min(self.frame_count - 1, int(self.frame)))
        if i == self._shown or not self.textures:
            return
        self.rect.texture = self.textures[i]
        self._shown = i

    def set_frame(self, index):
        self.stop()
        self.frame = index

    def stop(self):
        if self._anim is not None:
            self._anim.cancel(self)
            self._anim = None
        self.animating = False

    def play(self, start, end, duration, on_complete=None):
        self.stop()
        self.frame = start
        self._cb = on_complete
        self.animating = True
        
        self._anim = Animation(frame=end, duration=duration, t='linear')
        
        def _finish(*args):
            self.animating = False
            cb, self._cb = self._cb, None
            if cb:
                cb()
                
        self._anim.bind(on_complete=_finish)
        self._anim.start(self)

    def play_open(self, on_complete=None, duration=1.5, end=OPEN_FRAME):
        if self.animating:
            return
        self.play(CLOSED_FRAME, end, duration, on_complete)

    def play_close(self, on_complete=None, duration=1.5, start=None):
        if self.animating:
            return
        self.play(self._shown if start is None else start, CLOSED_FRAME, duration, on_complete)