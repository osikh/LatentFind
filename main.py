import os
import sys
import keyboard
import pystray
from PIL import Image, ImageDraw
import tkinter as tk
from tkinter import ttk
from dotenv import load_dotenv
import threading
import time

# Load environment variables
load_dotenv()

# Get the search shortcut from .env
SEARCH_SHORTCUT = os.getenv('SEARCH_SHORTCUT', 'Alt+/')

class SpotlightApp:
    def __init__(self):
        self.root = None
        self.search_window = None
        self.is_search_visible = False
        self.setup_tray_icon()
        self.setup_keyboard_shortcut()
        
    def setup_tray_icon(self):
        """Setup system tray icon with exit option"""
        # Create a simple image for the tray icon
        image = Image.new('RGB', (64, 64), color='blue')
        draw = ImageDraw.Draw(image)
        draw.rectangle([10, 10, 54, 54], fill='white')
        draw.rectangle([20, 20, 44, 44], fill='blue')
        
        # Create tray menu
        menu = pystray.Menu(
            pystray.MenuItem('Exit', self.exit_app)
        )
        
        # Create tray icon
        self.tray_icon = pystray.Icon("SpotlightApp", image, "Spotlight Search", menu)
        
    def setup_keyboard_shortcut(self):
        """Setup keyboard shortcut to show search"""
        try:
            keyboard.add_hotkey(SEARCH_SHORTCUT, self.show_search)
            print(f"Shortcut '{SEARCH_SHORTCUT}' registered successfully")
        except Exception as e:
            print(f"Error setting up shortcut: {e}")
            
    def show_search(self):
        """Show the spotlight search window"""
        if not self.is_search_visible:
            self.is_search_visible = True
            # Run in separate thread to avoid blocking
            threading.Thread(target=self._create_search_window, daemon=True).start()
            
    def _create_search_window(self):
        """Create and show the search window"""
        # Create main window
        self.search_window = tk.Tk()
        self.search_window.overrideredirect(True)  # Remove window decorations
        self.search_window.wm_attributes("-topmost", True)  # Keep on top
        self.search_window.configure(bg='white')
        
        # Get screen dimensions
        screen_width = self.search_window.winfo_screenwidth()
        screen_height = self.search_window.winfo_screenheight()
        
        # Position window in the center of the screen
        window_width = int(screen_width * 0.6)
        window_height = int(screen_height * 0.8)
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        self.search_window.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        # Create search frame
        search_frame = tk.Frame(self.search_window, bg='white')
        search_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Search entry
        self.search_entry = tk.Entry(
            search_frame, 
            font=('Arial', 16), 
            bd=2, 
            relief=tk.RAISED,
            highlightthickness=0
        )
        self.search_entry.pack(fill=tk.X, pady=(0, 20))
        self.search_entry.focus_set()
        
        # Bind Enter key to search
        self.search_entry.bind('<Return>', self.on_search)
        
        # Results frame (initially hidden)
        self.results_frame = tk.Frame(search_frame, bg='white')
        self.results_frame.pack(fill=tk.BOTH, expand=True)
        
        # Hide results initially
        self.results_frame.pack_forget()
        
        # Bind Escape key to close
        self.search_window.bind('<Escape>', self.close_search)
        
        # Handle window closing
        self.search_window.protocol("WM_DELETE_WINDOW", self.close_search)
        
        # Start the GUI
        self.search_window.mainloop()
        
    def on_search(self, event=None):
        """Handle search action"""
        query = self.search_entry.get().strip()
        if query:
            self.show_skeleton_animation()
            # Simulate search processing
            threading.Thread(target=self.process_search, args=(query,), daemon=True).start()
            
    def show_skeleton_animation(self):
        """Show animated skeleton loading"""
        # Clear previous results
        for widget in self.results_frame.winfo_children():
            widget.destroy()
            
        # Show skeleton animation
        self.skeleton_frame = tk.Frame(self.results_frame, bg='white')
        self.skeleton_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create 5x5 grid of skeleton placeholders
        for i in range(5):
            row_frame = tk.Frame(self.skeleton_frame, bg='white')
            row_frame.pack(fill=tk.X, pady=2)
            for j in range(5):
                # Create a placeholder with a loading animation
                frame = tk.Frame(row_frame, width=100, height=100, bg='lightgray')
                frame.pack(side=tk.LEFT, padx=2, pady=2)
                
                # Add animated skeleton effect (simulated)
                label = tk.Label(frame, text="Loading...", bg='lightgray')
                label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
                
        self.results_frame.pack(fill=tk.BOTH, expand=True)
        
    def process_search(self, query):
        """Simulate search processing - replace with actual search logic"""
        # Simulate some delay for search processing
        time.sleep(1)
        
        # Update UI on main thread
        self.search_window.after(0, self.show_results, query)
        
    def show_results(self, query):
        """Show search results in a 5x5 grid"""
        # Clear previous results
        for widget in self.results_frame.winfo_children():
            widget.destroy()
            
        # Create 5x5 grid of result items (simulated images)
        result_frame = tk.Frame(self.results_frame, bg='white')
        result_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create a grid of 5x5 items
        for i in range(5):
            row_frame = tk.Frame(result_frame, bg='white')
            row_frame.pack(fill=tk.X, pady=2)
            for j in range(5):
                # Create a placeholder with simulated image data
                frame = tk.Frame(row_frame, width=100, height=100, bg='lightblue', bd=1, relief=tk.RAISED)
                frame.pack(side=tk.LEFT, padx=2, pady=2)
                
                # Add text label to simulate image content
                label = tk.Label(frame, text=f"Result {i*5+j+1}", bg='lightblue')
                label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
                
        self.results_frame.pack(fill=tk.BOTH, expand=True)
        
    def close_search(self, event=None):
        """Close the search window"""
        if self.search_window:
            self.search_window.destroy()
            self.is_search_visible = False
            
    def exit_app(self, icon=None, item=None):
        """Exit the application"""
        # Remove keyboard shortcut
        try:
            keyboard.remove_hotkey(SEARCH_SHORTCUT)
        except:
            pass
            
        # Stop tray icon
        if hasattr(self, 'tray_icon'):
            self.tray_icon.stop()
            
        # Exit app
        sys.exit(0)
        
    def run(self):
        """Run the application"""
        # Start system tray in a separate thread
        tray_thread = threading.Thread(target=self.tray_icon.run, daemon=True)
        tray_thread.start()
        
        # Keep main thread alive
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.exit_app()

if __name__ == "__main__":
    app = SpotlightApp()
    app.run()