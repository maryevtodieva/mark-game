# Ёжик — Scratch to Python (browser-ready prototype)

This project is a Python/Pygame recreation prototype of the uploaded Scratch project, using the original extracted artwork.


## Run locally

```bash
python -m pip install pygame
python main.py
```

Press **Play** to start. Arrow keys move the girl left/right. Press **Stop** to pause. `Esc` toggles fullscreen.

## Publish to GitHub Pages with Python

GitHub Pages cannot execute Python by itself. To keep the game in Python, use [Pygbag](https://pygame-web.github.io/):

```bash
python -m pip install pygbag
pygbag main.py
```

Follow Pygbag's browser-build output and deploy its generated web build to GitHub Pages. The current files are a local Python source prototype; the browser packaging step still needs to be run and tested.
