"""Core data model for Yidaohu (一道弧).

Yidaohu helps creators plan "one arc" city films: a short sequence of
match-cut shots in which a single shallow arc stays locked to the same
horizontal line in every frame while the material under the arc changes
(landmark -> culture -> food -> ...).

The module is dependency-free. Image drawing lives in ``yidaohu.overlay``
and is the only part that needs Pillow.
"""

from __future__ import annotations

import csv
import io
import math
from dataclasses import asdict, dataclass, field
from typing import Iterable

CATEGORY_LABELS = {
    "landmark": "地标建筑",
    "culture": "传统文化",
    "food": "地域美食",
}

DEFAULT_STYLE = (
    "正面平视、严格左右对称、85mm 长焦压缩，无广角畸变、无斜角度；"
    "青蓝阴影 + 暖金高光，高饱和但克制，细腻胶片颗粒；"
    "禁止荧光色、霓虹、HDR 过锐、塑料油光、多道弧线、完整远景、"
    "微距糊满、建筑变形、拼贴"
)


@dataclass(frozen=True)
class ArcSpec:
    """Geometry of the one locked arc, expressed as frame ratios.

    ``apex_y`` is where the top of the arc sits (0 = top of frame,
    1 = bottom). ``edge_y`` is where the arc leaves the left/right edge.
    The default (apex 50%, edge 72%) is the composition used by the
    Shenyang example shipped with this project.
    """

    width: int = 1920
    height: int = 1080
    apex_y: float = 0.50
    edge_y: float = 0.72

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("width and height must be positive")
        if not 0 < self.apex_y < self.edge_y < 1:
            raise ValueError("require 0 < apex_y < edge_y < 1")

    @property
    def apex_px(self) -> tuple[float, float]:
        return (self.width / 2, self.height * self.apex_y)

    @property
    def radius_px(self) -> float:
        """Radius of the circle through the apex and both edge points."""
        half_w = self.width / 2
        drop = (self.edge_y - self.apex_y) * self.height
        return (half_w**2 + drop**2) / (2 * drop)

    @property
    def center_px(self) -> tuple[float, float]:
        apex_x, apex_y_px = self.apex_px
        return (apex_x, apex_y_px + self.radius_px)

    def y_at_x(self, x_px: float) -> float:
        """Y coordinate (px) of the arc at a given x position (px)."""
        cx, cy = self.center_px
        dx = x_px - cx
        inside = self.radius_px**2 - dx**2
        if inside < 0:
            raise ValueError("x is outside the arc's circle")
        return cy - math.sqrt(inside)

    def points(self, count: int = 129) -> list[tuple[float, float]]:
        """Sample ``count`` (x, y) points along the arc, edge to edge."""
        if count < 2:
            raise ValueError("count must be at least 2")
        return [
            (x, self.y_at_x(x))
            for x in (self.width * i / (count - 1) for i in range(count))
        ]

    def describe(self) -> str:
        return (
            f"全画面只有一道浅凸圆弧：弧顶锁死在画面正中央 "
            f"x=50%、y={self.apex_y:.0%} 这条水平线上，"
            f"弧线在左右边缘 y={self.edge_y:.0%} 处出画，"
            f"弧面横贯全宽、占下半部约 {1 - self.apex_y:.0%}，"
            "弧线以下整块实心填满到画面下缘，绝不露出天空、地面、桌面；"
            f"弧上约 {self.apex_y:.0%} 是天空/光斑留白，"
            "弧顶后只小比例探出一个元素，占高 10%–18%。"
            "所有镜头的弧顶都在同一条水平线上，切镜时弧顶不动、只换材质。"
        )


@dataclass
class Shot:
    title: str
    category: str
    arc_surface: str
    peek: str
    title_en: str = ""
    duration: float = 1.9
    notes: str = ""

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("shot title must not be empty")
        if self.category not in CATEGORY_LABELS:
            allowed = ", ".join(sorted(CATEGORY_LABELS))
            raise ValueError(f"category must be one of: {allowed}")
        if self.duration <= 0:
            raise ValueError("shot duration must be positive")

    @property
    def category_label(self) -> str:
        return CATEGORY_LABELS[self.category]

    def prompt(self, spec: ArcSpec, style: str = DEFAULT_STYLE) -> str:
        title_line = f"顶部中央小号白色衬线中文标题「{self.title}」"
        if self.title_en:
            title_line += f"，下方更小全大写英文「{self.title_en}」"
        title_line += "。"
        return (
            f"横版 16:9 城市宣传片静帧，{spec.width}×{spec.height}。"
            f"{spec.describe()}"
            f"本镜弧面材质：{self.arc_surface}，实心填满弧线以下；"
            f"弧顶后小比例探出：{self.peek}。"
            f"色调与质感：{style}。{title_line}"
        )


