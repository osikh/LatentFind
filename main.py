import os
import threading
import tkinter as tk

import keyboard
import pystray

from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageTk

from search_engine import SearchEngine

load_dotenv()

SEARCH_SHORTCUT = os.getenv("SEARCH_SHORTCUT", "alt+/")

CARD_W = 255
CARD_H = 150

GRID_COLUMNS = 3

INITIAL_RESULTS = 27
LOAD_MORE_COUNT = 27

WINDOW_WIDTH = 900
SEARCH_HEIGHT = 110
RESULT_HEIGHT = 620


class SpotlightSearchApp:

    def __init__(self):
        self.search_engine = SearchEngine()

        self.root = tk.Tk()
        self.root.withdraw()

        self.search_window = None
        self.result_window = None

        self.search_entry = None

        self.result_canvas = None
        self.grid_frame = None

        self.search_var = tk.StringVar()

        self.placeholder_text = "Search image..."

        self.search_debounce_job = None

        self.is_search_open = False
        self.is_loading_more = False

        self.all_results = []
        self.visible_results = []

        self.image_refs = []

        self.create_tray()
        self.create_hotkey()

        self.root.mainloop()

    def create_tray(self):
        image = Image.new("RGB", (64, 64), color="#111827")

        draw = ImageDraw.Draw(image)
        draw.rectangle([14, 14, 50, 50], fill="white")

        menu = pystray.Menu(
            pystray.MenuItem("Exit", self.exit_app)
        )

        self.icon = pystray.Icon(
            "LatentFind",
            image,
            "LatentFind",
            menu
        )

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

    def round_rect(self, canvas, x1, y1, x2, y2, radius=45, **kwargs):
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

    def draw_glass(self, canvas, width, height):
        self.round_rect(
            canvas,
            8,
            10,
            width - 8,
            height - 10,
            fill="#c7ccd8",
            outline=""
        )

        self.round_rect(
            canvas,
            4,
            4,
            width - 4,
            height - 16,
            fill="#eef1f7",
            outline="#d9dde7",
            width=1
        )

    def open_search_window(self):
        if self.is_search_open:
            return

        self.is_search_open = True

        width = WINDOW_WIDTH
        height = SEARCH_HEIGHT

        self.search_window = tk.Toplevel(self.root)

        self.search_window.overrideredirect(True)

        self.search_window.attributes("-topmost", True)
        self.search_window.attributes("-alpha", 0.88)

        self.search_window.configure(bg="#000001")

        self.search_window.wm_attributes(
            "-transparentcolor",
            "#000001"
        )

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

        self.draw_glass(canvas, width, height)

        icon = Image.open("assets/search.png")
        icon = icon.resize((64, 64), Image.LANCZOS)

        self.search_icon_tk = ImageTk.PhotoImage(icon)

        canvas.create_image(
            64,
            height // 2 - 5,
            image=self.search_icon_tk
        )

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

        self.search_entry.bind("<KeyPress>", self.on_key_press)
        self.search_entry.bind("<KeyRelease>", self.on_key_release)

        self.search_window.bind(
            "<Escape>",
            self.close_search_window
        )

        self.create_result_window()

        self.render_skeleton()

    def create_result_window(self):
        width = WINDOW_WIDTH
        height = RESULT_HEIGHT

        self.result_window = tk.Toplevel(self.root)

        self.result_window.overrideredirect(True)

        self.result_window.attributes("-topmost", True)
        self.result_window.attributes("-alpha", 0.88)

        self.result_window.configure(bg="#000001")

        self.result_window.wm_attributes(
            "-transparentcolor",
            "#000001"
        )

        screen_w = self.result_window.winfo_screenwidth()
        screen_h = self.result_window.winfo_screenheight()

        x = (screen_w // 2) - (width // 2)
        y = int(screen_h * 0.18) + 130

        self.result_window.geometry(
            f"{width}x{height}+{x}+{y}"
        )

        bg_canvas = tk.Canvas(
            self.result_window,
            width=width,
            height=height,
            bg="#000001",
            bd=0,
            highlightthickness=0
        )

        bg_canvas.place(
            x=0,
            y=0,
            relwidth=1,
            relheight=1
        )

        self.draw_glass(
            bg_canvas,
            width,
            height
        )

        self.result_canvas = tk.Canvas(
            self.result_window,
            width=width,
            height=height,
            bg="#eef1f7",
            bd=0,
            highlightthickness=0
        )

        self.result_canvas.place(
            x=20,
            y=20,
            width=860,
            height=580
        )

        scrollbar = tk.Scrollbar(
            self.result_window,
            orient="vertical",
            command=self.result_canvas.yview
        )

        scrollbar.place(
            x=860,
            y=30,
            height=560
        )

        self.result_canvas.configure(
            yscrollcommand=scrollbar.set
        )

        self.grid_frame = tk.Frame(
            self.result_canvas,
            bg="#eef1f7"
        )

        self.result_canvas.create_window(
            (0, 0),
            window=self.grid_frame,
            anchor="nw"
        )

        self.grid_frame.bind(
            "<Configure>",
            lambda e: self.result_canvas.configure(
                scrollregion=self.result_canvas.bbox("all")
            )
        )

        widgets = [
            self.result_window,
            self.result_canvas,
            self.grid_frame
        ]

        for widget in widgets:
            widget.bind_all(
                "<MouseWheel>",
                self.on_mousewheel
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
        current = self.search_entry.get().strip()

        if not current:
            self.search_entry.delete(0, tk.END)

            self.search_entry.insert(
                0,
                self.placeholder_text
            )

            self.search_entry.icursor(0)

            self.search_entry.config(
                fg="#9ca3af"
            )

            return

        if current == self.placeholder_text:
            return

        self.search_entry.config(
            fg="#3f3f46"
        )

        self.debounce_search()

    def debounce_search(self):
        if self.search_debounce_job:
            self.root.after_cancel(
                self.search_debounce_job
            )

        self.search_debounce_job = self.root.after(
            250,
            self.perform_search
        )

    def perform_search(self):
        query = self.search_var.get().strip()

        if not query:
            return

        if query == self.placeholder_text:
            return

        self.render_skeleton()

        threading.Thread(
            target=self.search_thread,
            args=(query,),
            daemon=True
        ).start()

    def search_thread(self, query):
        try:
            results = self.search_engine.search(
                query=query,
                limit=300
            )

            self.all_results = results
            self.visible_results = results[:INITIAL_RESULTS]

            if results:
                self.root.after(
                    0,
                    lambda: self.render_results(
                        self.visible_results
                    )
                )

        except Exception as e:
            print("search err:", e)

    def on_mousewheel(self, event):
        self.result_canvas.yview_scroll(
            -int(event.delta / 120),
            "units"
        )

        bottom = self.result_canvas.yview()[1]

        if bottom > 0.92:
            self.load_more_results()

        return "break"

    def load_more_results(self):
        if self.is_loading_more:
            return

        current_count = len(self.visible_results)

        if current_count >= len(self.all_results):
            return

        self.is_loading_more = True

        next_count = current_count + LOAD_MORE_COUNT

        self.visible_results = self.all_results[:next_count]

        self.render_results(
            self.visible_results
        )

        self.is_loading_more = False

    def clear_grid(self):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

    def render_skeleton(self):
        self.clear_grid()

        for row in range(9):
            for col in range(3):

                frame = tk.Frame(
                    self.grid_frame,
                    width=CARD_W,
                    height=CARD_H,
                    bg="#d7dce5"
                )

                frame.grid(
                    row=row,
                    column=col,
                    padx=9,
                    pady=9
                )

                frame.grid_propagate(False)

                frame.bind(
                    "<MouseWheel>",
                    self.on_mousewheel
                )

    def render_results(self, results):
        self.clear_grid()

        self.image_refs.clear()

        for index, item in enumerate(results):

            row = index // GRID_COLUMNS
            col = index % GRID_COLUMNS

            try:
                image = Image.open(item["path"])

                image = image.resize(
                    (CARD_W, CARD_H),
                    Image.LANCZOS
                )

                image_tk = ImageTk.PhotoImage(image)

                self.image_refs.append(image_tk)

                label = tk.Label(
                    self.grid_frame,
                    image=image_tk,
                    bd=0
                )

                label.grid(
                    row=row,
                    column=col,
                    padx=9,
                    pady=9
                )

                label.bind(
                    "<MouseWheel>",
                    self.on_mousewheel
                )

            except Exception as e:
                print("render err:", e)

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


if __name__ == "__main__":
    SpotlightSearchApp()
