import json
import tempfile
import unittest
from pathlib import Path

from yidaohu import ArcSpec, Shot, Storyboard, interleave
from yidaohu.cli import main
from yidaohu.examples import shenyang


class ArcSpecTest(unittest.TestCase):
    def test_apex_and_edges(self):
        spec = ArcSpec(width=1920, height=1080, apex_y=0.50, edge_y=0.72)
        self.assertEqual(spec.apex_px, (960.0, 540.0))
        self.assertAlmostEqual(spec.y_at_x(960), 540.0, places=6)
        self.assertAlmostEqual(spec.y_at_x(0), 1080 * 0.72, places=6)
        self.assertAlmostEqual(spec.y_at_x(1920), 1080 * 0.72, places=6)

    def test_arc_is_symmetric_and_shallow(self):
        spec = ArcSpec()
        points = spec.points(65)
        for (x1, y1), (x2, y2) in zip(points, reversed(points)):
            self.assertAlmostEqual(y1, y2, places=6)
        ys = [y for _, y in points]
        self.assertEqual(min(ys), ys[len(ys) // 2])  # apex is the highest point

    def test_invalid_spec_rejected(self):
        with self.assertRaises(ValueError):
            ArcSpec(apex_y=0.72, edge_y=0.50)
        with self.assertRaises(ValueError):
            ArcSpec(width=0)


class StoryboardTest(unittest.TestCase):
    def test_shenyang_example_shape(self):
        board = shenyang()
        self.assertEqual(len(board.shots), 21)
        self.assertEqual(board.category_counts(),
                         {"landmark": 7, "culture": 7, "food": 7})
        self.assertEqual(board.validate(), [])
        self.assertAlmostEqual(board.total_duration, 21 * 1.9)

    def test_prompt_locks_the_arc(self):
        board = shenyang()
        prompt = board.shots[0].prompt(board.spec, board.style)
        self.assertIn("y=50%", prompt)
        self.assertIn("y=72%", prompt)
        self.assertIn("沈阳故宫", prompt)

    def test_round_trip_through_dict(self):
        board = shenyang()
        clone = Storyboard.from_dict(json.loads(json.dumps(board.to_dict())))
        self.assertEqual([s.title for s in clone.shots],
                         [s.title for s in board.shots])
        self.assertEqual(clone.spec, board.spec)

    def test_validate_flags_duplicates_and_imbalance(self):
        shots = [
            Shot("故宫", "landmark", "瓦面", "屋脊"),
            Shot("故宫", "landmark", "瓦面", "屋脊"),
            Shot("彩电塔", "landmark", "穹顶", "塔楼"),
            Shot("宫灯", "culture", "灯体", "屋檐"),
            Shot("鸡架", "food", "炭火", "青烟"),
        ]
        problems = Storyboard("t", "沈阳", shots).validate()
        self.assertTrue(any("重复" in p for p in problems))
        self.assertTrue(any("不均衡" in p for p in problems))

    def test_bad_category_rejected(self):
        with self.assertRaises(ValueError):
            Shot("x", "shopping", "a", "b")

    def test_interleave_rotates_categories(self):
        shots = [
            Shot("L1", "landmark", "a", "b"), Shot("L2", "landmark", "a", "b"),
            Shot("C1", "culture", "a", "b"), Shot("F1", "food", "a", "b"),
            Shot("F2", "food", "a", "b"),
        ]
        self.assertEqual([s.title for s in interleave(shots)],
                         ["L1", "C1", "F1", "L2", "F2"])


class CliTest(unittest.TestCase):
    def test_example_prompts_validate_flow(self):
        with tempfile.TemporaryDirectory() as tmp:
            board_json = str(Path(tmp) / "shenyang.json")
            prompts_md = str(Path(tmp) / "prompts.md")
            self.assertEqual(main(["example", "shenyang", "-o", board_json]), 0)
            self.assertEqual(main(["validate", board_json]), 0)
            self.assertEqual(main(["prompts", board_json, "-o", prompts_md]), 0)
            text = Path(prompts_md).read_text(encoding="utf-8")
            self.assertIn("沈阳 · 一道弧", text)
            self.assertIn("21 镜", text)
            self.assertIn("中街冰点", text)


if __name__ == "__main__":
    unittest.main()
