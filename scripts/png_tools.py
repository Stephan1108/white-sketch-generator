#!/usr/bin/env python3
"""Fit, validate, and locally edit static PNG assets."""

import argparse
from fractions import Fraction
from math import isqrt
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile

try:
    from PIL import Image, ImageChops
except ImportError:
    Image = ImageChops = None


MAX_SIDE = 16_384
MAX_PIXELS = 40_000_000


def parse_size(value):
    match = re.fullmatch(r"\s*([0-9]{1,8})\s*[xX×]\s*([0-9]{1,8})\s*", value)
    if not match or min(map(int, match.groups())) == 0:
        raise argparse.ArgumentTypeError("use positive pixel dimensions such as 1800x1000")
    return tuple(map(int, match.groups()))


def parse_ratio(value):
    term = r"[0-9]{1,8}(?:\.[0-9]{1,8})?"
    match = re.fullmatch(rf"\s*({term})\s*[:：]\s*({term})\s*", value)
    if not match:
        raise argparse.ArgumentTypeError("use a positive ratio such as 7:5 or 1.85:1")
    width, height = map(Fraction, match.groups())
    if min(width, height) == 0:
        raise argparse.ArgumentTypeError("both ratio terms must be positive")
    ratio = width / height
    return ratio.numerator, ratio.denominator


def parse_coordinates(value, count, example):
    parts = value.split(",")
    if len(parts) != count or any(not re.fullmatch(r"\s*[0-9]{1,8}\s*", part) for part in parts):
        raise argparse.ArgumentTypeError(f"use zero-based integer coordinates like {example}")
    return tuple(map(int, parts))


def parse_point(value):
    return parse_coordinates(value, 2, "12,34")


def parse_region(value):
    return parse_coordinates(value, 4, "10,20,30,40")


def add_canvas_options(parser, required=False):
    canvas = parser.add_mutually_exclusive_group(required=required)
    canvas.add_argument("--ratio", type=parse_ratio, metavar="W:H")
    canvas.add_argument("--size", type=parse_size, metavar="WIDTHxHEIGHT")


def validate_canvas(size):
    width, height = size
    if max(size) > MAX_SIDE or width * height > MAX_PIXELS:
        raise ValueError(
            f"canvas {width}x{height} exceeds the limit of {MAX_SIDE:,} px per side or "
            f"{MAX_PIXELS:,} total pixels"
        )


def open_png(path):
    with path.open("rb") as file:
        with Image.open(file, formats=("PNG",)) as source:
            validate_canvas(source.size)
            if source.is_animated:
                raise ValueError(f"expected a static PNG: {path}")
            source.verify()

        file.seek(0)
        with Image.open(file, formats=("PNG",)) as source:
            source_mode = source.mode
            has_alpha = "A" in source.getbands() or "transparency" in source.info
            return source.convert("RGBA"), source_mode, has_alpha


def rgb_profile(image):
    profile = image.info.get("icc_profile")
    # The ICC header gives the profile signature and data color space.
    if profile and len(profile) >= 128 and profile[36:40] == b"acsp" and profile[16:20] == b"RGB ":
        return profile
    return None


