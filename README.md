# Twin-Browser

Twin-Browser is a Windows desktop browser built with Python, PyQt6, and Qt WebEngine.

| Version | What you can use | How to start |
| --- | --- | --- |
| **Orbit 4.0.0** | Split screen, bookmarks, downloads, and a compact sidebar | Run the Windows x64 installer or start `main.py` on the development branch |
| **NEXUS 5.0.0 Preview 1** | Four separate workspaces with a new Qt Quick interface | Run the NEXUS installer or start `nexus_preview.py` on the development branch |

## Windows x64 setup files

- **NEXUS** — `TwinBrowser_NEXUS_v5.0.0_Preview1_Setup_x64.exe`
- **Orbit** — `TwinBrowser_Orbit_v4.0.0_Setup_x64.exe`

Both installers include Python. NEXUS installs for the current Windows user in its own folder, so you can keep Orbit installed. A Git clone contains the source code without the setup files.

## NEXUS preview

![NEXUS Gaming workspace with a search bar, site shortcuts, and live CPU and RAM usage](docs/nexus-gaming.png)

Use the sidebar or a keyboard shortcut to switch workspaces.

| Shortcut | Workspace | What it offers |
| --- | --- | --- |
| `Ctrl+1` | Gaming | Game and streaming shortcuts, plus live CPU and RAM usage for your computer |
| `Ctrl+2` | Security | A separate session with links to security resources |
| `Ctrl+3` | Developer | Quick links to GitHub, Qt, MDN, and Python documentation |
| `Ctrl+4` | Focus | A minimal page with a 25-minute timer |

Press `Ctrl+Shift+P` to search for commands. Use `Ctrl+T` to open a tab, `Ctrl+W` to close it, and `Ctrl+L` to select the address bar.

**Preview data is temporary.** Each workspace has its own tabs, cookies, and bookmarks. They clear when you close the preview. All four workspaces deny website permission requests, so features such as camera and microphone access are unavailable.

## Run from source on Windows

Both versions are available on [dev/nexus-v5](https://github.com/Nimesh-Alwis/Twin-Browser/tree/dev/nexus-v5). Install Git and Python 3.11 or later. Open PowerShell and run these commands once.

```powershell
git clone --branch dev/nexus-v5 https://github.com/Nimesh-Alwis/Twin-Browser.git
cd Twin-Browser
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install "PyQt6>=6.9" "PyQt6-WebEngine>=6.9" psutil requests yt-dlp
```

If you already have the development branch and the packages installed, open PowerShell in the project folder and choose one command below.

### Start the NEXUS preview

```powershell
.\.venv\Scripts\python.exe nexus_preview.py
```

### Start Orbit

```powershell
.\.venv\Scripts\python.exe main.py
```

In Orbit, press `Ctrl+Alt+S` for split screen, `Ctrl+Shift+A` for the AI Hub, or `Ctrl+K` to change shortcuts. Orbit saves personal data in the app folder. Check `git status` before you commit changes so you do not share bookmarks, history, or downloads.

## Build the NEXUS installer

Use 64-bit Python on Windows. Install Inno Setup 6 and complete the source setup above. Then run these commands from the project folder.

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
.\.venv\Scripts\python.exe windows\nexus\build.py
```

The build saves the setup file in `installer_dist`. The unpacked app is in `dist\nexus-preview\TwinNexus`. Keep its `_internal` folder next to `TwinNexus.exe`.
