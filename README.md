# LatentFind

A Windows system tray application with keyboard shortcut support that provides a Spotlight-like search interface.

## Features

- Runs in system tray with right-click menu
- Exit option from system tray menu
- Keyboard shortcut (Alt+/) to open search bar
- Spotlight-style search interface
- 5x5 image grid results display
- Animated skeleton loading for search results

## Installation

1. Install Python 3.6+
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python main.py
   ```

## Configuration

Configuration is managed through `.env` file:
- `SEARCH_SHORTCUT`: Define the keyboard shortcut (default: Alt+/)

## Usage

1. The application runs in the system tray
2. Right-click the tray icon to exit
3. Press `Alt+/` to open the search bar
4. Type your search query and press Enter
5. Results will be displayed in a 5x5 grid
6. While searching, animated skeleton loading will be shown

## Requirements

- Windows OS
- Python 3.6+