"""Simple geometric image generator.

Set the variables in this file, then run:
	python ImageGenerator.py
"""

import random
from pathlib import Path
from typing import Optional, Tuple

from PIL import Image, ImageColor, ImageDraw


RGB = Tuple[int, int, int]


# Edit these values instead of passing command-line arguments.
BASE_COLOR = "#1e90ff"
IMAGE_WIDTH = 800
IMAGE_HEIGHT = 800
OUTPUT_FILE = "generated_image.png"
RANDOM_SEED: Optional[int] = None


def clamp_channel(value: int) -> int:
	return max(0, min(255, value))


def parse_color(color_text: str) -> RGB:
	"""Parse a user-provided color into an RGB tuple."""
	try:
		return ImageColor.getrgb(color_text)
	except ValueError as exc:
		raise ValueError(
			"Invalid color. Use formats like '#00ff99', 'red', or 'rgb(0, 255, 153)'."
		) from exc


def shift_color(base: RGB, amount: int) -> RGB:
	"""Create lighter or darker variants from the base color."""
	return tuple(clamp_channel(channel + amount) for channel in base)  # type: ignore[return-value]


def generate_geometric_image(
	color: RGB,
	width: int,
	height: int,
	seed: Optional[int] = None,
) -> Image.Image:
	"""Generate a geometric image using a color-driven palette."""
	if seed is not None:
		random.seed(seed)

	bg_color = shift_color(color, -30)
	img = Image.new("RGB", (width, height), bg_color)
	draw = ImageDraw.Draw(img, "RGBA")

	palette = [
		(*shift_color(color, -50), 180),
		(*shift_color(color, -20), 150),
		(*shift_color(color, 20), 160),
		(*shift_color(color, 50), 140),
		(255, 255, 255, 90),
	]

	# Draw random rectangles and circles.
	shape_count = max(18, (width * height) // 25000)
	for _ in range(shape_count):
		fill = random.choice(palette)
		x1 = random.randint(0, width - 1)
		y1 = random.randint(0, height - 1)
		x2 = random.randint(x1, min(width, x1 + random.randint(width // 10, width // 2)))
		y2 = random.randint(y1, min(height, y1 + random.randint(height // 10, height // 2)))

		if random.random() < 0.5:
			draw.rectangle([x1, y1, x2, y2], fill=fill)
		else:
			draw.ellipse([x1, y1, x2, y2], fill=fill)

	# Draw random triangles for more geometric variation.
	triangle_count = max(10, shape_count // 2)
	for _ in range(triangle_count):
		fill = random.choice(palette)
		points = [
			(random.randint(0, width), random.randint(0, height)),
			(random.randint(0, width), random.randint(0, height)),
			(random.randint(0, width), random.randint(0, height)),
		]
		draw.polygon(points, fill=fill)

	return img


def main() -> None:
	if not BASE_COLOR:
		raise ValueError("BASE_COLOR is required.")

	if IMAGE_WIDTH <= 0 or IMAGE_HEIGHT <= 0:
		raise ValueError("IMAGE_WIDTH and IMAGE_HEIGHT must be positive integers.")

	try:
		rgb = parse_color(BASE_COLOR)
	except ValueError as err:
		raise ValueError(str(err)) from err

	image = generate_geometric_image(
		color=rgb,
		width=IMAGE_WIDTH,
		height=IMAGE_HEIGHT,
		seed=RANDOM_SEED,
	)

	output_path = Path(OUTPUT_FILE)
	image.save(output_path, format="PNG")
	print(f"Image generated: {output_path.resolve()}")


if __name__ == "__main__":
	main()
