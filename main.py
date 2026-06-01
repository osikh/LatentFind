import os
import threading
import tkinter as tk

import keyboard
import pystray

from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageTk

load_dotenv()
SEARCH_SHORTCUT = os.getenv("SEARCH_SHORTCUT", "alt+/")

class SpotlightSearchApp:

    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()

        self.search_window = None
        self.search_entry = None

        self.search_var = tk.StringVar()

        self.is_search_open = False

        self.placeholder_text = "Search image..."

        self.create_tray()
        self.create_hotkey()

        self.root.mainloop()

    def create_tray(self):
        image = Image.new("RGB", (64, 64), color="#111827")
        draw = ImageDraw.Draw(image)

        draw.rectangle(
            [14, 14, 50, 50],
            fill="white"
        )

        menu = pystray.Menu(
            pystray.MenuItem("Exit", self.exit_app)
        )
        self.icon = pystray.Icon("LatentFind", image, "LatentFind", menu)

        threading.Thread(
            target=self.icon.run,
            daemon=True
        ).start()

    def create_hotkey(self):
        keyboard.add_hotkey(
            SEARCH_SHORTCUT,
            self.open_search_window
        )

    def exit_app(self, icon=None, item=None):
        try:
            keyboard.unhook_all()
        except:
            pass

        try:
            self.icon.visible = False
            self.icon.stop()
        except:
            pass

        try:
            self.root.quit()
            self.root.destroy()
        except:
            pass

        os._exit(0)

    def open_search_window(self):
        if self.is_search_open:
            return

        self.is_search_open = True
        width = 900
        height = 110

        self.search_window = tk.Toplevel(self.root)
        self.search_window.overrideredirect(True)

        self.search_window.attributes("-topmost", True)

        self.search_window.attributes("-alpha", 0.88)

        self.search_window.configure(bg="#000001")

        self.search_window.wm_attributes("-transparentcolor", "#000001")

        screen_w = self.search_window.winfo_screenwidth()
        screen_h = self.search_window.winfo_screenheight()

        x = (screen_w // 2) - (width // 2)
        y = int(screen_h * 0.18)

        self.search_window.geometry(
            f"{width}x{height}+{x}+{y}"
        )

        canvas = tk.Canvas(
            self.search_window,
            width=width,
            height=height,
            bg="#000001",
            bd=0,
            highlightthickness=0
        )

        canvas.pack(fill="both", expand=True)

        def round_rect(x1, y1, x2, y2, radius=45, **kwargs):
            points = [
                x1 + radius, y1,
                x2 - radius, y1,
                x2, y1,
                x2, y1 + radius,
                x2, y2 - radius,
                x2, y2,
                x2 - radius, y2,
                x1 + radius, y2,
                x1, y2,
                x1, y2 - radius,
                x1, y1 + radius,
                x1, y1
            ]

            return canvas.create_polygon(
                points,
                smooth=True,
                splinesteps=36,
                **kwargs
            )

        round_rect(
            8,
            10,
            width - 8,
            height - 10,
            fill="#c7ccd8",
            outline=""
        )

        round_rect(
            4,
            4,
            width - 4,
            height - 16,
            fill="#eef1f7",
            outline="#d9dde7",
            width=1
        )

        # search icon
        icon_size = 64

        search_icon = Image.open("assets/search.png")

        search_icon = search_icon.resize(
            (icon_size, icon_size),
            Image.LANCZOS
        )

        self.search_icon_tk = ImageTk.PhotoImage(search_icon)
        
        canvas.create_image(
            64,
            height // 2 - 5,
            image=self.search_icon_tk
        )

        # search input
        self.search_entry = tk.Entry(
            self.search_window,
            textvariable=self.search_var,

            font=("SF Pro Display", 26),

            bg="#eef1f7",
            fg="#9ca3af",

            insertbackground="#3f3f46",

            relief="flat",
            borderwidth=0,
            highlightthickness=0
        )

        self.search_entry.place(
            x=115,
            y=30,
            width=730,
            height=45
        )

        self.search_var.set("")

        self.search_entry.insert(
            0,
            self.placeholder_text
        )

        self.search_entry.icursor(0)

        self.search_window.after(
            50,
            lambda: self.search_entry.focus_force()
        )

        self.search_entry.bind(
            "<KeyPress>",
            self.on_key_press
        )

        self.search_entry.bind(
            "<KeyRelease>",
            self.on_key_release
        )

        self.search_entry.bind(
            "<Return>",
            self.on_search
        )

        self.search_window.bind(
            "<Escape>",
            self.close_search_window
        )

        self.search_window.bind(
            "<FocusOut>",
            lambda e: self.close_search_window()
        )

    def on_key_press(self, event):
        ignore = [
            "Left",
            "Right",
            "Up",
            "Down",

            "Shift_L",
            "Shift_R",

            "Control_L",
            "Control_R",

            "Escape",
            "Return",

            "Home",
            "End"
        ]

        if event.keysym in ignore:
            return

        current = self.search_entry.get()
        if current != self.placeholder_text:
            return

        self.search_entry.delete(0, tk.END)
        self.search_entry.config(
            fg="#3f3f46"
        )

    def on_key_release(self, event):
        current = self.search_entry.get()

        if current:
            return

        self.search_entry.insert(
            0,
            self.placeholder_text
        )

        self.search_entry.config(
            fg="#9ca3af"
        )

        self.search_entry.icursor(0)

    def on_search(self, event=None):
        query = self.search_var.get().strip()

        if not query:
            return

        if query == self.placeholder_text:
            return

        print(query)
        self.create_result_window()

    def close_search_window(self, event=None):
        if not self.is_search_open:
            return

        self.is_search_open = False
        try:
            self.search_window.destroy()
        except:
            pass

        try:
            self.result_window.destroy()
        except:
            pass

        self.search_window = None
        self.result_window = None

    def create_result_window(self):
        width = 900
        height = 620

        self.result_window = tk.Toplevel(self.root)
        self.result_window.overrideredirect(True)
        self.result_window.attributes("-topmost", True)
        self.result_window.attributes("-alpha", 0.88)
        self.result_window.configure(bg="#000001")
        self.result_window.wm_attributes("-transparentcolor", "#000001")

        screen_w = self.result_window.winfo_screenwidth()
        screen_h = self.result_window.winfo_screenheight()

        x = (screen_w // 2) - (width // 2)
        # search box height + gap
        y = int(screen_h * 0.18) + 130

        self.result_window.geometry(
            f"{width}x{height}+{x}+{y}"
        )

        canvas = tk.Canvas(
            self.result_window,
            width=width,
            height=height,
            bg="#000001",
            bd=0,
            highlightthickness=0
        )

        canvas.pack(
            fill="both",
            expand=True
        )

        def round_rect(x1, y1, x2, y2, radius=45, **kwargs):
            points = [
                x1 + radius, y1,
                x2 - radius, y1,
                x2, y1,
                x2, y1 + radius,
                x2, y2 - radius,
                x2, y2,
                x2 - radius, y2,
                x1 + radius, y2,
                x1, y2,
                x1, y2 - radius,
                x1, y1 + radius,
                x1, y1
            ]

            return canvas.create_polygon(
                points,
                smooth=True,
                splinesteps=36,
                **kwargs
            )

        # shadow
        round_rect(
            8,
            10,
            width - 8,
            height - 10,
            fill="#c7ccd8",
            outline=""
        )

        # glass background
        round_rect(
            4,
            4,
            width - 4,
            height - 16,
            fill="#eef1f7",
            outline="#d9dde7",
            width=1
        )

        self.result_canvas = canvas
        self.render_skeleton()

    def render_skeleton(self):
        canvas = self.result_canvas
        start_x = 35
        start_y = 35
        card_w = 255
        card_h = 150
        gap_x = 18
        gap_y = 18

        self.skeleton_items = []

        # 3 columns
        # infinite rows later
        for row in range(3):
            for col in range(3):
                x1 = start_x + (col * (card_w + gap_x))
                y1 = start_y + (row * (card_h + gap_y))
                x2 = x1 + card_w
                y2 = y1 + card_h

                item = canvas.create_rectangle(
                    x1,
                    y1,
                    x2,
                    y2,
                    fill="#d7dce5",
                    outline="",
                    width=0
                )
                self.skeleton_items.append(item)
        self.skeleton_phase = False
        self.animate_skeleton()

    def animate_skeleton(self):
        if not self.result_window:
            return

        self.skeleton_phase = not self.skeleton_phase
        color = "#d7dce5"

        if self.skeleton_phase:
            color = "#c8ced9"

        for item in self.skeleton_items:
            self.result_canvas.itemconfig(
                item,
                fill=color
            )

        self.result_window.after(
            450,
            self.animate_skeleton
        )

if __name__ == "__main__":
    SpotlightSearchApp()