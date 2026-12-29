"""Offline CLI regressions. Only the temporary directory receives test files."""
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
HITS = ASSETS / "rhongo-hits.csv"
ROAD = ASSETS / "rhongo-road.csv"
ATTACKS = ("--takes", "271", "272", "--hp", "1000", "--moves",
           "14=1", "15=1,2", "16=1,2,3", "17=1,2,3,4,5")
TRENCH = ("--gap", "floor_4", "impact", "0", "34", "--gap", "floor_142", "impact", "0", "0")


class EventChecks(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def data(self, contents):
        file = self.root / "sample.csv"
        file.write_text(contents, encoding="utf-8-sig")
        return file

    def check_cli(self, *args, error=None):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(HERE / "check_events.py"), *map(str, args)],
            capture_output=True, encoding="utf-8", cwd=self.root)
        self.assertEqual(result.returncode, 1 if error else 0, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        if error:
            self.assertIn(error, result.stderr)
        return result.stdout

    def test_two_recorded_takes(self):
        text = self.check_cli("hits", HITS, *ATTACKS)
        for take in ("271", "272"):
            self.assertIn(f"{take}: 11 hits, 881 HP", text)
        self.assertIn("gain unchecked", text)

    def test_five_hits_collapsed_to_one(self):
        rows = HITS.read_text(encoding="utf-8-sig").splitlines()
        one = "\n".join(r for r in rows if not r.startswith("271,17,") or r.startswith("271,17,1,"))
        self.check_cli("hits", self.data(one), *ATTACKS, error="271: missing 17/2")

    def test_duplicate_and_incorrect_health(self):
        text = HITS.read_text(encoding="utf-8-sig")
        row = text.splitlines()[2]
        self.check_cli("hits", self.data(text.replace(row, row + "\n" + row, 1)), *ATTACKS,
                       error="271: expected 15/2")
        self.check_cli("hits", self.data(text.replace(",975,", ",983,", 1)), *ATTACKS,
                       error="271: 15/2 HP mismatch")

    def test_between_beats_dodge_and_separate_resource_rule(self):
        text = ("take,seq,beat,server_tick,damage,remaining_hp,gain\n"
                "a,4,1,20,4,16,1\na,4,3,25,4,12,0\n")
        args = ("--takes", "a", "--hp", "20", "--moves", "4=1,3", "--max-gain", "1")
        self.check_cli("hits", self.data(text), *args)
        self.check_cli("hits", self.data(text.replace(",12,0", ",12,1")), *args, error="gain exceeded")
        self.check_cli("hits", HITS, *ATTACKS, "--max-gain", "1", error="missing columns: gain")

    def test_wrong_target_or_backward_time(self):
        text = ("take,seq,beat,server_tick,damage,remaining_hp,target\n"
                "a,4,1,20,4,16,dummy\na,4,2,25,4,12,dummy\n")
        args = ("--takes", "a", "--hp", "20", "--moves", "4=1,2")
        self.check_cli("hits", self.data(text.replace(",12,dummy", ",12,other")), *args,
                       error="target changed")
        self.check_cli("hits", self.data(text.replace(",25,", ",19,")), *args, error="time reversed")

    def test_recorded_late_and_on_time_terrain(self):
        self.check_cli("gaps", ROAD, "--takes", "R16", *TRENCH, error="floor_4 -> impact = -16")
        self.check_cli("gaps", ROAD, "--takes", "R17", *TRENCH)

    def test_voice_before_contact_and_duplicate_start(self):
        text = "take,event,tick\nr,contact,20\nr,voice,20.25\n"
        args = ("--takes", "r", "--gap", "contact", "voice", "0", "0.25")
        self.check_cli("gaps", self.data(text), *args)
        self.check_cli("gaps", self.data(text.replace("20.25", "19")), *args, error="= -1")
        self.check_cli("gaps", self.data(text + "r,voice,21\n"), *args, error="duplicate voice")
        self.check_cli("gaps", self.data(text.replace("voice", "other")), *args, error="missing voice")

    def test_instant_trench_with_same_final_size(self):
        args = ("--takes", "R17", *TRENCH, "--gap", "floor_4", "floor_58", "1", "34",
                "--gap", "floor_58", "floor_110", "1", "34")
        self.check_cli("gaps", ROAD, *args)
        rows = ROAD.read_text(encoding="utf-8-sig").splitlines()
        flat = "\n".join(r.rsplit(",", 1)[0] + ",0" if r.startswith("R17,") else r for r in rows)
        self.check_cli("gaps", self.data(flat), *args, error="floor_4 -> floor_58 = 0")

    def test_missing_take_and_invalid_measurements(self):
        self.check_cli("gaps", ROAD, "--takes", "R17", "other", *TRENCH, error="missing take")
        text = HITS.read_text(encoding="utf-8-sig")
        self.check_cli("hits", self.data(text.replace(",991,", ",NaN,")), *ATTACKS,
                       error="non-finite")
        self.check_cli("gaps", ROAD, "--takes", "R17", "--gap", "impact", "floor_4", "0", "inf",
                       error="non-finite")
        self.check_cli("gaps", self.data("take,tick,event,tick\n"), "--takes", "r", *TRENCH,
                       error="duplicate columns")

    def test_exact_decimal_boundary_and_overlapping_takes(self):
        text = "take,event,tick\na,move,0.1\nb,move,0.3\na,hit,0.3\nb,hit,0.5\n"
        self.check_cli("gaps", self.data(text), "--takes", "a", "b", "--gap", "move", "hit", "0.2", "0.2")


if __name__ == "__main__":
    unittest.main(verbosity=2)
