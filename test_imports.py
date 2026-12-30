from pathlib import Path
import json
import unittest
from unittest.mock import patch
from zipfile import ZipFile
import import_workflow as imp
from build_imports import ROOT
from test_pilot import Fake, IDS
import pilot
from profiles import instructions, RULES


class ImportTests(unittest.TestCase):
    def test_archives(self):
        for team, people in imp.TEAMS.items():
            with ZipFile(ROOT / (team + ".squad")) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(len(z.namelist()), len(people) + 1)
                for path in z.namelist():
                    self.assertEqual(z.read(path), (ROOT / path).read_bytes())
                md = z.read(team.lower() + "/SQUAD.md").decode()
                self.assertEqual(md.count("leader: true"), 1)
                self.assertEqual(md.split("---\n")[2].strip(), RULES[team])
                for n in people:
                    path = f"agents/{n.lower()}.md"
                    self.assertIn("./" + path, md)
                    self.assertEqual(
                        z.read(team.lower() + "/" + path)
                        .decode()
                        .split("---\n")[2]
                        .strip(),
                        instructions(n),
                    )

    def test_workflow(self):
        db = Fake()

        def roster(kind, action, *args):
            if kind == "squad" and action == "get":
                return dict(
                    leader_id=next(iter(imp.TEAMS[args[0]])), handoff_mode="leader"
                )
            if kind == "squad" and action == "member":
                return [
                    dict(member_type="agent", member_id=n) for n in imp.TEAMS[args[1]]
                ]
            return db(kind, action, *args)

        with patch.object(imp, "cli", roster), patch.object(pilot, "cli", roster):
            ids = imp.resolve()
            pilot.setup(ids, None, workflow_only=True)
            self.assertFalse(db.ops)
            pilot.setup(ids, None, True, workflow_only=True)
            pilot.setup(ids, None, True, workflow_only=True)
            self.assertEqual(len(db.ops), 16)
            self.assertFalse(db.rows["project"])
            self.assertEqual(len(db.rows["workflow"][0]["steps"]), 19)
        portable = json.loads((ROOT / "Pantheon.steps.json").read_text(encoding="utf8"))
        self.assertEqual(len(portable), 19)
        self.assertEqual(sum("new_status" in s for s in portable), 15)
        self.assertEqual(sum("handler" in s for s in portable), 3)


if __name__ == "__main__":
    unittest.main()
