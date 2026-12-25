# Twin-Browser

Twin-Browser is a desktop web browser built with Python, PyQt6, and Qt WebEngine. You can open two pages side by side, for example to watch a tutorial while reading the code.

## Features

- Browse in tabs and save bookmarks.
- Add shortcuts to your favorite sites on the home page.
- Block ads and trackers from known domains.
- Find and open AI websites from the AI Hub.
- Manage downloads, change the theme, and set your own keyboard shortcuts.
- View cookies and network requests with the built-in developer tools.

## Run on Windows

Install Git and Python 3.11 or later. Open PowerShell in the folder where you want to keep the project.

1. Download the project and open its folder.

   ```powershell
   git clone https://github.com/Nimesh-Alwis/Twin-Browser.git
   cd Twin-Browser
   ```

2. Create a virtual environment and install the packages.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install PyQt6 PyQt6-WebEngine requests yt-dlp
   ```

3. Start the browser.

   ```powershell
   .\.venv\Scripts\python.exe main.py
   ```

Next time, open PowerShell in the Twin-Browser folder and run only the last command.

## Default shortcuts

| Action | Shortcut |
| --- | --- |
| Open a new tab | `Ctrl+T` |
| Close the current tab | `Ctrl+W` |
| Bookmark the current page | `Ctrl+D` |
| Open split screen | `Ctrl+Alt+S` |
| Open the AI Hub | `Ctrl+Shift+A` |
| View downloads | `Ctrl+J` |
| Change keyboard shortcuts | `Ctrl+K` |

## Your data

Twin-Browser saves bookmarks, browsing history, settings, and downloads in the project folder. Check your changes with `git status` before you commit so you do not share personal data by mistake.
