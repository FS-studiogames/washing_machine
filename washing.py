import math
import tkinter as tk
import washing_functions as student

FONT = "Segoe UI"
SCREEN_FONT = "Consolas"
BACKGROUND = "#eef2f7"
CARD = "#ffffff"
BORDER = "#dbe2ea"
HEADER = "#1e293b"
TEXT = "#1f2937"
MUTED = "#6b7280"
ERROR = "#dc2626"
SUCCESS = "#059669"

STEPS = ["wash", "rinse", "spin", "done"]
WATER_STEPS = ("wash", "rinse")
FUNCTIONS = ["next_step", "step_time", "drum_speed", "door_locked"]
CLOTHES_COLORS = ["#ef4444", "#facc15", "#22c55e"]

CANVAS_WIDTH, CANVAS_HEIGHT = 760, 300
CENTER_X, CENTER_Y = 380, 180
DOOR_RADIUS, DRUM_RADIUS, CLOTHES_RADIUS = 86, 70, 40

FRAME_MS = 30
DT = FRAME_MS / 1000
DEGREES_PER_SPEED = 2
DONE_SECONDS = 3
WARNING_SECONDS = 3


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def is_seconds(value):
    return is_number(value) and value > 0


def is_speed(value):
    return is_number(value) and value >= 0


def is_boolean(value):
    return isinstance(value, bool)


def expected_next(step):
    return STEPS[(STEPS.index(step) + 1) % len(STEPS)]