def save_png(image, path, icc_profile):
    if os.path.lexists(path):
        raise FileExistsError(f"output already exists: {path}")

    # Publish the complete file atomically without overwriting any existing path.
    temporary_path = None
    try:
        with NamedTemporaryFile(mode="wb", dir=path.parent, delete=False) as temporary:
            temporary_path = Path(temporary.name)
            image.save(temporary, format="PNG", icc_profile=icc_profile)
        os.link(temporary_path, path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink()


def ceil_div(numerator, denominator):
    return (numerator + denominator - 1) // denominator


def ratio_canvas(source_size, ratio):
    width, height = source_size
    ratio_width, ratio_height = ratio
    min_scale = max(ceil_div(width, ratio_width), ceil_div(height, ratio_height))

    # Start with the largest scale admitted by the side and area limits.
    max_scale = min(
        MAX_SIDE // max(ratio),
        isqrt(MAX_PIXELS // (ratio_width * ratio_height)),
    )
    if max_scale == 0:
        raise ValueError(
            f"exact ratio {ratio_width}:{ratio_height} needs an oversized canvas, "
            "use --size or a simpler ratio"
        )
    scale = min(min_scale, max_scale)
    return ratio_width * scale, ratio_height * scale


def contained_size(source_size, canvas_size):
    width, height = source_size
    canvas_width, canvas_height = canvas_size
    if width <= canvas_width and height <= canvas_height:
        return source_size
    if width * canvas_height >= height * canvas_width:
        return canvas_width, max(1, (height * canvas_width + width // 2) // width)
    return max(1, (width * canvas_height + height // 2) // height), canvas_height


def fit(args):
    image, _, _ = open_png(args.input)
    icc_profile = rgb_profile(image)
    canvas_size = args.size or ratio_canvas(image.size, args.ratio)
    validate_canvas(canvas_size)
    scaled_size = contained_size(image.size, canvas_size)
    if scaled_size != image.size:
        image = image.resize(scaled_size, Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", canvas_size)
    left = (canvas.width - image.width) // 2
    top = (canvas.height - image.height) // 2
    canvas.paste(image, (left, top))
    save_png(canvas, args.output, icc_profile)
    print(f"Saved {args.output} at {canvas.width}x{canvas.height}. Content: {image.width}x{image.height}.")
    return 0


def check(args):
    image, source_mode, has_alpha = open_png(args.input)
    alpha = image.getchannel("A")
    histogram = alpha.histogram()
    visible_bounds = alpha.getbbox()
    failures = []
    if not has_alpha:
        failures.append("PNG does not store transparency")
    if histogram[0] == 0:
        failures.append("no fully transparent pixels")
    if visible_bounds is None:
        failures.append("no visible content")
    if args.size is not None and image.size != args.size:
        failures.append(f"expected pixel dimensions {args.size[0]}x{args.size[1]}")
    if args.ratio is not None and image.width * args.ratio[1] != image.height * args.ratio[0]:
        failures.append(f"expected exact aspect ratio {args.ratio[0]}:{args.ratio[1]}")
    for x, y in args.transparent_point:
        if not (x < image.width and y < image.height):
            raise ValueError(f"transparent point {x},{y} is outside the canvas")
        opacity = alpha.getpixel((x, y))
        if opacity != 0:
            failures.append(f"point {x},{y} has alpha {opacity}; expected 0")

    verdict = "FAIL" if failures else "PASS"
    print(f"PNG check: {verdict}")
    print(f"Canvas: {image.width}x{image.height}. Mode: {source_mode}. Stored transparency: {has_alpha}.")
    print(f"Alpha pixels: {histogram[0]} transparent, {sum(histogram[1:255])} partial, {histogram[255]} opaque.")
    print(f"Visible bounds: {visible_bounds}. Transparent sample points checked: {len(args.transparent_point)}.")
    for failure in failures:
        print(f"- {failure}")
    return int(bool(failures))


def open_edit_pair(original_path, edited_path, region):
    original, _, _ = open_png(original_path)
    edited, _, _ = open_png(edited_path)
    if original.size != edited.size:
        raise ValueError(f"PNG canvases must match: {original.size} and {edited.size}")
    left, top, right, bottom = region
    if not (left < right <= original.width and top < bottom <= original.height):
        raise ValueError("region must have positive area and fit inside both PNG canvases")
    return original, edited


def normalize_hidden_rgb(image):
    hidden = image.getchannel("A").point([255] + [0] * 255)
    image.paste((0, 0, 0, 0), mask=hidden)


def changed_pixels(original, edited, box):
    before = original.crop(box)
    after = edited.crop(box)
    normalize_hidden_rgb(before)
    normalize_hidden_rgb(after)
    red, green, blue, alpha = ImageChops.difference(before, after).split()
    changed = ImageChops.lighter(ImageChops.lighter(red, green), ImageChops.lighter(blue, alpha))
    return changed.width * changed.height - changed.histogram()[0]


def compare(args):
    original, edited = open_edit_pair(args.original, args.edited, args.region)
    left, top, right, bottom = args.region
    width, height = original.size
    outside = (
        (0, 0, width, top),
        (0, bottom, width, height),
        (0, top, left, bottom),
        (right, top, width, bottom),
    )
    changed = 0
    for x0, y0, x1, y1 in outside:
        if x0 == x1:
            continue
        # Limit allocations even when the PNG spans millions of pixels.
        for row in range(y0, y1, 128):
            changed += changed_pixels(original, edited, (x0, row, x1, min(row + 128, y1)))
    print(f"Changed pixels outside region: {changed}")
    return int(changed != 0)


def patch(args):
    original, candidate = open_edit_pair(args.original, args.candidate, args.region)
    original.paste(candidate.crop(args.region), args.region[:2])
    save_png(original, args.output, rgb_profile(original))
    print(f"Saved {args.output}. Replaced rectangle {args.region}.")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    fit_parser = commands.add_parser("fit", help="fit proportionally without cropping or enlarging")
    fit_parser.add_argument("input", type=Path)
    fit_parser.add_argument("output", type=Path)
    add_canvas_options(fit_parser, required=True)
    fit_parser.set_defaults(run=fit)

    check_parser = commands.add_parser("check", help="check PNG transparency and optional canvas requirements")
    check_parser.add_argument("input", type=Path)
    add_canvas_options(check_parser)
    check_parser.add_argument("--transparent-point", type=parse_point, action="append", default=[], metavar="X,Y")
    check_parser.set_defaults(run=check)

    compare_parser = commands.add_parser("compare", help="count pixel differences outside a rectangle")
    compare_parser.add_argument("original", type=Path)
    compare_parser.add_argument("edited", type=Path)
    compare_parser.set_defaults(run=compare)

    patch_parser = commands.add_parser("patch", help="copy a rectangle from a same-size candidate onto the original")
    patch_parser.add_argument("original", type=Path)
    patch_parser.add_argument("candidate", type=Path)
    patch_parser.add_argument("output", type=Path)
    patch_parser.set_defaults(run=patch)

    for command in (compare_parser, patch_parser):
        command.add_argument(
            "--region", required=True, type=parse_region, metavar="LEFT,TOP,RIGHT,BOTTOM",
            help="zero-based rectangle, with right and bottom edges excluded",
        )

    return parser


def main():
    args = build_parser().parse_args()
    if Image is None or not hasattr(Image, "Resampling"):
        print("Error: Pillow 9.1 or newer is required. Use a Python environment with Pillow installed.", file=sys.stderr)
        return 2
    try:
        return args.run(args)
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
