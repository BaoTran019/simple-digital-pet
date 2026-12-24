# Desktop Pet

<p align="center">
  <img src="/assets/icon.png" alt="Desktop Pet Logo" width="200"/>
</p>

A simple desktop pet that wanders around your screen.  
Built just for fun and tinkering — nothing serious.

## Features

- Cute pet roaming freely across your desktop
- Always-on-top, borderless window with transparent background
- Flip-book animation from sprite sheet
- Right-click to open the "Exit" menu
- Press `Esc`, `Q`, or `q` to close

## How to Run

### Option 1: Run with Python

Make sure you have Python 3.10+ installed, then run:

```bash
python desktop_pet.py
```

### Option 2: Run the Executable

Double-click `dist/desktop_pet.exe` (no Python installation required).

## Changing the Sprite Sheet

You can use your own sprite sheet image instead of the default one.

1. Replace `assets/moving/moving.png` with your own PNG file.
2. Open `desktop_pet.py` and find this line near the top:

   ```python
   NUM_FRAMES = 9   # number of frames horizontally on the sprite sheet
   ```

3. Count how many individual frames are arranged horizontally in your sprite sheet image, then set `NUM_FRAMES` to that exact number.

   - Example: if your sprite sheet has 12 frames side by side, change it to `NUM_FRAMES = 12`.
   - If you do not set it correctly, the animation will look wrong (frames may be cut or merged).

4. (Optional) If your sprite sheet background is not transparent and you want a specific color to be treated as transparent, change `TRANSPARENT_COLOR` at the top of `desktop_pet.py` to match your background color.

## Controls

| Action | Key / Mouse |
|--------|-------------|
| Exit | Right-click → **Exit** |
| Exit | `Esc`, `Q`, or `q` |

## Project Structure

```
my digital pet/
├── desktop_pet.py          # Main application source
├── dist/
│   └── desktop_pet.exe     # Packaged executable
├── assets/
│   ├── moving/
│   │   └── moving.png      # Sprite sheet for pet animation
│   └── icon.png            # Application icon
├── logo.png                # README logo (add your own)
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

## Assets Credit

The pet sprite sheet (`assets/moving/moving.png`) was sourced from:  
https://pin.it/4IUFWanpn

## License

This is a personal hobby project. Feel free to modify and use for fun.