@dataclass
class Storyboard:
    title: str
    city: str
    shots: list[Shot] = field(default_factory=list)
    spec: ArcSpec = field(default_factory=ArcSpec)
    style: str = DEFAULT_STYLE

    @property
    def total_duration(self) -> float:
        return round(sum(shot.duration for shot in self.shots), 2)

    def category_counts(self) -> dict[str, int]:
        counts = {key: 0 for key in CATEGORY_LABELS}
        for shot in self.shots:
            counts[shot.category] += 1
        return counts

    def validate(self) -> list[str]:
        """Return human-readable problems; an empty list means OK."""
        problems: list[str] = []
        if not self.shots:
            problems.append("分镜为空：至少需要 1 个镜头")
        titles = [shot.title for shot in self.shots]
        duplicates = sorted({t for t in titles if titles.count(t) > 1})
        if duplicates:
            problems.append("镜头标题重复：" + "、".join(duplicates))
        counts = self.category_counts()
        present = [n for n in counts.values() if n]
        if len(present) == len(counts) and max(present) - min(present) > 1:
            detail = "，".join(
                f"{CATEGORY_LABELS[k]} {v} 镜" for k, v in counts.items()
            )
            problems.append(f"三类镜头数量不均衡（{detail}），轮换节奏会偏")
        return problems

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "city": self.city,
            "spec": asdict(self.spec),
            "style": self.style,
            "shots": [asdict(shot) for shot in self.shots],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Storyboard":
        spec = ArcSpec(**data.get("spec", {}))
        shots = [Shot(**shot) for shot in data.get("shots", [])]
        return cls(
            title=data["title"],
            city=data["city"],
            shots=shots,
            spec=spec,
            style=data.get("style", DEFAULT_STYLE),
        )

    def render_markdown(self) -> str:
        counts = self.category_counts()
        count_line = " · ".join(
            f"{CATEGORY_LABELS[k]} {v} 镜" for k, v in counts.items() if v
        )
        lines = [
            f"# {self.title}",
            "",
            f"- 城市：{self.city}",
            f"- 画幅：{self.spec.width}×{self.spec.height}"
            f"（弧顶 y={self.spec.apex_y:.0%}，边缘 y={self.spec.edge_y:.0%} 出画）",
            f"- 镜头：{len(self.shots)} 镜（{count_line}）",
            f"- 总时长：约 {self.total_duration:g} 秒（匹配硬切，弧顶不动、只换材质）",
            "",
            "## 通用前缀（每镜提示词已包含，可整段复制）",
            "",
            f"> 横版 16:9 城市宣传片静帧，{self.spec.width}×{self.spec.height}。"
            f"{self.spec.describe()}色调与质感：{self.style}。",
            "",
            "## 逐镜提示词",
            "",
        ]
        for index, shot in enumerate(self.shots, start=1):
            lines += [
                f"### {index:02d} {shot.title}"
                + (f" / {shot.title_en}" if shot.title_en else ""),
                "",
                f"- 类别：{shot.category_label}｜时长：{shot.duration:g} 秒",
                f"- 弧面：{shot.arc_surface}｜弧后探出：{shot.peek}",
            ]
            if shot.notes:
                lines.append(f"- 备注：{shot.notes}")
            lines += ["", "```text", shot.prompt(self.spec, self.style), "```", ""]
        return "\n".join(lines).rstrip() + "\n"

    def render_csv(self) -> str:
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(
            ["index", "title", "title_en", "category", "duration_s",
             "arc_surface", "peek", "prompt"]
        )
        for index, shot in enumerate(self.shots, start=1):
            writer.writerow(
                [index, shot.title, shot.title_en, shot.category,
                 shot.duration, shot.arc_surface, shot.peek,
                 shot.prompt(self.spec, self.style)]
            )
        return buffer.getvalue()


def interleave(shots: Iterable[Shot]) -> list[Shot]:
    """Round-robin shots by category (landmark -> culture -> food -> ...).

    Keeps the match-cut rhythm varied instead of showing all landmarks
    first. Relative order inside each category is preserved.
    """
    buckets: dict[str, list[Shot]] = {key: [] for key in CATEGORY_LABELS}
    for shot in shots:
        buckets[shot.category].append(shot)
    ordered: list[Shot] = []
    while any(buckets.values()):
        for key in CATEGORY_LABELS:
            if buckets[key]:
                ordered.append(buckets[key].pop(0))
    return ordered
