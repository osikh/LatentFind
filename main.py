import os
import threading
import subprocess
import tkinter as tk

import keyboard
import pystray

from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageTk

from search_engine import SearchEngine

load_dotenv()

SEARCH_SHORTCUT = os.getenv("SEARCH_SHORTCUT", "alt+/")

CARD_W = 432
CARD_H = 324

GRID_COLUMNS = 2

INITIAL_RESULTS = 12
LOAD_MORE_COUNT = 12

WINDOW_WIDTH = 930
SEARCH_HEIGHT = 165
RESULT_HEIGHT = 820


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
        self.is_rendering = False

        self.all_results = []
        self.visible_results = []

        self.image_refs = []

        self.score_threshold = 0.35

        self.create_tray()
        self.create_hotkey()

        self.root.mainloop()

    def create_tray(self):
        image = Image.new("RGB", (64, 64), color="#111827")

        draw = ImageDraw.Draw(image)
        draw.rectangle([14, 14, 50, 50], fill="white")

        menu = pystray.Menu(
            pystray.MenuItem("Exit", self.exit_app))

        self.icon = pystray.Icon(
            "LatentFind",
            image,
            "LatentFind",
            menu)

        threading.Thread(
            target=self.icon.run,
            daemon=True
        ).start()

    def create_hotkey(self):
        keyboard.add_hotkey(
            SEARCH_SHORTCUT,
            self.open_search_window)

    def exit_app(self, icon=None, item=None):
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
            **kwargs)

    def draw_glass(self, canvas, width, height):
        self.round_rect(
            canvas,
            8,
            10,
            width - 8,
            height - 10,
            fill="#c7ccd8",
            outline="")

        self.round_rect(
            canvas,
            4,
            4,
            width - 4,
            height - 16,
            fill="#eef1f7",
            outline="#d9dde7",
            width=1)

    def open_search_window(self):
        if self.is_search_open:
            return

        self.is_search_open = True

        width = WINDOW_WIDTH
        height = SEARCH_HEIGHT

        self.search_window = tk.Toplevel(self.root)

        self.search_window.overrideredirect(True)

        self.search_window.attributes("-topmost", True)
        self.search_window.attributes("-alpha", 0.92)

        self.search_window.configure(bg="#000001")

        self.search_window.wm_attributes(
            "-transparentcolor",
            "#000001")

        screen_w = self.search_window.winfo_screenwidth()
        screen_h = self.search_window.winfo_screenheight()

        x = (screen_w // 2) - (width // 2)
        y = 50

        self.search_window.geometry(
            f"{width}x{height}+{x}+{y}")

        canvas = tk.Canvas(
            self.search_window,
            width=width,
            height=height,
            bg="#000001",
            bd=0,
            highlightthickness=0)

        canvas.pack(fill="both", expand=True)

        self.draw_glass(canvas, width, height)

        icon = Image.open("assets/search.png")
        icon = icon.resize((64, 64), Image.LANCZOS)

        self.search_icon_tk = ImageTk.PhotoImage(icon)

        canvas.create_image(
            64,
            48,
            image=self.search_icon_tk)

        self.search_entry = tk.Entry(
            self.search_window,
            textvariable=self.search_var,
            font=("SF Pro Display", 28),
            bg="#eef1f7",
            fg="#9ca3af",
            insertbackground="#3f3f46",
            relief="flat",
            borderwidth=0,
            highlightthickness=0)

        self.search_entry.place(
            x=115,
            y=20,
            width=740,
            height=56)

        self.search_entry.insert(
            0,
            self.placeholder_text)

        self.search_entry.icursor(0)

        slider_bg = tk.Frame(
            self.search_window,
            bg="#eef1f7")

        slider_bg.place(
            x=120,
            y=110,
            width=720,
            height=34)

        self.score_label = tk.Label(
            slider_bg,
            text=f"Confidence {self.score_threshold:.2f}",
            bg="#eef1f7",
            fg="#3f3f46",
            font=("SF Pro Display", 11, "bold"))

        self.score_label.place(
            x=8,
            y=7)

        self.score_slider = tk.Scale(
            slider_bg,
            from_=0.0,
            to=1.0,
            resolution=0.01,
            orient="horizontal",
            bg="#eef1f7",
            highlightthickness=0,
            bd=0,
            troughcolor="#bcc4d4",
            activebackground="#bcc4d4",
            command=self.on_threshold_change)

        self.score_slider.set(self.score_threshold)

        self.score_slider.place(
            x=220,
            y=-2,
            width=470)

        self.search_window.after(
            50,
            lambda: self.search_entry.focus_force())

        self.search_entry.bind("<KeyPress>", self.on_key_press)
        self.search_entry.bind("<KeyRelease>", self.on_key_release)

        self.search_window.bind(
            "<Escape>",
            self.close_search_window)

        self.create_result_window()

    def create_result_window(self):
        width = WINDOW_WIDTH
        height = RESULT_HEIGHT

        self.result_window = tk.Toplevel(self.root)

        self.result_window.overrideredirect(True)

        self.result_window.attributes("-topmost", True)
        self.result_window.attributes("-alpha", 0.92)

        self.result_window.configure(bg="#000001")

        self.result_window.wm_attributes(
            "-transparentcolor",
            "#000001")

        screen_w = self.result_window.winfo_screenwidth()

        x = (screen_w // 2) - (width // 2)
        y = 205

        self.result_window.geometry(
            f"{width}x{height}+{x}+{y}")

        bg_canvas = tk.Canvas(
            self.result_window,
            width=width,
            height=height,
            bg="#000001",
            bd=0,
            highlightthickness=0)

        bg_canvas.place(
            x=0,
            y=0,
            relwidth=1,
            relheight=1)

        self.draw_glass(
            bg_canvas,
            width,
            height)

        self.result_canvas = tk.Canvas(
            self.result_window,
            bg="#eef1f7",
            bd=0,
            highlightthickness=0)

        self.result_canvas.place(
            x=16,
            y=16,
            width=890,
            height=786)

        scrollbar = tk.Scrollbar(
            self.result_window,
            orient="vertical",
            command=self.result_canvas.yview)

        scrollbar.place(
            x=888,
            y=24,
            height=760)

        self.result_canvas.configure(
            yscrollcommand=scrollbar.set)

        self.grid_frame = tk.Frame(
            self.result_canvas,
            bg="#eef1f7")

        self.result_canvas.create_window(
            (0, 0),
            window=self.grid_frame,
            anchor="nw")

        self.grid_frame.bind(
            "<Configure>",
            lambda e: self.result_canvas.configure(
                scrollregion=self.result_canvas.bbox("all"))
        )

        self.result_canvas.bind_all(
            "<MouseWheel>",
            self.on_mousewheel)

    def on_threshold_change(self, value):
        self.score_threshold = float(value)

        self.score_label.config(
            text=f"Confidence {self.score_threshold:.2f}")

        self.show_loading()

        query = self.search_var.get().strip()

        if query and query != self.placeholder_text:
            self.show_loading()

        self.debounce_search()

    def on_key_press(self, event):
        current = self.search_entry.get()

        if current != self.placeholder_text:
            return

        self.search_entry.delete(0, tk.END)

        self.search_entry.config(
            fg="#3f3f46")

    def on_key_release(self, event):
        current = self.search_entry.get().strip()

        if not current:
            self.search_entry.delete(0, tk.END)

            self.search_entry.insert(
                0,
                self.placeholder_text)

            self.search_entry.icursor(0)

            self.search_entry.config(
                fg="#9ca3af")

            self.clear_grid()

            return

        if current == self.placeholder_text:
            return

        self.search_entry.config(
            fg="#3f3f46")

        self.debounce_search()

    def debounce_search(self):
        if self.search_debounce_job:
            self.root.after_cancel(
                self.search_debounce_job)

        self.search_debounce_job = self.root.after(
            250,
            self.perform_search)

    def perform_search(self):
        if self.is_rendering:
            return

        query = self.search_var.get().strip()

        if not query:
            return

        if query == self.placeholder_text:
            return

        threading.Thread(
            target=self.search_thread,
            args=(query,),
            daemon=True
        ).start()

    def search_thread(self, query):
        try:
            results = self.search_engine.search(
                query=query,
                limit=300)

            results = [x for x in results if x["score"] >= self.score_threshold]

            self.all_results = results
            self.visible_results = results[:INITIAL_RESULTS]

            self.root.after(
                0,
                lambda: self.render_results(
                    self.visible_results)
            )

        except Exception as e:
            print("search err:", e)

    def on_mousewheel(self, event):
        self.result_canvas.yview_scroll(
            -int(event.delta / 120),
            "units")

        bottom = self.result_canvas.yview()[1]

        if bottom > 0.95:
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

        new_items = self.all_results[current_count:next_count]

        self.visible_results.extend(new_items)

        self.root.after(
            0,
            lambda: self.append_results(new_items))

        self.is_loading_more = False

    def clear_grid(self):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

    def show_loading(self):
        self.clear_grid()

        label = tk.Label(
            self.grid_frame,
            text="LOADING...",
            bg="#eef1f7",
            fg="#3f3f46",
            font=("SF Pro Display", 22, "bold"))

        label.pack(
            pady=120)

    def open_image(self, path):
        try:
            os.startfile(path)
        except:
            subprocess.Popen(path, shell=True)

    def create_image_widget(self, item, index):
        path = item["path"]

        image = Image.open(path)

        img_w, img_h = image.size

        is_portrait = img_h > img_w

        card_h = CARD_H * 2 if is_portrait else CARD_H

        image.thumbnail(
            (CARD_W, card_h),
            Image.LANCZOS)

        bg = Image.new(
            "RGB",
            (CARD_W, card_h),
            (238, 241, 247))

        x = (CARD_W - image.width) // 2
        y = (card_h - image.height) // 2

        bg.paste(image, (x, y))

        image_tk = ImageTk.PhotoImage(bg)

        self.image_refs.append(image_tk)

        label = tk.Label(
            self.grid_frame,
            image=image_tk,
            bd=0,
            cursor="hand2")

        self.column_heights = getattr(self, "column_heights", [0, 0])

        col = self.column_heights.index(
            min(self.column_heights))

        x = col * CARD_W
        y = self.column_heights[col]

        label.place(
            x=x,
            y=y,
            width=CARD_W,
            height=card_h)

        self.column_heights[col] += card_h

        label.bind(
            "<Button-1>",
            lambda e, p=path: self.open_image(p))

        label.bind(
            "<MouseWheel>",
            self.on_mousewheel)

    def render_results(self, results):
        self.is_rendering = True

        self.clear_grid()

        self.column_heights = [0, 0]

        self.grid_frame.configure(
            width=CARD_W * 2,
            height=10000)

        self.image_refs.clear()

        if not results:
            label = tk.Label(
                self.grid_frame,
                text="NO RESULT FOUND",
                bg="#eef1f7",
                fg="#3f3f46",
                font=("SF Pro Display", 22, "bold"))

            label.pack(
                pady=100)

            self.is_rendering = False

            return

        self.render_index = 0

        self.render_batch(results)

    def render_batch(self, results):
        end = min(
            self.render_index + 4,
            len(results))

        for index in range(
            self.render_index,
            end
        ):
            try:
                self.create_image_widget(
                    results[index],
                    index)

            except Exception as e:
                print("render err:", e)

        self.render_index = end

        if self.render_index < len(results):
            self.root.after(
                1,
                lambda: self.render_batch(results))
        else:
            self.is_rendering = False

    def append_results(self, results):
        self.column_heights = getattr(self, "column_heights", [0, 0])

        start_index = len(self.visible_results) - len(results)

        for offset, item in enumerate(results):
            try:
                self.create_image_widget(
                    item,
                    start_index + offset)

            except Exception as e:
                print("append err:", e)

    def close_search_window(self, event=None):
        if not self.is_search_open:
            return

        self.is_search_open = False

        try:
            self.search_window.destroy()
        except Exception:
            pass

        try:
            self.result_window.destroy()
        except Exception:
            pass

        self.search_window = None
        self.result_window = None


if __name__ == "__main__":
    SpotlightSearchApp()