class WashingApp:
    def __init__(self, root):
        self.root = root
        self.step = "wash"
        self.time_left = None
        self.speed = None
        self.locked = None
        self.angle = 0
        self.loads = 0
        self.warning = ""
        self.warning_time = 0
        self.status = {name: ("✏️ returns nothing yet", MUTED) for name in FUNCTIONS}
        self.status["next_step"] = ("⏳ waits for a step to finish", MUTED)
        self.info = {}
        self.function_labels = {}
        root.title("Washing Machine")
        root.configure(bg=BACKGROUND)
        root.resizable(False, False)
        self.build_header()
        self.build_scene()
        self.build_info()
        self.build_function_cards()
        self.build_footer()
        self.tick()

    def make_panel(self, parent):
        return tk.Frame(parent, bg=CARD, padx=12, pady=8, highlightthickness=1, highlightbackground=BORDER)

    def build_header(self):
        header = tk.Frame(self.root, bg=HEADER, padx=24, pady=14)
        header.pack(fill="x")
        tk.Label(header, text="🧺 Washing Machine", font=(FONT, 18, "bold"), fg="white", bg=HEADER).pack(side="left")
        tk.Label(header, text="Your functions run the program", font=(FONT, 10), fg="#cbd5e1", bg=HEADER).pack(side="right")

    def build_scene(self):
        self.canvas = tk.Canvas(self.root, width=CANVAS_WIDTH, height=CANVAS_HEIGHT, bg="#e0e7ff", highlightthickness=0)
        self.canvas.pack(padx=20, pady=(16, 8))
        self.draw_machine()
        self.draw_drum()
        self.draw_door()

    def draw_machine(self):
        draw = self.canvas
        draw.create_rectangle(0, 270, CANVAS_WIDTH, CANVAS_HEIGHT, fill="#cbd5e1", width=0)
        self.puddle = draw.create_oval(150, 262, 610, 296, fill="#60a5fa", width=0, state="hidden")
        draw.create_rectangle(250, 14, 510, 280, fill="#f8fafc", outline="#94a3b8", width=2)
        draw.create_rectangle(250, 14, 510, 70, fill="#e2e8f0", width=0)
        draw.create_rectangle(262, 24, 370, 60, fill="#0f172a", width=0)
        self.screen_text = draw.create_text(316, 42, text="--", fill="#4ade80", font=(SCREEN_FONT, 12, "bold"))
        self.step_lights = {}
        for index, step in enumerate(STEPS):
            x = 400 + index * 28
            self.step_lights[step] = draw.create_oval(x - 6, 30, x + 6, 42, fill="#cbd5e1", width=0)
            draw.create_text(x, 52, text=step, fill=MUTED, font=(FONT, 7))
        self.lock_text = draw.create_text(CENTER_X + 100, CENTER_Y - 80, text="", font=(FONT, 16))

    def draw_drum(self):
        draw = self.canvas
        draw.create_oval(CENTER_X - DRUM_RADIUS, CENTER_Y - DRUM_RADIUS, CENTER_X + DRUM_RADIUS, CENTER_Y + DRUM_RADIUS, fill="#334155", width=0)
        self.water = draw.create_arc(CENTER_X - DRUM_RADIUS, CENTER_Y - DRUM_RADIUS, CENTER_X + DRUM_RADIUS, CENTER_Y + DRUM_RADIUS,
                                     start=200, extent=140, style="chord", fill="#38bdf8", width=0, state="hidden")
        self.clothes = [draw.create_oval(0, 0, 0, 0, fill=color, width=0) for color in CLOTHES_COLORS]
        self.draw_clothes()

    def draw_clothes(self):
        for index, item in enumerate(self.clothes):
            angle = math.radians(self.angle + index * 120)
            x = CENTER_X + CLOTHES_RADIUS * math.cos(angle)
            y = CENTER_Y + CLOTHES_RADIUS * math.sin(angle)
            self.canvas.coords(item, x - 15, y - 10, x + 15, y + 10)

    def draw_door(self):
        self.door = self.canvas.create_oval(0, 0, 0, 0, outline="#94a3b8", width=12)
        self.show_door(closed=True)

    def show_door(self, closed):
        if closed:
            self.canvas.coords(self.door, CENTER_X - DOOR_RADIUS, CENTER_Y - DOOR_RADIUS, CENTER_X + DOOR_RADIUS, CENTER_Y + DOOR_RADIUS)
        else:
            self.canvas.coords(self.door, CENTER_X + DOOR_RADIUS, CENTER_Y - DOOR_RADIUS, CENTER_X + DOOR_RADIUS + 36, CENTER_Y + DOOR_RADIUS)

    def build_info(self):
        row = tk.Frame(self.root, bg=BACKGROUND)
        row.pack(padx=14, pady=4)
        for title in ["Step", "Time left", "Drum speed", "Loads washed"]:
            value = self.make_card(row, title)
            value.configure(font=(FONT, 15, "bold"), fg=TEXT)
            self.info[title] = value

    def build_function_cards(self):
        row = tk.Frame(self.root, bg=BACKGROUND)
        row.pack(padx=14, pady=4)
        for name in FUNCTIONS:
            label = self.make_card(row, f"{name}()")
            label.configure(font=(FONT, 9), wraplength=160, justify="left")
            self.function_labels[name] = label

    def make_card(self, parent, title):
        card = self.make_panel(parent)
        card.configure(width=175, height=62)
        card.pack_propagate(False)
        card.pack(side="left", padx=6)
        tk.Label(card, text=title, font=(FONT, 10, "bold"), fg=MUTED, bg=CARD).pack(anchor="w")
        value = tk.Label(card, bg=CARD)
        value.pack(anchor="w")
        return value

    def build_footer(self):
        self.footer = tk.Label(self.root, font=(FONT, 11, "bold"), bg=BACKGROUND, wraplength=740, justify="left")
        self.footer.pack(fill="x", padx=24, pady=(6, 16))

    def call(self, function, check, *args, hint=""):
        name = function.__name__
        try:
            result = function(*args)
        except Exception as error:
            self.status[name] = (f"⚠ {type(error).__name__}: {error}", ERROR)
            return None
        if result is None:
            self.status[name] = ("✏️ returns nothing yet", MUTED)
            return None
        if not check(result):
            self.status[name] = (f"⚠ returned {result!r} {hint}", ERROR)
            return None
        self.status[name] = ("✅ works", SUCCESS)
        return result

    def tick(self):
        self.update_timer()
        self.update_drum()
        self.update_door()
        self.draw_panel()
        self.refresh_panels()
        self.root.after(FRAME_MS, self.tick)

    def update_timer(self):
        if self.time_left is None:
            self.time_left = DONE_SECONDS if self.step == "done" else self.call(student.step_time, is_seconds, self.step)
            if self.time_left is None and self.status["next_step"][1] == MUTED:
                self.status["next_step"] = ("⏳ needs step_time() first", MUTED)
            return
        self.time_left -= DT
        if self.time_left > 0:
            return
        if self.step == "done":
            self.loads += 1
            self.start_step("wash")
            return
        new_step = self.call(student.next_step, lambda value: value == expected_next(self.step), self.step,
                             hint=f"after \"{self.step}\"")
        if new_step is not None:
            self.start_step(new_step)

    def start_step(self, step):
        self.step = step
        self.time_left = None

    def update_drum(self):
        self.speed = self.call(student.drum_speed, is_speed, self.step)
        if self.speed is None:
            return
        if self.step == "done" and self.speed > 0:
            self.warn("⚠ The drum is still turning after the wash is done! Check drum_speed().")
        self.angle = (self.angle + self.speed * DEGREES_PER_SPEED) % 360
        self.draw_clothes()

    def update_door(self):
        self.locked = self.call(student.door_locked, is_boolean, self.step)
        door_open = self.locked is False
        self.show_door(closed=not door_open)
        self.canvas.itemconfig(self.lock_text, text={True: "🔒", False: "🔓"}.get(self.locked, ""))
        splashing = door_open and self.step != "done"
        self.canvas.itemconfig(self.puddle, state="normal" if splashing else "hidden")
        if splashing:
            self.warn("⚠ The door opened while the machine is working! Water everywhere! Check door_locked().")
        if self.locked is True and self.step == "done" and self.time_left is not None and self.time_left < 1:
            self.warn("⚠ The wash is done, but the door is still locked! Check door_locked().")

    def draw_panel(self):
        seconds = "--" if self.time_left is None else f"{max(self.time_left, 0):.0f}s"
        self.canvas.itemconfig(self.screen_text, text=f"{self.step[:5].upper()} {seconds}")
        for step, light in self.step_lights.items():
            self.canvas.itemconfig(light, fill="#22c55e" if step == self.step else "#cbd5e1")
        self.canvas.itemconfig(self.water, state="normal" if self.step in WATER_STEPS else "hidden")

    def warn(self, text):
        self.warning = text
        self.warning_time = WARNING_SECONDS

    def refresh_panels(self):
        self.info["Step"].configure(text=self.step.capitalize())
        self.info["Time left"].configure(text="never" if self.time_left is None else f"{max(self.time_left, 0):.1f} s")
        self.info["Drum speed"].configure(text="-" if self.speed is None else f"{self.speed:g}")
        self.info["Loads washed"].configure(text=str(self.loads))
        for name, (text, color) in self.status.items():
            self.function_labels[name].configure(text=text, fg=color)
        self.refresh_footer()

    def refresh_footer(self):
        self.warning_time -= DT
        done = sum(1 for text, color in self.status.values() if color == SUCCESS)
        if self.warning_time > 0:
            self.footer.configure(text=self.warning, fg=ERROR)
        elif done == len(FUNCTIONS):
            self.footer.configure(text="🎉 All 4 functions work! The clothes are clean.", fg=SUCCESS)
        else:
            self.footer.configure(text=f"{done} of 4 functions working. Keep going!", fg=MUTED)


if __name__ == "__main__":
    window = tk.Tk()
    WashingApp(window)
    window.mainloop()
