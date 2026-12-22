import tempfile
import unittest
from pathlib import Path

from src.stats import load_history, player_trend, save_result


class TestStats(unittest.TestCase):
    def test_persistent_history_and_per_player_rates(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data" / "games"
            self.assertEqual(load_history(path), [])
            save_result(["A", "B"], "A", "PvE / Hard", path)
            save_result(["B", "C"], "C", "PvP", path)
            with path.open("a") as file:
                file.write("broken\n{}\n")
            save_result(["C", "A"], "C", "PvP", path)
            history = load_history(path)
            self.assertEqual(len(history), 3)
            self.assertEqual(history[0]["mode"], "PvE / Hard")
            self.assertEqual(player_trend(history, "A"), (1, [100, 50]))
            self.assertEqual(player_trend(history, "B"), (0, [0, 0]))
            self.assertEqual(player_trend(history, "C"), (2, [100, 100]))
