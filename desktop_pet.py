"""Desktop pet - a pet that wanders freely on the screen.

Controls:
- Borderless window, always-on-top, transparent background.
- Pet moves automatically, flips direction when hitting screen edges.
- Animation cycles through frames from a sprite sheet.
- Exit: right-click menu "Exit" or press Esc / Q.

Run: python desktop_pet.py
"""

import os
import sys
import tkinter as tk
from PIL import Image, ImageTk

# ---- Configuration ----
if getattr(sys, 'frozen', False):
    # Running from .exe created by PyInstaller (onefile): data is extracted to sys._MEIPASS
    ASSET_PATH = os.path.join(sys._MEIPASS, 'assets/moving/moving.png')
else:
    # Running normally from .py file
    ASSET_PATH = r'assets\moving\moving.png'    # path to sprite sheet

# IMPORTANT: Set NUM_FRAMES to the exact number of frames on your sprite sheet.
# Count how many individual images are arranged horizontally in the PNG file,
# then set this value to match. If the sprite sheet has 9 frames, use 9.
# If you change the sprite sheet image, update this number accordingly.
NUM_FRAMES = 9                             # number of frames horizontally on the sprite sheet
FRAME_DURATION = 20                         # delay between animation frames (ms)
MOVEMENT_INTERVAL = 50                      # delay between position updates (ms)
SPEED = 2                                   # movement speed (pixels / step)
TRANSPARENT_COLOR = "#5C5C5C"                # window transparent color (not present in sprite)


class DesktopPet:
    def __init__(self, root):
        self.root = root
        self.screen_w = root.winfo_screenwidth()
        self.screen_h = root.winfo_screenheight()

        # --- Load sprite sheet, cut frames, normalize weight (bbox) to center ---
        sheet = Image.open(ASSET_PATH).convert('RGBA')
        self.sheet_w, self.sheet_h = sheet.size
        self.frame_w = self.sheet_w / NUM_FRAMES
        self.frame_h = float(self.sheet_h)

        # Cut each frame from the sprite sheet
        raw_frames = []
        for i in range(NUM_FRAMES):
            left = int(round(i * self.frame_w))
            right = int(round((i + 1) * self.frame_w))
            if i == NUM_FRAMES - 1:
                right = self.sheet_w
            raw_frames.append(sheet.crop((left, 0, right, self.sheet_h)))

        # Find bounding box (non-transparent region, alpha > 0) of each frame
        bboxes = []
        for f in raw_frames:
            bbox = f.getbbox()
            bboxes.append(bbox if bbox is not None else (0, 0, f.width, f.height))

        # Normalized image size = max width/height among all bounding boxes
        self.norm_w = max((b[2] - b[0]) for b in bboxes)
        self.norm_h = max((b[3] - b[1]) for b in bboxes)
        self.norm_w = max(self.norm_w, 1)
        self.norm_h = max(self.norm_h, 1)

        # Paste each frame into a normalized image so the bounding box center
        # is exactly at the center of the normalized image
        self.frames = []      # PhotoImage facing right
        self.frames_flip = [] # PhotoImage facing left (mirrored)
        for f, bbox in zip(raw_frames, bboxes):
            l, t, r, b = bbox
            content = f.crop((l, t, r, b))            # crop away surrounding transparency
            cw, ch = content.size
            norm = Image.new('RGBA', (self.norm_w, self.norm_h), (0, 0, 0, 0))
            ox = (self.norm_w - cw) // 2
            oy = (self.norm_h - ch) // 2
            norm.paste(content, (ox, oy), content)    # keep transparency when pasting
            self.frames.append(ImageTk.PhotoImage(norm))
            self.frames_flip.append(ImageTk.PhotoImage(norm.transpose(Image.FLIP_LEFT_RIGHT)))

        # --- Window: borderless, always-on-top, transparent background ---
        root.overrideredirect(True)          # remove window frame (no system X button)
        root.attributes('-topmost', True)    # always on top
        root.attributes('-transparentcolor', TRANSPARENT_COLOR)
        root.configure(bg=TRANSPARENT_COLOR)
        root.resizable(False, False)

        int_w = int(self.norm_w)
        int_h = int(self.norm_h)
        root.geometry(f'{int_w}x{int_h}+100+100')

        self.canvas = tk.Canvas(
            root, width=int_w, height=int_h,
            bg=TRANSPARENT_COLOR, highlightthickness=0
        )
        self.canvas.pack()
        # Keep image reference to avoid garbage collection
        # Display image at canvas center (anchor='center' at window/canvas coordinates)
        # so the pet stays fixed in the middle of the frame and does not drift left/right.
        self.image_id = self.canvas.create_image(
            int_w / 2, int_h / 2, anchor='center', image=self.frames[0]
        )
        self.canvas.image = self.frames[0]

        # --- Movement state ---
        self.x = 100.0
        self.y = 100.0
        self.dx = float(SPEED)
        self.dy = float(SPEED)
        self.facing_right = True
        self.frame_idx = 0

        # --- Exit shortcuts ---
        root.bind('<Escape>', lambda e: self.close())
        root.bind('<q>', lambda e: self.close())
        root.bind('<Q>', lambda e: self.close())

        # --- Right-click menu: Exit ---
        self.context_menu = tk.Menu(root, tearoff=0)
        self.context_menu.add_command(label='Exit', command=self.close)

        def show_context_menu(event):
            self.context_menu.tk_popup(event.x_root, event.y_root)
            self.context_menu.grab_release()

        root.bind('<Button-3>', show_context_menu)

        self._after_id = None
        self.animate()

    def animate(self):
        """Loop: update animation frame, move, check edge collisions."""
        # Select frame array based on movement direction
        frames = self.frames if self.facing_right else self.frames_flip
        img = frames[self.frame_idx]
        self.canvas.itemconfig(self.image_id, image=img)
        self.canvas.image = img  # keep reference
        self.frame_idx = (self.frame_idx + 1) % NUM_FRAMES

        # Move at speed
        self.x += self.dx
        self.y += self.dy

        int_w = int(self.norm_w)
        int_h = int(self.norm_h)

        # Collide with left / right edges
        if self.x <= 0:
            self.x = 0.0
            self.dx = -self.dx
            self.facing_right = True
        elif self.x + int_w >= self.screen_w:
            self.x = float(self.screen_w - int_w)
            self.dx = -self.dx
            self.facing_right = False

        # Collide with top / bottom edges
        if self.y <= 0:
            self.y = 0.0
            self.dy = -self.dy
        elif self.y + int_h >= self.screen_h:
            self.y = float(self.screen_h - int_h)
            self.dy = -self.dy

        self.root.geometry(f'{int_w}x{int_h}+{int(self.x)}+{int(self.y)}')

        self._after_id = self.root.after(MOVEMENT_INTERVAL, self.animate)

    def close(self):
        """Stop animation and close the process."""
        if self._after_id is not None:
            self.root.after_cancel(self._after_id)
        self.root.destroy()


def main():
    root = tk.Tk()
    DesktopPet(root)
    root.mainloop()


if __name__ == '__main__':
    main()
