"""Calibration overlays: draw the locked arc on top of a still frame.

This is the only module that needs Pillow (``pip install yidaohu[image]``
or ``pip install Pillow``). Everything else in the package is stdlib-only.
"""

from __future__ import annotations

from pathlib import Path

from .core import ArcSpec

APEX_COLOR = (255, 64, 64, 255)    # red: the locked apex line
ARC_COLOR = (255, 200, 40, 255)    # yellow: the standard arc
CENTER_COLOR = (80, 200, 255, 255)  # blue: frame centre line


def _require_pillow():
    try:
        from PIL import Image, ImageDraw
    except ImportError as exc:  # pragma: no cover - exercised by users
        raise RuntimeError(
            "overlay/guide 需要 Pillow：pip install Pillow"
        ) from exc
    return Image, ImageDraw


def _draw_guides(draw, spec: ArcSpec, line_width: int) -> None:
    apex_y_px = spec.height * spec.apex_y
    draw.line([(0, apex_y_px), (spec.width, apex_y_px)],
              fill=APEX_COLOR, width=line_width)
    draw.line([(spec.width / 2, 0), (spec.width / 2, spec.height)],
              fill=CENTER_COLOR, width=max(1, line_width // 2))
    draw.line(spec.points(), fill=ARC_COLOR, width=line_width)
    r = max(6, line_width * 3)
    cx, cy = spec.apex_px
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=APEX_COLOR,
                 width=line_width)


def make_guide(output: str | Path, spec: ArcSpec | None = None) -> Path:
    """Write a transparent PNG guide (apex line + standard arc)."""
    Image, ImageDraw = _require_pillow()
    spec = spec or ArcSpec()
    image = Image.new("RGBA", (spec.width, spec.height), (0, 0, 0, 0))
    _draw_guides(ImageDraw.Draw(image), spec,
                 line_width=max(2, spec.width // 640))
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output)
    return output


def draw_overlay(input_path: str | Path, output: str | Path,
                 spec: ArcSpec | None = None) -> Path:
    """Draw the calibration guides over an existing still frame.

    The guide geometry follows the image's own size; ``spec`` only
    supplies the apex/edge ratios.
    """
    Image, ImageDraw = _require_pillow()
    base = Image.open(input_path).convert("RGBA")
    ratios = spec or ArcSpec()
    fitted = ArcSpec(width=base.width, height=base.height,
                     apex_y=ratios.apex_y, edge_y=ratios.edge_y)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    _draw_guides(ImageDraw.Draw(layer), fitted,
                 line_width=max(2, base.width // 640))
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    Image.alpha_composite(base, layer).convert("RGB").save(output)
    return output
