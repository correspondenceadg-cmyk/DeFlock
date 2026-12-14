import random
import os
import time
from kivy.metrics import dp
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.floatlayout import FloatLayout

from deflock.engine.state import new_campaign, Campaign
from deflock.engine.scenes import pick_scene, scene_prose, get_scene_data
from deflock.engine.turn import resolve
from deflock.engine.herald import get_herald_text
from deflock.widgets.book import BookWidget, OPEN_FRAME, FLIPPED_FRAME

AMBER = (0.85, 0.65, 0.30, 1)
PAPER = (0.90, 0.85, 0.72, 1)

# Main Screen

class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.campaign = None
        self.tap_times = []
        self._build_ui()

    # UI Construction

    def _build_ui(self):
        self.book_frame = FloatLayout()
        self.add_widget(self.book_frame)
        
        self.bg_book = BookWidget(size_hint=(1, 1))
        self.bg_book.set_frame(OPEN_FRAME)
        self.book_frame.add_widget(self.bg_book)

        self.left_ui = BoxLayout(orientation="vertical", padding=[dp(20), dp(20), dp(15), dp(20)], 
                                 size_hint=(0.45, 0.85), pos_hint={'x': 0.04, 'center_y': 0.5})
        
        self.turn_lbl = Label(text="Turn 0", size_hint=(1, None), height=dp(30), color=AMBER, font_size="18sp", halign="left", valign="middle")
        self.turn_lbl.bind(size=lambda *a: setattr(self.turn_lbl, "text_size", self.turn_lbl.size))
        self.turn_lbl.bind(on_touch_down=self._check_debug_taps)
        self.left_ui.add_widget(self.turn_lbl)
        
        self.status = Label(text="", size_hint=(1, None), height=dp(40), color=(0.4, 0.3, 0.2, 1), font_size="10sp", halign="left", valign="middle")
        self.status.bind(size=lambda *a: setattr(self.status, "text_size", self.status.size))
        self.left_ui.add_widget(self.status)
        
        scene_scroll = ScrollView()
        self.scene_label = Label(text="", color=(0.1, 0.05, 0.02, 1), font_size="12sp", halign="left", valign="top", size_hint=(1, None), markup=True)
        self.scene_label.bind(width=lambda *a: setattr(self.scene_label, "text_size", (self.scene_label.width - dp(5), None)))
        self.scene_label.bind(texture_size=lambda *a: setattr(self.scene_label, "height", self.scene_label.texture_size[1]))
        scene_scroll.add_widget(self.scene_label)
        self.left_ui.add_widget(scene_scroll)
        
        self.right_ui = BoxLayout(orientation="vertical", padding=[dp(15), dp(20), dp(20), dp(20)], 
                                  size_hint=(0.45, 0.85), pos_hint={'right': 0.96, 'center_y': 0.5})
        
        top_btns = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(25), spacing=dp(5))
        top_btns.add_widget(Button(text="Save", background_color=(0.2, 0.15, 0.1, 1), on_release=self._save_game, font_size="10sp"))
        top_btns.add_widget(Button(text="Flock", background_color=(0.2, 0.15, 0.1, 1), on_release=self._open_book, font_size="10sp"))
        top_btns.add_widget(Button(text="X", size_hint=(None, 1), width=dp(30), background_color=(0.3, 0.1, 0.1, 1), on_release=lambda x: os._exit(0), font_size="10sp"))
        self.right_ui.add_widget(top_btns)

        # Herald
        self.herald_label = Label(text="", size_hint=(1, None), height=dp(50), color=(0.6, 0.4, 0.1, 1), font_size="10sp", halign="left", valign="top", markup=True)
        self.herald_label.bind(width=lambda *a: setattr(self.herald_label, "text_size", (self.herald_label.width - dp(5), None)))
        self.herald_label.bind(texture_size=lambda *a: setattr(self.herald_label, "height", self.herald_label.texture_size[1]))
        self.right_ui.add_widget(self.herald_label)

        options_box = BoxLayout(orientation="vertical", size_hint=(1, None), height=dp(170), spacing=dp(3))
        self.option_buttons = {}
        for key, label in [("comply", "[C] Comply"), ("refuse", "[R] Refuse"), ("social", "[S] Social"), ("decree", "[D] Inscribe"), ("coverup", "[U] Cover Up"), ("purge",  "[P] Purge")]:
            b = Button(text=label, size_hint=(1, None), height=dp(26), background_color=(0.2, 0.15, 0.1, 1), color=PAPER, font_size="11sp")
            b.bind(on_release=lambda btn, k=key: self._on_action(k))
            self.option_buttons[key] = b
            options_box.add_widget(b)
        self.right_ui.add_widget(options_box)

        # Rituals
        rituals_box = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(30), spacing=dp(5))
        self.btn_haruspicy = Button(text="[H] Haruspicy", background_color=(0.4, 0.2, 0.05, 1), font_size="10sp", on_release=lambda x: self._on_action("haruspicy"))
        self.btn_sacrifice = Button(text="[X] Sacrifice", background_color=(0.5, 0.05, 0.05, 1), font_size="10sp", on_release=lambda x: self._on_action("sacrifice"))
        rituals_box.add_widget(self.btn_haruspicy)
        rituals_box.add_widget(self.btn_sacrifice)
        self.right_ui.add_widget(rituals_box)

        log_box = BoxLayout(orientation="vertical", size_hint=(1, 1))
        log_box.add_widget(Label(text="EVENTS", size_hint=(1, None), height=dp(15), color=AMBER, font_size="10sp"))
        log_scroll = ScrollView()
        self.log_label = Label(text="", color=(0.2, 0.15, 0.1, 1), font_size="10sp", halign="left", valign="top", size_hint=(1, None), markup=True)
        self.log_label.bind(width=lambda *a: setattr(self.log_label, "text_size", (self.log_label.width - dp(5), None)))
        self.log_label.bind(texture_size=lambda *a: setattr(self.log_label, "height", self.log_label.texture_size[1]))
        log_scroll.add_widget(self.log_label)
        log_box.add_widget(log_scroll)
        self.right_ui.add_widget(log_box)

        self.bg_book.ui_layer.add_widget(self.left_ui)
        self.bg_book.ui_layer.add_widget(self.right_ui)

    # Game State Management

    def start_game(self, mode):
        if mode == "load":
            self.campaign = Campaign.load_from_disk()
        else:
            self.campaign = new_campaign(mode)
        self.refresh()

    def _check_debug_taps(self, instance, touch):
        if instance.collide_point(*touch.pos):
            now = time.time()
            self.tap_times = [t for t in self.tap_times if now - t < 10]
            self.tap_times.append(now)
            if len(self.tap_times) >= 5:
                self.tap_times = []
                self._open_debug_menu()

    # Debug Menu

    def _open_debug_menu(self):
        content = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(10))
        content.add_widget(Label(text="Debug Menu", font_size="18sp"))
        btn_skip0 = Button(text="Disable Turn 0", size_hint=(1, None), height=dp(40))
        btn_skip0.bind(on_release=lambda x: self._debug_set_skip0())
        btn_close = Button(text="Close", size_hint=(1, None), height=dp(40), background_color=(0.3, 0.1, 0.1, 1))
        content.add_widget(btn_skip0)
        content.add_widget(btn_close)
        popup = Popup(title="Debug", content=content, size_hint=(0.8, 0.4))
        btn_close.bind(on_release=popup.dismiss)
        popup.open()

    def _debug_set_skip0(self):
        self.campaign.debug_skip_turn0 = not self.campaign.debug_skip_turn0
        if self.campaign.debug_skip_turn0 and self.campaign.turn == 0:
            self.campaign.turn = 1
            self.campaign.current_scene = pick_scene(self.campaign)
            self.refresh()

    # Actions & Updates

    def _save_game(self, instance):
        if self.campaign:
            self.campaign.save_to_disk()
            self.log_label.text += "\n[color=00ff00]Game Saved.[/color]"

    def _open_book(self, instance):
        self.left_ui.opacity = 0
        self.right_ui.opacity = 0
        self.bg_book.play(OPEN_FRAME, FLIPPED_FRAME, 0.6, self._show_book)

    def _show_book(self):
        book_screen = self.manager.get_screen("book")
        book_screen.campaign = self.campaign
        book_screen.populate()
        book_screen.left_ui.opacity = 1
        book_screen.right_ui.opacity = 1
        self.manager.current = "book"

    def refresh(self):
        c = self.campaign
        self.turn_lbl.text = f"Turn {c.turn} / {c.max_turns if c.mode == 'campaign' else '∞'}"
        self.status.text = f"Flock {c.flock_size} · Zeal {self._band(c.zeal_pool / max(c.flock_size, 1), ['Cold', 'Warm', 'Hot', 'Feverish'])} · Comfort {self._band(c.comfort_pool / max(c.flock_size, 1), ['Strained', 'Thin', 'Settled', 'Copacetic'])} · Strain {c.strain}"

        scene = get_scene_data(c.current_scene)
        self.scene_label.text = f"{scene.name}\n\n{scene_prose(c.current_scene, c.seed, c.turn)}\n\nYou are compelled to: {scene.compelled_action} {scene.compelled_object}.\n\nSCRIPTURE:\n"
        if c.doctrines:
            self.scene_label.text += "\n".join([f"• {d['verse']}" for d in c.doctrines[-3:]])
        else:
            self.scene_label.text += "(Empty)"

        if c.active_faction:
            self.scene_label.text += f"\n\n[color=ff4d4d]SCHISM: The {c.active_faction['name']} demand {c.active_faction['demand']}![/color]"

        # Herald
        self.herald_label.text = get_herald_text(c)

        self.option_buttons["comply"].text = f"[C] Comply — {scene.compelled_action}"
        
        must_decree = False
        if c.turn == 0: must_decree = True
        if c.turn == 2 and len(c.doctrines) == 0: must_decree = True
        if c.strain > 50: must_decree = True
        if c.sacrifice_demand > 0: must_decree = True
        
        self.option_buttons["comply"].disabled = must_decree
        self.option_buttons["refuse"].disabled = must_decree
        self.option_buttons["social"].disabled = must_decree
        self.option_buttons["decree"].disabled = not (scene.withdrawable or must_decree)
        self.option_buttons["coverup"].disabled = c.strain < 20
        self.option_buttons["purge"].disabled = (c.strain < 40 and not c.active_faction)

        # Rituals
        self.btn_haruspicy.disabled = c.haruspex_used_turn or (c.comfort_pool / max(c.flock_size, 1)) < 10
        self.btn_sacrifice.disabled = c.sacrifice_used_turn or (c.comfort_pool / max(c.flock_size, 1)) < 30
        
        self._update_log()

    def _band(self, avg, names):
        if avg < 25: return names[0]
        if avg < 50: return names[1]
        if avg < 75: return names[2]
        return names[3]

    def _update_log(self):
        if not self.campaign.events:
            self.log_label.text = "  (nothing yet)"
            return
        lines = []
        for e in self.campaign.events[-30:]:
            color = "ff4d4d" if e['kind'] == 'violation' else "332211"
            lines.append(f"[color={color}]T{e['turn']:>2}   {e['text']}[/color]")
        self.log_label.text = "\n".join(lines)

    def _check_game_over(self):
        if self.campaign.game_over:
            reveal_screen = self.manager.get_screen("reveal")
            reveal_screen.show_reveal(self.campaign)
            self.manager.current = "reveal"

    def _on_action(self, action: str):
        if action == "decree":
            self.manager.current = "write"
            return
            
        if action in ["haruspicy", "sacrifice"]:
            self.campaign = resolve(self.campaign, action)
            self.refresh()
            return
            
        self.campaign = resolve(self.campaign, action)
        self.refresh()
        self._check_game_over()

    def finish_decree(self, new_doc):
        self.campaign = resolve(self.campaign, "decree", new_doctrine=new_doc)
        self.refresh()
        self._check_game_over()