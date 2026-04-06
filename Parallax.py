"""Create a faux-3D (2.5D) parallax animation from a single image.

Edit the constants below, then run:
	python Paralax.py
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import List

from PIL import Image, ImageChops, ImageFilter, ImageOps


# Input/output settings
INPUT_IMAGE = "generated_image.png"
OUTPUT_GIF = "generated_image_parallax.gif"

# Animation settings
FRAME_COUNT = 72
FPS = 24
LOOP = 0  # 0 means infinite loop for GIF

# Scene and camera settings
LAYER_COUNT = 6
MAX_CAMERA_SHIFT_X = 52.0
MAX_CAMERA_SHIFT_Y = 34.0
DEPTH_SMOOTHING = 5.0


def clamp01(value: float) -> float:
	return max(0.0, min(1.0, value))


def build_depth_map(image: Image.Image) -> Image.Image:
	"""Estimate a soft depth map from luminance plus center bias."""
	gray = image.convert("L")
	w, h = gray.size

	# Brighter + near center is treated as closer foreground.
	center_bias = Image.new("L", (w, h), 0)
	pixels = center_bias.load()
	cx, cy = w / 2.0, h / 2.0
	max_dist = math.sqrt(cx * cx + cy * cy)

	for y in range(h):
		for x in range(w):
			dx = x - cx
			dy = y - cy
			normalized = math.sqrt(dx * dx + dy * dy) / max_dist
			bias = int((1.0 - normalized) * 255)
			pixels[x, y] = max(0, min(255, bias))

	mixed = ImageChops.blend(gray, center_bias, alpha=0.42)
	return mixed.filter(ImageFilter.GaussianBlur(radius=DEPTH_SMOOTHING))


def make_layer_masks(depth_map: Image.Image, layer_count: int) -> List[Image.Image]:
	"""Split depth into feathered masks from background to foreground."""
	if layer_count < 2:
		raise ValueError("LAYER_COUNT must be at least 2.")

	masks: List[Image.Image] = []
	step = 255.0 / layer_count

	for i in range(layer_count):
		low = i * step
		high = (i + 1) * step

		def map_fn(v: int) -> int:
			if v <= low:
				return 0
			if v >= high:
				return 255
			ramp = (v - low) / (high - low)
			return int(ramp * 255)

		raw = depth_map.point(map_fn)
		# Convert cumulative mask into a soft band mask.
		if i == 0:
			band = raw
		else:
			prev_high = i * step

			def prev_fn(v: int) -> int:
				if v <= 0:
					return 0
				if v >= prev_high:
					return 255
				return int((v / prev_high) * 255)

			previous = depth_map.point(prev_fn)
			band = ImageChops.subtract(raw, previous)

		feather = max(1, int(DEPTH_SMOOTHING * 0.7))
		masks.append(band.filter(ImageFilter.GaussianBlur(radius=feather)))

	return masks


def build_animation_frames(source: Image.Image) -> List[Image.Image]:
	"""Generate parallax frames by shifting depth layers at different rates."""
	src = source.convert("RGBA")
	w, h = src.size

	# Scale up to avoid empty edges while layers move.
	padded = src.resize((int(w * 1.22), int(h * 1.22)), Image.Resampling.LANCZOS)
	pw, ph = padded.size

	depth_map = build_depth_map(padded)
	masks = make_layer_masks(depth_map, LAYER_COUNT)

	layers: List[Image.Image] = []
	for mask in masks:
		layer = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
		layer.paste(padded, (0, 0), mask)
		layers.append(layer)

	frames: List[Image.Image] = []

	for i in range(FRAME_COUNT):
		t = i / FRAME_COUNT
		# Figure-eight motion feels more natural than a single-axis oscillation.
		cam_x = math.sin(t * math.tau) * MAX_CAMERA_SHIFT_X
		cam_y = math.sin(t * math.tau * 2.0 + math.pi / 3.0) * MAX_CAMERA_SHIFT_Y

		frame = Image.new("RGBA", (pw, ph), (0, 0, 0, 255))

		for idx, layer in enumerate(layers):
			depth_factor = idx / (LAYER_COUNT - 1)
			# Foreground moves more than background in opposite camera direction.
			shift_scale = 0.25 + (depth_factor * 1.35)
			dx = int(round(-cam_x * shift_scale))
			dy = int(round(-cam_y * shift_scale))

			shifted = ImageChops.offset(layer, dx, dy)

			# Slight zoom gradient enhances depth illusion.
			zoom = 1.0 + (depth_factor * 0.025)
			zw, zh = int(pw * zoom), int(ph * zoom)
			zoomed = shifted.resize((zw, zh), Image.Resampling.BICUBIC)
			ox = (pw - zw) // 2
			oy = (ph - zh) // 2

			temp = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
			temp.paste(zoomed, (ox, oy), zoomed)
			frame = Image.alpha_composite(frame, temp)

		# Crop back to original size.
		left = (pw - w) // 2
		top = (ph - h) // 2
		final = frame.crop((left, top, left + w, top + h)).convert("P", palette=Image.Palette.ADAPTIVE)
		frames.append(final)

	return frames


def main() -> None:
	input_path = Path(INPUT_IMAGE)
	if not input_path.exists():
		raise FileNotFoundError(
			f"Input image not found: {input_path.resolve()}\n"
			"Generate it first with ImageGenerator.py or update INPUT_IMAGE."
		)

	image = Image.open(input_path)
	frames = build_animation_frames(image)

	duration_ms = int(1000 / FPS)
	output_path = Path(OUTPUT_GIF)
	frames[0].save(
		output_path,
		save_all=True,
		append_images=frames[1:],
		optimize=False,
		duration=duration_ms,
		loop=LOOP,
		disposal=2,
	)

	print(f"Parallax animation saved: {output_path.resolve()}")


if __name__ == "__main__":
	main()
