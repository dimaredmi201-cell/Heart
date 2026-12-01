import math
import random
import time
import tkinter as tk
from tkinter import font as tkfont

# ---------------- USTAWIENIA ----------------
WIDTH, HEIGHT = 900, 760
HEART_SCALE = 240            # rozmiar serca
ROW_HEIGHT = 17              # odstęp między wierszami napisów
WORD_GAP = 8                 # odstęp między napisami w wierszu
TEXT = "I LOVE YOU"

FLY_DURATION = 1.9           # ile sekund leci jeden napis
MAX_DELAY = 3.5              # w ciągu ilu sekund startują wszystkie napisy
FRAME_MS = 16                # ok. 60 FPS

BG_TOP = (36, 8, 60)         # fiolet (góra tła)
BG_BOTTOM = (140, 30, 85)    # róż (dół tła)

WORD_COLORS = [
    (255, 77, 109),
    (255, 117, 143),
    (255, 143, 163),
    (255, 179, 193),
    (255, 235, 240),
]
HEART_CENTER = (WIDTH / 2, 385)


# ---------------- FUNKCJE POMOCNICZE ----------------
def to_hex(rgb):
    r, g, b = (max(0, min(255, int(v))) for v in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


def mix(color_a, color_b, amount):
    """Miesza dwa kolory RGB (amount: 0..1)."""
    return tuple(a + (b - a) * amount for a, b in zip(color_a, color_b))


def ease_out_cubic(t):
    return 1 - (1 - t) ** 3


def inside_heart(px, py):
    """Sprawdza, czy punkt ekranu leży wewnątrz serca."""
    x = (px - HEART_CENTER[0]) / HEART_SCALE
    y = (HEART_CENTER[1] - py) / HEART_SCALE
    return (x * x + y * y - 1) ** 3 - x * x * y ** 3 <= 0


# ---------------- TŁO ----------------
def draw_background(canvas):
    for y in range(HEIGHT):
        color = mix(BG_TOP, BG_BOTTOM, y / HEIGHT)
        canvas.create_line(0, y, WIDTH, y, fill=to_hex(color))


class FloatingHeart:
    """Małe serduszko unoszące się w tle."""

    def __init__(self, canvas):
        self.canvas = canvas
        self.size = random.randint(10, 26)
        self.speed = random.uniform(0.4, 1.3)
        self.sway = random.uniform(10, 30)
        self.phase = random.uniform(0, math.tau)
        self.base_x = random.uniform(0, WIDTH)
        self.y = random.uniform(0, HEIGHT)
        color = mix(BG_BOTTOM, (255, 170, 200), random.uniform(0.3, 0.7))
        self.item = canvas.create_text(
            self.base_x, self.y, text="♥",
            font=("Arial", self.size), fill=to_hex(color),
        )

    def update(self, now):
        self.y -= self.speed
        if self.y < -30:
            self.y = HEIGHT + 30
            self.base_x = random.uniform(0, WIDTH)
        x = self.base_x + math.sin(now + self.phase) * self.sway
        self.canvas.coords(self.item, x, self.y)


# ---------------- NAPISY SKŁADAJĄCE SERCE ----------------
class Word:
    """Jeden napis 'I LOVE YOU', który leci na swoje miejsce w sercu."""

    def __init__(self, canvas, target_x, target_y):
        self.canvas = canvas
        self.target = (target_x, target_y)
        self.start = self._random_start()
        self.delay = random.uniform(0, MAX_DELAY)
        self.color = random.choice(WORD_COLORS)
        self.item = canvas.create_text(
            self.start[0], self.start[1], text=TEXT,
            font=("Arial", 9, "bold"), fill=to_hex(BG_BOTTOM),
        )

    @staticmethod
    def _random_start():
        side = random.choice("tblr")
        if side == "t":
            return random.uniform(0, WIDTH), -40
        if side == "b":
            return random.uniform(0, WIDTH), HEIGHT + 40
        if side == "l":
            return -80, random.uniform(0, HEIGHT)
        return WIDTH + 80, random.uniform(0, HEIGHT)

    def update(self, elapsed, pulse):
        progress = (elapsed - self.delay) / FLY_DURATION
        progress = max(0.0, min(1.0, progress))
        eased = ease_out_cubic(progress)

        x = self.start[0] + (self.target[0] - self.start[0]) * eased
        y = self.start[1] + (self.target[1] - self.start[1]) * eased

        # Bicie serca: po złożeniu napisy lekko "pulsują" względem środka
        if progress >= 1.0:
            cx, cy = HEART_CENTER
            x = cx + (x - cx) * pulse
            y = cy + (y - cy) * pulse

        self.canvas.coords(self.item, x, y)
        self.canvas.itemconfigure(
            self.item,
            fill=to_hex(mix(BG_BOTTOM, self.color, min(1.0, progress * 1.6))),
        )


def build_words(canvas, text_width):
    """Wypełnia serce wierszami napisów (rząd po rzędzie)."""
    words = []
    cx, cy = HEART_CENTER
    top = int(cy - HEART_SCALE * 1.3)
    bottom = int(cy + HEART_SCALE * 1.05)

    for row_y in range(top, bottom, ROW_HEIGHT):
        # Znajdź odcinki wiersza leżące wewnątrz serca
        segments = []
        start = None
        for px in range(0, WIDTH, 2):
            inside = inside_heart(px, row_y)
            if inside and start is None:
                start = px
            elif not inside and start is not None:
                segments.append((start, px))
                start = None

        for seg_start, seg_end in segments:
            usable = (seg_end - seg_start) - text_width
            if usable < 0:
                continue
            count = int(usable // (text_width + WORD_GAP)) + 1
            step = usable / (count - 1) if count > 1 else 0
            for i in range(count):
                x = seg_start + text_width / 2 + step * i
                if count == 1:
                    x = (seg_start + seg_end) / 2
                words.append(Word(canvas, x, row_y))

    return words


# ---------------- PROGRAM ----------------
def main():
    root = tk.Tk()
    root.title("I LOVE YOU")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, highlightthickness=0)
    canvas.pack()

    draw_background(canvas)
    hearts = [FloatingHeart(canvas) for _ in range(30)]

    text_font = tkfont.Font(family="Arial", size=9, weight="bold")
    words = build_words(canvas, text_font.measure(TEXT))

    state = {"running": True}
    start_time = time.perf_counter()

    def on_close():
        state["running"] = False
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)

    def tick():
        if not state["running"]:
            return

        now = time.perf_counter()
        elapsed = now - start_time

        # Podwójne "dum-dum" bicia serca
        beat = max(0.0, math.sin(elapsed * 2 * math.pi * 1.1)) ** 6
        pulse = 1.0 + 0.035 * beat

        for heart in hearts:
            heart.update(now)
        for word in words:
            word.update(elapsed, pulse)

        root.after(FRAME_MS, tick)

    tick()
    root.mainloop()


if __name__ == "__main__":
    main()