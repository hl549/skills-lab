#!/usr/bin/env python3
"""Apply an ordered, non-destructive Pillow operation pipeline to an image."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


def numbers(value: str, count: int, kind=float):
    result = [kind(item.strip()) for item in value.split(",")]
    if len(result) != count:
        raise ValueError(f"expected {count} comma-separated values")
    return result


def apply_operation(image: Image.Image, operation: str) -> Image.Image:
    name, separator, argument = operation.partition(":")
    name = name.strip().lower()
    argument = argument.strip() if separator else ""

    if name == "crop":
        box = numbers(argument, 4, int)
        return image.crop(tuple(box))
    if name == "resize":
        width, height = numbers(argument, 2, int)
        if width == 0 and height == 0:
            raise ValueError("at least one resize dimension must be non-zero")
        if width == 0:
            width = max(1, round(image.width * height / image.height))
        if height == 0:
            height = max(1, round(image.height * width / image.width))
        return image.resize((width, height), Image.Resampling.LANCZOS)
    if name == "rotate":
        return image.rotate(float(argument), expand=True, resample=Image.Resampling.BICUBIC)
    if name == "autocontrast":
        return ImageOps.autocontrast(image.convert("RGB"))
    if name == "contrast":
        return ImageEnhance.Contrast(image).enhance(float(argument))
    if name == "brightness":
        return ImageEnhance.Brightness(image).enhance(float(argument))
    if name == "sharpness":
        return ImageEnhance.Sharpness(image).enhance(float(argument))
    if name == "grayscale":
        return ImageOps.grayscale(image)
    if name == "blur":
        return image.filter(ImageFilter.GaussianBlur(float(argument)))
    if name == "redact":
        box = numbers(argument, 4, int)
        result = image.convert("RGB")
        ImageDraw.Draw(result).rectangle(tuple(box), fill="black")
        return result
    if name == "annotate":
        x_text, y_text, text = argument.split(",", 2)
        result = image.convert("RGB")
        draw = ImageDraw.Draw(result)
        font = ImageFont.load_default(size=max(14, round(min(image.size) / 35)))
        x, y = int(x_text), int(y_text)
        bbox = draw.textbbox((x, y), text, font=font, stroke_width=2)
        draw.rectangle(bbox, fill="white")
        draw.text((x, y), text, fill="black", font=font, stroke_width=1, stroke_fill="white")
        return result
    raise ValueError(f"unsupported operation: {name}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--op", action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    source = args.input.expanduser().resolve(strict=True)
    destination = args.output.expanduser().resolve()
    if source == destination:
        raise SystemExit("refusing to overwrite the source image")

    with Image.open(source) as opened:
        image = ImageOps.exif_transpose(opened).copy()
    original_size = image.size
    for operation in args.op:
        image = apply_operation(image, operation)

    destination.parent.mkdir(parents=True, exist_ok=True)
    save_options = {"quality": 95} if destination.suffix.lower() in {".jpg", ".jpeg"} else {}
    if destination.suffix.lower() in {".jpg", ".jpeg"} and image.mode not in {"RGB", "L"}:
        image = image.convert("RGB")
    image.save(destination, **save_options)
    print(json.dumps({
        "input": str(source),
        "output": str(destination),
        "original_size": original_size,
        "output_size": image.size,
        "operations": args.op,
    }))


if __name__ == "__main__":
    main()
