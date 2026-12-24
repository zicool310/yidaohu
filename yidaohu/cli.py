"""Command line interface: ``yidaohu <command>`` / ``python -m yidaohu``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import ArcSpec, Storyboard
from .examples import EXAMPLES


def _load_storyboard(path: str) -> Storyboard:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return Storyboard.from_dict(data)


def _write(text: str, output: str | None) -> None:
    if output:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"已写入 {path}")
    else:
        print(text, end="" if text.endswith("\n") else "\n")


def _spec_from_args(args: argparse.Namespace) -> ArcSpec:
    return ArcSpec(width=args.width, height=args.height,
                   apex_y=args.apex, edge_y=args.edge)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="yidaohu",
        description="一道弧：AI 城市短片分镜提示词与弧线校准工具",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("example", help="导出内置示例分镜 JSON")
    p.add_argument("name", choices=sorted(EXAMPLES), help="示例名")
    p.add_argument("-o", "--output", help="输出路径（默认打印到终端）")

    p = sub.add_parser("prompts", help="把分镜 JSON 导出为逐镜提示词 Markdown")
    p.add_argument("input", help="分镜 JSON 路径")
    p.add_argument("-o", "--output", help="输出路径（默认打印到终端）")

    p = sub.add_parser("csv", help="把分镜 JSON 导出为 CSV（方便导入表格/剪辑清单）")
    p.add_argument("input", help="分镜 JSON 路径")
    p.add_argument("-o", "--output", help="输出路径（默认打印到终端）")

    p = sub.add_parser("validate", help="检查分镜：空镜、重名、三类数量是否均衡")
    p.add_argument("input", help="分镜 JSON 路径")

    for name, help_text in [
        ("guide", "生成透明校准图（弧顶线 + 标准弧），可叠到任意静帧上"),
        ("overlay", "把校准线直接画到一张静帧上"),
    ]:
        p = sub.add_parser(name, help=help_text)
        if name == "overlay":
            p.add_argument("input", help="输入图片路径")
        p.add_argument("-o", "--output", required=True, help="输出 PNG 路径")
        p.add_argument("--width", type=int, default=1920)
        p.add_argument("--height", type=int, default=1080)
        p.add_argument("--apex", type=float, default=0.50,
                       help="弧顶高度比例，默认 0.50")
        p.add_argument("--edge", type=float, default=0.72,
                       help="弧线边缘出画高度比例，默认 0.72")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "example":
        board = EXAMPLES[args.name]()
        _write(json.dumps(board.to_dict(), ensure_ascii=False, indent=2) + "\n",
               args.output)
        return 0

    if args.command in {"prompts", "csv", "validate"}:
        board = _load_storyboard(args.input)
        if args.command == "prompts":
            _write(board.render_markdown(), args.output)
        elif args.command == "csv":
            _write(board.render_csv(), args.output)
        else:
            problems = board.validate()
            counts = board.category_counts()
            print(f"{board.title}：{len(board.shots)} 镜，"
                  f"约 {board.total_duration:g} 秒，类别分布 {counts}")
            if problems:
                for problem in problems:
                    print(f"  ⚠ {problem}")
                return 1
            print("  ✓ 检查通过")
        return 0

    if args.command in {"guide", "overlay"}:
        from .overlay import draw_overlay, make_guide

        spec = _spec_from_args(args)
        if args.command == "guide":
            print(f"已写入 {make_guide(args.output, spec)}")
        else:
            print(f"已写入 {draw_overlay(args.input, args.output, spec)}")
        return 0

    return 2  # pragma: no cover - argparse enforces the choices


if __name__ == "__main__":
    sys.exit(main())
