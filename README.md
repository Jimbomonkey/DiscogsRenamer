# TrackRenamer

A PyQt6-based desktop application that automates renaming audio files in a folder using tracklisting data from a selected Discogs release. 

It retrieves release tracklisting data, allows you to match tracks to files, and applies consistent filename rules through a clean GUI.

The application needs a personal access token, linked to your Discogs account, to fetch tracklists from Discogs.

1. Log in to Discogs and go to [Developer settings](https://www.discogs.com/settings/developers).
2. Generate a personal access token and copy it.
3. Paste it into TrackRenamer when asked.

TrackRenamer doesn't keep its own copy of your token. It saves the token to your computer's keyring and loads it from there when needed. The token is only ever sent to Discogs, to fetch tracklists.

Treat your token like a password, as it gives access to your Discogs account.  If you think someone else has seen it, generate a new one on the same page.

This application uses Discogs' API but is not affiliated with, sponsored or endorsed by Discogs. 'Discogs' is a trademark of Zink Media, LLC.

![Main window](screenshots/main_window.png)

## Features

- Enter a Discogs release ID to fetch its tracklisting
- Browse and select your local folder of audio tracks
- The files being renamed can be reordered if needed
- Rename every file in the folder or just a selected subset
- Specify the formatting of the filename and the information included
- Rename files safely with user-controlled substitution for invalid filename characters

## Download & Run

### Windows

1. Download the .exe from the Assets of the [latest release](https://github.com/Jimbomonkey/TrackRenamer/releases/latest)

2. Double‑click to run

### Linux (AppImage)

1. Download the AppImage from the Assets of the [latest release](https://github.com/Jimbomonkey/TrackRenamer/releases/latest)

2. Make it executable:

    ```bash
    chmod +x TrackRenamer-*.AppImage
    ```

3. Run it:

    ```bash
    ./TrackRenamer-*.AppImage
    ```

    If you see a message like

    ```bash
    dlopen(): error loading libfuse.so.2

    AppImages require FUSE to run. 
    You might still be able to extract the contents of this AppImage 
    if you run it with the --appimage-extract option. 
    See https://github.com/AppImage/AppImageKit/wiki/FUSE 
    for more information
    ```
    then you will need to install FUSE v2.  Modern distros ship with FUSE v3, but AppImages are built to run on FUSE v2

    It is ok to install fuse2 alongside fuse3:

    ```bash
    sudo apt install libfuse2
    ```

## Developer Setup (Linux)

1. Install system dependencies

```bash
chmod +x scripts/setup-system.sh
./scripts/setup-system.sh
```
This installs Python tooling (pipx, uv) and the system libraries required for running PyQt6 applications and building the project with PyInstaller.

2. Create and activate a virtual environment

```bash
# In a new terminal (to pick up the uv path update)
uv venv
source .venv/bin/activate
```

3. Install project dependencies

```bash
uv sync --group dev
```

This installs both the runtime and development dependencies defined in pyproject.toml.

## Developer Setup (Windows)

1. Install pipx (Python application manager)

```powershell
# In a PowerShell terminal
.\scripts\setup-system.ps1
```

This installs pipx and updates your PATH.
A new terminal is required for the PATH change to take effect.

2. Install uv

```powershell
# In a new PowerShell terminal (to pick up the PATH update)
pipx install uv
```

3. Create and activate a virtual environment

```powershell
uv venv
.\.venv\Scripts\activate.ps1
```

4. Install project dependencies

```powershell
uv sync --group dev
```

This installs both the runtime and development dependencies defined in pyproject.toml.

## Running from Source

### From the command line:

```bash
python main.py
```

### From VS Code:

* Use the included launch.json to start the application from main.py

## Building a Standalone Executable

If you want to build a standalone executable for your own system (not an AppImage), use PyInstaller in onefile mode. This applies to both Windows and Linux.

Note that PyInstaller uses different path separators for --add-data depending on the platform:

* Linux / macOS: SRC:DEST
* Windows: SRC;DEST

```bash
uv run pyinstaller --noconfirm --name TrackRenamer --windowed --onefile --add-data="trackrenamer/gui/icons:trackrenamer/gui/icons" main.py
```

This command produces a single executable in the dist/ directory.

If you want to build an AppImage, use PyInstaller in onedir mode and then package the directory using appimagetool.

## Contributing

See `CONTRIBUTING.md` for guidelines on pull requests and testing requirements.

## License

GPL-3.0. See `LICENSE` for details.




