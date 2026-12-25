# KUSHAL H4CKS - safe companion-app prototype
# UI-only: does not connect to, automate, modify, or create accounts in Free Fire.
# Build target: Android with Kivy + Buildozer (Buildozer is best run on Linux/WSL).

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup

BG = (0.055, 0.045, 0.09, 1)
PANEL = (0.12, 0.09, 0.17, 1)
ORANGE = (1.0, 0.68, 0.40, 1)
WHITE = (0.95, 0.92, 1, 1)
MUTED = (0.68, 0.63, 0.75, 1)

class KushalApp(App):
    def build(self):
        self.title = "KUSHAL H4CKS"
        self.remaining = 0
        self.timer_event = None
        self.root_box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        self.root_box.canvas.before.clear()
        with self.root_box.canvas.before:
            from kivy.graphics import Color, Rectangle
            Color(*BG)
            self.bg_rect = Rectangle(pos=self.root_box.pos, size=self.root_box.size)
        self.root_box.bind(pos=self._bg_update, size=self._bg_update)
        self.show_home()
        return self.root_box

    def _bg_update(self, *_):
        self.bg_rect.pos = self.root_box.pos
        self.bg_rect.size = self.root_box.size

    def label(self, text, size=15, color=WHITE, height=dp(34), bold=False):
        return Label(text=text, size_hint_y=None, height=height, color=color,
                     font_size=sp(size), bold=bold, halign="center", valign="middle")

    def button(self, text, callback, primary=False, height=dp(44)):
        b = Button(text=text, size_hint_y=None, height=height,
                   background_normal="", background_color=ORANGE if primary else PANEL,
                   color=BG if primary else WHITE, bold=primary)
        b.bind(on_release=lambda *_: callback())
        return b

    def heading(self, subtitle):
        self.root_box.clear_widgets()
        self.root_box.add_widget(self.label("KUSHAL H4CKS", 23, ORANGE, dp(42), True))
        self.root_box.add_widget(self.label(subtitle, 13, MUTED, dp(28)))

    def show_home(self):
        self.heading("Guild companion • Home")
        self.root_box.add_widget(self.label(
            "Welcome! Manage your guild information and team manually.", 15, WHITE, dp(58)))
        self.root_box.add_widget(self.button("Dashboard", self.show_dashboard, True))
        self.root_box.add_widget(self.button("Select Server", self.show_servers))
        self.root_box.add_widget(self.button("Create / Edit Guild", self.show_guild))
        self.root_box.add_widget(self.button("Build Team", self.show_team))
        self.root_box.add_widget(self.button("Auto Timer", self.show_timer))
        self.root_box.add_widget(self.button("Telegram / YouTube Links", self.show_links))
        self.root_box.add_widget(self.label(
            "Companion app only. No game login, guest-account generator, or game automation.",
            11, MUTED, dp(60)))
        self.add_nav()

    def add_nav(self):
        bar = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(5))
        for name, fn in [("Home", self.show_home), ("Dashboard", self.show_dashboard),
                         ("Team", self.show_team), ("Settings", self.show_links)]:
            bar.add_widget(self.button(name, fn, height=dp(42)))
        self.root_box.add_widget(bar)

    def show_dashboard(self):
        self.heading("Overview")
        self.root_box.add_widget(self.label("GUILD STATUS", 13, ORANGE))
        self.root_box.add_widget(self.label("Guild details are stored locally in this demo.", 14))
        self.root_box.add_widget(self.label("Active team members: 0", 14))
        self.root_box.add_widget(self.label("Timer: " + self.timer_text(), 14))
        self.root_box.add_widget(self.button("Create / Edit Guild", self.show_guild, True))
        self.root_box.add_widget(self.button("Build Team", self.show_team))
        self.root_box.add_widget(self.button("Auto Timer", self.show_timer))
        self.add_nav()

    def show_servers(self):
        self.heading("Select Your Server")
        self.root_box.add_widget(self.label("Choose a region for your own notes:", 14))
        self.server = Spinner(text="India (IND)",
            values=("India (IND)", "Bangladesh (BD)", "Indonesia (ID)",
                    "Singapore (SG)", "Thailand (TH)", "Malaysia (MY)",
                    "North America (NA)", "South America (SA)", "Europe (EU)"),
            size_hint_y=None, height=dp(48), background_normal="",
            background_color=PANEL, color=WHITE)
        self.root_box.add_widget(self.server)
        self.root_box.add_widget(self.button("Save Selection", self.saved_server, True))
        self.root_box.add_widget(self.button("Back Home", self.show_home))
        self.add_nav()

    def saved_server(self):
        self.notice("Saved", "Selected region: " + self.server.text)

    def show_guild(self):
        self.heading("Create a Guild")
        self.guild_name = TextInput(hint_text="Guild name", multiline=False,
            size_hint_y=None, height=dp(46), background_color=PANEL, foreground_color=WHITE)
        self.guild_id = TextInput(hint_text="Guild ID (optional notes)", multiline=False,
            size_hint_y=None, height=dp(46), background_color=PANEL, foreground_color=WHITE)
        self.root_box.add_widget(self.guild_name)
        self.root_box.add_widget(self.guild_id)
        self.root_box.add_widget(self.button("Save Guild Details", self.save_guild, True))
        self.root_box.add_widget(self.button("Back Home", self.show_home))
        self.add_nav()

    def save_guild(self):
        name = self.guild_name.text.strip()
        if not name:
            self.notice("Missing name", "Enter a guild name first.")
            return
        self.guild_saved = name
        self.notice("Saved", "Guild details saved for this session: " + name)

    def show_team(self):
        self.heading("Build Team")
        self.member_input = TextInput(hint_text="Player name / nickname", multiline=False,
            size_hint_y=None, height=dp(46), background_color=PANEL, foreground_color=WHITE)
        self.team_list = Label(text="Team list is empty.", color=WHITE, size_hint_y=None,
                               height=dp(100), halign="left", valign="top")
        self.root_box.add_widget(self.member_input)
        self.root_box.add_widget(self.button("Add Team Member", self.add_member, True))
        self.root_box.add_widget(self.team_list)
        self.root_box.add_widget(self.button("Back Home", self.show_home))
        self.add_nav()

    def add_member(self):
        name = self.member_input.text.strip()
        if not name:
            self.notice("Missing name", "Enter a player nickname.")
            return
        current = self.team_list.text
        if current == "Team list is empty.":
            current = ""
        self.team_list.text = (current + "\n" + name).strip()
        self.member_input.text = ""

    def show_timer(self):
        self.heading("Auto Timer")
        self.root_box.add_widget(self.label("Set a personal reminder timer (not a game bot).", 13, MUTED))
        self.minutes = Spinner(text="5 minutes", values=("1 minute", "5 minutes", "10 minutes",
                             "15 minutes", "30 minutes", "60 minutes"),
                             size_hint_y=None, height=dp(48), background_normal="",
                             background_color=PANEL, color=WHITE)
        self.timer_label = self.label("Timer: " + self.timer_text(), 20, ORANGE, dp(48), True)
        self.root_box.add_widget(self.minutes)
        self.root_box.add_widget(self.timer_label)
        self.root_box.add_widget(self.button("Start Timer", self.start_timer, True))
        self.root_box.add_widget(self.button("Stop Timer", self.stop_timer))
        self.root_box.add_widget(self.button("Back Home", self.show_home))
        self.add_nav()

    def timer_text(self):
        return f"{self.remaining // 60:02d}:{self.remaining % 60:02d}"

    def start_timer(self):
        self.stop_timer()
        self.remaining = int(self.minutes.text.split()[0]) * 60
        self.timer_label.text = "Timer: " + self.timer_text()
        self.timer_event = Clock.schedule_interval(self.tick, 1)

    def tick(self, _dt):
        if self.remaining > 0:
            self.remaining -= 1
            self.timer_label.text = "Timer: " + self.timer_text()
        else:
            self.stop_timer()
            self.notice("Timer finished", "Your reminder timer has finished.")

    def stop_timer(self):
        if self.timer_event:
            self.timer_event.cancel()
            self.timer_event = None

    def show_links(self):
        self.heading("Community Links")
        self.root_box.add_widget(self.label("Telegram and YouTube links can be added here.", 14))
        self.root_box.add_widget(self.label("Send your channel / group URLs when ready.", 12, MUTED, dp(48)))
        self.root_box.add_widget(self.button("Back Home", self.show_home))
        self.add_nav()

    def notice(self, title, message):
        Popup(title=title, content=Label(text=message, color=WHITE),
              size_hint=(0.82, 0.32)).open()

def sp(value):
    from kivy.metrics import sp as kivy_sp
    return kivy_sp(value)

if __name__ == "__main__":
    KushalApp().run()
