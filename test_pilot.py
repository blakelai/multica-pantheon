import copy
from pathlib import Path
import unittest
from unittest.mock import patch
import json
import pilot as p

EMAIL = "pm@example.test"
IDS = {n: n for team in p.v1.TEAMS.values() for n in team}
IDS.update(PM="PM", Superbrain="Superbrain", Olympus="Olympus")


class Fake:
    def __init__(self):
        self.rows = {"issue-status": [], "workflow": [], "project": []}
        self.issues = {}
        self.logs = {}
        self.ops = []
        self.runtime = "online"

    def log(self, k, n, t):
        data = self.logs.setdefault(k, [])
        data.append(
            dict(
                author_id=n,
                author_type="member" if n == "PM" else "agent",
                content=t,
                created_at=len(data),
                id=str(len(data)),
            )
        )

    def __call__(self, kind, action, *a):
        def val(flag):
            return a[a.index("--" + flag) + 1]

        if kind == "runtime":
            return [dict(id="rt", status=self.runtime)]
        if kind == "workspace":
            return [dict(email=EMAIL, user_id="PM")]
        if kind in ("agent", "squad"):
            return [
                dict(
                    name=n,
                    id=n,
                    owner_id="PM",
                    permission_mode="private",
                    max_concurrent_tasks=1,
                )
                for n in IDS
            ]
        if kind != "issue":
            rows = self.rows[kind]
            if action == "list":
                return copy.deepcopy(rows)
            if action == "get":
                return copy.deepcopy(rows[0])
            self.ops.append((kind, action))
            if kind == "issue-status":
                row = dict(name=val("name"), key=val("key"), category=val("category"))
            if kind == "workflow":
                row = dict(
                    name=val("name"),
                    id="wf",
                    steps=json.loads(Path(val("steps-file")).read_text()),
                )
            if kind == "project":
                row = dict(
                    title=val("title"),
                    id="pr",
                    visibility=val("visibility"),
                    workflow_id=val("workflow"),
                    lead_id="PM",
                    lead_type="member",
                )
            rows.append(row)
            return row
        if action == "list":
            return dict(issues=copy.deepcopy(list(self.issues.values())))
        if action == "get":
            return self.issues[a[0]].copy()
        if action == "comment" and a[0] == "list":
            return self.logs.get(a[1], [])
        self.ops.append((action, *a))
        if action == "create":
            k = next(k for k in p.LABELS if p.title(k) == val("title"))
            assert k not in self.issues
            if k == "BE":
                assert val("blocked-by") == "DEC"
            self.issues[k] = dict(
                id=k,
                status=val("status"),
                project_id=val("project"),
                title=val("title"),
                parent_issue_id=None if k == "F" else val("parent"),
            )
            return self.issues[k].copy()
        if action == "comment":
            self.log(a[1], "PM", val("content"))
        elif action == "status":
            self.issues[a[0]]["status"] = a[1]
        else:
            raise AssertionError(action)


class PilotTests(unittest.TestCase):
    def setUp(self):
        self.db = Fake()
        patcher = patch.object(p, "cli", self.db)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.sync = p.Pilot("pr", IDS, True).sync
        self.log = self.db.log
        self.rows = self.db.issues

    def test_setup(self):
        p.setup(IDS, EMAIL)
        self.assertFalse(self.db.ops)
        p.setup(IDS, EMAIL, True)
        count = len(self.db.ops)
        p.setup(IDS, EMAIL, True)
        self.assertEqual(count, len(self.db.ops))
        self.db.rows["workflow"][0]["steps"][2]["handler"]["id"] = "other"
        with self.assertRaises(ValueError):
            p.setup(IDS, EMAIL, True)

    def test_check(self):
        with patch.object(p.v1, "run", return_value=0):
            self.assertEqual(p.preflight("rt", EMAIL), IDS)
            self.db.runtime = "offline"
            with self.assertRaises(ValueError):
                p.preflight("rt", EMAIL)

    def start(self):
        self.assertEqual(self.sync(), "INTAKE")
        self.rows["F"]["status"] = "pt_scope"
        self.log("F", "Zeus", "PT SCOPE v1")
        self.assertEqual(self.sync(), "SCOPE_REQUIRED")
        self.log("F", "PM", "PT SCOPE v1")
        self.assertEqual(self.sync(), "DEBATING")
        self.assertEqual(
            [self.rows[k]["status"] for k in ("FE", "BE", "QA")],
            ["pt_front", "backlog", "pt_cases"],
        )

    def test_cancel(self):
        self.start()
        self.rows["QA"]["status"] = "cancelled"
        with self.assertRaises(ValueError):
            self.sync()

    def test_partial(self):
        self.start()
        self.rows["F"]["status"] = "pt_scope"
        del self.rows["BE"]
        self.sync()
        self.assertEqual(len(self.rows), 5)

    def test_resume(self):
        self.start()
        self.rows["DEC"]["status"] = "pt_gate"
        for n in p.VOTERS[:2]:
            self.log("DEC", n, "PT VOTE v1 ALLOW OK")
        self.assertEqual(self.sync(), "PENDING")
        self.log("DEC", "PM", "PT APPROVE v1 ALLOW")
        self.log("DEC", "Athena", "PT VOTE v1 UNIQUE OK")
        self.log("DEC", "Zeus", "PT CHECK v1 ALLOW")
        self.assertEqual(self.sync(), "HUMAN_GATE")
        self.log("DEC", "PM", "PT APPROVE v1 ALLOW")
        self.assertEqual(self.sync(), "RECORDED")
        self.assertEqual(self.sync(), "RESUMED")
        self.assertEqual(self.sync(), "WAITING")
        self.assertEqual(self.db.ops.count(("status", "BE", "pt_back")), 1)
        for k in p.START:
            self.rows[k]["status"] = "done"
        self.assertEqual(self.sync(), "MISSING_CASES")
        self.log("QA", "Asclepius", "PT CASES v1")
        self.log("FE", "Apollo", "PT BUILD r1")
        self.log("FE", "Themis", "PT REJECT r1")
        for k, n in p.OWNERS.items():
            self.log(k, n, "PT BUILD r2")
            self.log(k, "Themis", "PT REVIEW r2")
            self.log(k, "Cerberus", "PT SECURITY r2")
            self.log(k, "Asclepius", "PT QA r1")
        self.assertEqual(self.sync(), "STALE_OR_MISSING_FE")
        for k in p.OWNERS:
            self.log(k, "Asclepius", "PT QA r2")
        self.assertEqual(self.sync(), "INTEGRATING")
        self.assertEqual(self.sync(), "pt_integrate")
        self.assertEqual(self.db.ops.count(("status", "F", "pt_integrate")), 1)

    def test_risk(self):
        r = [(n, "PT VOTE v1 ALLOW OK") for n in p.VOTERS]
        r[1] = ("Epimetheus", "PT VOTE v1 UNIQUE OK")
        r.append(("Zeus", "PT CHECK v1 ALLOW"))
        self.assertEqual(p.decision(r, "D1", True), "ALLOW")
        self.assertEqual(p.decision(r, "D2", True), "HUMAN_GATE")
        self.assertEqual(
            p.decision(r + [("Zeus", "PT MITIGATED v1")], "D2", True), "ALLOW"
        )
        self.assertEqual(p.decision(r, "D3", True), "HUMAN_GATE")
        self.assertEqual(p.decision(r + [r[0]], "D1", True), "PENDING")
        r[1] = ("Epimetheus", "PT VOTE v1 ALLOW OBJECT")
        self.assertEqual(p.decision(r, "D1", True), "HUMAN_GATE")


if __name__ == "__main__":
    unittest.main()
