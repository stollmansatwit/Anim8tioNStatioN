# Anim8tioNStatioN
n8n animation creator from color bg generator repository.

## Simple Geometric Image Generator

This project now includes a Python CLI tool that generates a geometric PNG image from an input color.

### Install dependency

```bash
pip install pillow
```

### Run

```bash
python ImageGenerator.py --color "#1e90ff"
```

This creates `generated_image.png` in the project folder.

### More examples

```bash
python ImageGenerator.py --color "tomato" --width 1024 --height 1024 --output tomato_art.png
python ImageGenerator.py --color "rgb(0, 200, 140)" --seed 42 --output seeded_art.png
```
