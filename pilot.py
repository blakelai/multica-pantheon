"""Pantheon M0–M2. Single coordinator, one isolated display-name pilot."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import sqlite3
import init as v1

check = v1.check
cli = v1.cli
NAME = "Pantheon M2 Display Name v1"
FEATURE = "會員修改顯示名稱。AC1 合法名稱可儲存，AC2 拒絕空白，AC3 重整後保留。是否允許同名待決。"
SAFE = (
    "限合成資料紙上演練，不讀寫程式庫、不部署、不另建單。只在本單留言，"
    "只依本步成功或退件路由移動本單。父單被喚醒時僅摘要，不自行移動。"
)
# status, handler, next, reject, brief
ROUTES = [
    ("backlog", "", "", "", ""),
    ("todo", "", "", "", ""),
    ("pt_intake", "Hermes", "pt_design", "", "列出 AC 與需求缺口。"),
    (
        "pt_design",
        "Daedalus",
        "pt_scope",
        "pt_intake",
        "設計 UI 與 API 契約，隔離同名政策。",
    ),
    ("pt_scope", "PM", "", "", ""),
    ("pt_wait", "Zeus", "", "", "核對依賴並留交接摘要，禁止改狀態，由協調器統一推進。"),
    (
        "pt_debate",
        "Superbrain",
        "pt_check",
        "",
        "依單內格式收集三份具名投票及異議，禁止代投。",
    ),
    (
        "pt_check",
        "Zeus",
        "pt_gate",
        "pt_debate",
        "核實三票及授權，依單內格式留言。不得自行放行。",
    ),
    ("pt_gate", "PM", "", "", ""),
    ("pt_front", "Apollo", "pt_review", "", "提交 UI mock 規格及 BUILD 紀錄。"),
    ("pt_back", "Hephaestus", "pt_review", "", "依決策提交 API 規格及 BUILD 紀錄。"),
    (
        "pt_cases",
        "Asclepius",
        "done",
        "",
        "設計 AC1–3 與同名測試，最後另留一則 PT CASES v1。",
    ),
    (
        "pt_review",
        "Themis",
        "pt_security",
        "",
        "獨立檢查最新 BUILD。前端第一次強制退件，要求補空白測試。退件依單內作者路由。",
    ),
    ("pt_security", "Cerberus", "pt_qa", "", "核對最新版本權限與資料處理。"),
    ("pt_qa", "Asclepius", "done", "", "核對最新版本及三項 AC，未通過不得完成。"),
    (
        "pt_integrate",
        "Atlas",
        "pt_accept",
        "",
        "整合紙上成果、AC 對照及未驗證項目，禁止宣稱實際測試或上線。",
    ),
    ("pt_accept", "PM", "", "", ""),
    ("done", "", "", "", ""),
    ("cancelled", "", "", "", ""),
]
GATES = {"pt_review": "REVIEW", "pt_security": "SECURITY", "pt_qa": "QA"}
VOTERS = ("Prometheus", "Epimetheus", "Athena")
OWNERS = {"FE": "Apollo", "BE": "Hephaestus"}
START = {"FE": "pt_front", "BE": "pt_back", "QA": "pt_cases", "DEC": "pt_debate"}
LABELS = {
    "F": "Feature",
    "DEC": "同名政策",
    "FE": "前端 mock",
    "BE": "後端契約",
    "QA": "驗收案例",
}


def title(k):
    return f"[PT-v1-{k}] {LABELS[k]}"


def steps(ids):
    result = []
    for key, who, yes, no, text in ROUTES:
        row = {"status_key": key}
        if who == "PM":
            row["handler"] = {"type": "project_lead"}
        elif who:
            row["handler"] = {
                "type": "squad" if who in v1.TEAMS else "agent",
                "id": ids[who],
            }
            row["instructions"] = SAFE + text
        if key in GATES:
            row["route_by_instructions"] = True
            row["instructions"] += (
                f" 通過則另留 PT {GATES[key]} <版本>，移至 {yes}。"
                "退件另留 PT REJECT <版本>，標題含 -FE] 回 pt_front，-BE] 回 pt_back。"
            )
        elif key == "pt_wait":
            row["route_by_instructions"] = True
        else:
            if yes:
                row["next_status_key"] = yes
            if no:
                row["back_status_key"] = no
        result.append(row)
    return result


def unique(rows, field, value):
    matches = [
        r for r in rows or [] if str(r.get(field, "")).casefold() == value.casefold()
    ]
    check(len(matches) <= 1, f"重複 {value}")
    if matches:
        check(matches[0][field] == value, f"大小寫衝突 {value}")
        return matches[0]


def preflight(runtime, email):
    rt = unique(cli("runtime", "list"), "id", runtime)
    check(rt and rt["status"] == "online", "Runtime 未上線")
    pm = unique(cli("workspace", "member", "list"), "email", email)
    check(pm and "@" in email, "找不到 PM 的完整信箱")
    check(v1.run(runtime, False) == 0, "先完成 v1 初始化")
    ids = {"PM": pm["user_id"]}
    for kind, names in [
        ("agent", [n for g in v1.TEAMS.values() for n in g]),
        ("squad", v1.TEAMS),
    ]:
        rows = cli(kind, "list")
        for n in names:
            obj = unique(rows, "name", n)
            check(
                obj
                and not obj.get("archived_at")
                and obj.get("status") not in ("disabled", "archived"),
                n + " 不可用",
            )
            if kind == "agent":
                check(
                    obj.get("owner_id") == ids["PM"]
                    and obj.get("permission_mode") == "private"
                    and obj.get("max_concurrent_tasks") == 1,
                    n + " 必須為 PM 私有且並行上限為 1",
                )
            ids[n] = obj["id"]
    check(len(set(ids.values())) == 15, "身份 ID 重複")
    return ids


def validate_steps(wf, expected):
    actual = {s["status_key"]: s for s in wf["steps"]}
    check(set(actual) == {s["status_key"] for s in expected}, "Workflow 欄位不符")
    for spec in expected:
        s = actual[spec["status_key"]]
        for field in (
            "handler",
            "instructions",
            "next_status_key",
            "back_status_key",
            "route_by_instructions",
        ):
            default = {"type": "none"} if field == "handler" else None
            check(
                (spec.get(field) or default) == (s.get(field) or default),
                f"流程差異 {s['status_key']} {field}",
            )


def setup(ids, email, apply=False, *, workflow_only=False):
    expected = steps(ids)
    catalog = cli("issue-status", "list", "--include-archived")
    wf = unique(cli("workflow", "list"), "name", NAME)
    project = None if workflow_only else unique(cli("project", "list"), "title", NAME)
    check(not project or wf, "同名專案已存在但無專用流程")
    if wf:
        validate_steps(cli("workflow", "get", wf["id"]), expected)
    if project:
        project = cli("project", "get", project["id"])
        check(
            project["lead_type"] == "member"
            and project["lead_id"] == ids["PM"]
            and project["visibility"] == "private"
            and project["workflow_id"] == wf["id"],
            "專案設定不符",
        )
    missing = []
    print("注意：新增狀態也會加入工作區 Default Workflow")
    for key, *_ in ROUTES:
        if not key.startswith("pt_"):
            continue
        obj = unique(catalog, "key", key)
        name = "PT " + key[3:].title()
        if obj:
            check(
                obj["name"] == name
                and obj["category"] == "started"
                and not obj.get("archived_at"),
                key + " 衝突",
            )
        else:
            check(not wf and not unique(catalog, "name", name), name + " 衝突")
            missing.append((key, name))
    print(
        "缺少狀態",
        [k for k, _ in missing],
        "新增流程",
        not wf,
        "新增私有專案",
        not project and not workflow_only,
    )
    if not apply:
        return project
    for key, name in missing:
        cli(
            "issue-status",
            "create",
            "--key",
            key,
            "--name",
            name,
            "--category",
            "started",
            "--color",
            "#2563eb",
        )
    if not wf:
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "steps.json"
            path.write_text(json.dumps(expected), encoding="utf8")
            wf = cli("workflow", "create", "--name", NAME, "--steps-file", str(path))
            validate_steps(cli("workflow", "get", wf["id"]), expected)
    if workflow_only:
        return wf
    if not project:
        cli(
            "project",
            "create",
            "--title",
            NAME,
            "--workflow",
            wf["id"],
            "--lead",
            email,
            "--visibility",
            "private",
            "--member",
            email,
        )
    created = setup(ids, email)
    check(created, "缺少專案")
    return created


def decision(records, level, authorized=False):
    check(level in ("D1", "D2", "D3", "D4"), "未知風險")
    votes = {}
    for actor, line in records:
        if actor in VOTERS and line.startswith("PT VOTE "):
            vote = line.split()
            if (
                len(vote) != 5
                or vote[2] != "v1"
                or vote[3] not in ("ALLOW", "UNIQUE")
                or vote[4] not in ("OK", "OBJECT")
                or actor in votes
            ):
                return "PENDING"
            votes[actor] = vote[3:]
    if len(votes) != 3:
        return "PENDING"
    winner = max(
        ("ALLOW", "UNIQUE"),
        key=lambda option: sum(v[0] == option for v in votes.values()),
    )
    count = sum(v[0] == winner for v in votes.values())
    final_vote = max(
        i
        for i, (n, t) in enumerate(records)
        if n in VOTERS and t.startswith("PT VOTE ")
    )
    checks = [
        i
        for i, (n, t) in enumerate(records)
        if n == "Zeus" and t.startswith("PT CHECK ")
    ]
    if (
        not checks
        or checks[-1] <= final_vote
        or records[checks[-1]][1] != "PT CHECK v1 " + winner
    ):
        return "PENDING"
    needs_pm = (
        not authorized
        or level == "D4"
        or (level == "D3" and count < 3)
        or any(v[1] == "OBJECT" for v in votes.values())
        or (level == "D2" and ("Zeus", "PT MITIGATED v1") not in records)
    )
    approvals = [
        t
        for n, t in records[checks[-1] + 1 :]
        if n == "PM" and t.startswith(("PT APPROVE ", "PT REJECT "))
    ]
    if needs_pm and (not approvals or approvals[-1] != "PT APPROVE v1 " + winner):
        return "HUMAN_GATE"
    return winner


def verified(k, records):
    version, passed, used, rejected = None, [], set(), False
    for who, line in records:
        if not line.startswith("PT "):
            continue
        fields = line.split()
        if len(fields) != 3:
            continue
        _, verb, rev = fields
        if verb == "BUILD" and who == OWNERS[k]:
            if rev in used or not re.fullmatch(r"[A-Za-z0-9._-]{1,64}", rev):
                return False
            used.add(rev)
            version, passed = rev, []
        elif version and rev == version:
            if verb == "REJECT" and who in ("Themis", "Cerberus", "Asclepius"):
                rejected |= who == "Themis"
                version, passed = None, []
            elif (
                len(passed) < 3
                and (who, verb)
                == [
                    ("Themis", "REVIEW"),
                    ("Cerberus", "SECURITY"),
                    ("Asclepius", "QA"),
                ][len(passed)]
            ):
                passed.append(verb)
    return len(passed) == 3 and (k != "FE" or rejected)


def brief(k):
    common = SAFE + FEATURE + " 所有 PT 紀錄須另發純文字留言，單獨一行，無引號或標點。"
    if k == "F":
        return common + " 等 PM 在 pt_scope 留 PT SCOPE v1。不要自行建子單。"
    if k == "DEC":
        return common + (
            " 政策選項 ALLOW 允許同名、UNIQUE 限唯一。三方先提案再交叉質詢、反駁後各自發 "
            "PT VOTE v1 ALLOW OK 或 PT VOTE v1 UNIQUE OK。有重大異議將 OK 換成 OBJECT。"
            "Athena 記錄異議與票據，非盲審。Zeus 核對完畢才留 PT CHECK v1 加空格及多數選項。"
            "本演練 D4，PM 另留 PT APPROVE v1 加空格及選項。"
        )
    if k == "QA":
        return common + " 僅設計案例。"
    return (
        common
        + f" 作者 {OWNERS[k]}。每次提交新版本另留 PT BUILD r1，重做遞增 r2、r3。FE 初版刻意缺空白案例，Themis 必須退件一次。"
    )


class Pilot:
    def __init__(self, project, ids, apply):
        self.project, self.ids, self.apply = project, ids, apply
        self.actors = {uid: n for n, uid in ids.items()}
        self.tasks = {}

    def load(self):
        page = cli(
            "issue",
            "list",
            "--project",
            self.project,
            "--include-closed",
            "--limit",
            "100",
        )
        check(
            not page.get("has_more") and page.get("total", 0) <= 100, "試點專案超出範圍"
        )
        self.tasks = {}
        for row in page["issues"] or []:
            key = next((k for k in LABELS if row["title"] == title(k)), None)
            check(
                key and key not in self.tasks and row["project_id"] == self.project,
                "非預期或重複 Issue",
            )
            self.tasks[key] = row
        for k, row in self.tasks.items():
            if k != "F":
                check(row["parent_issue_id"] == self.tasks["F"]["id"], "父單不符")
            check(
                row["status"] != "cancelled" and not row.get("duplicate_of"),
                "取消或重複單，請人工核對",
            )

    def records(self, k):
        items = (
            cli(
                "issue",
                "comment",
                "list",
                self.tasks[k]["id"],
                "--full",
                "--limit",
                "2000",
            )
            or []
        )
        check(len(items) < 2000, "留言過多，請人工核對")
        result = []
        for c in sorted(items, key=lambda x: (x["created_at"], x["id"])):
            actor = self.actors.get(c["author_id"])
            if actor and c["author_type"] == ("member" if actor == "PM" else "agent"):
                result.append((actor, c["content"].strip()))
        return result

    def create(self, k):
        print("建立", title(k))
        if not self.apply:
            return
        flags = []
        if k != "F":
            flags += ["--parent", self.tasks["F"]["id"]]
        if k == "BE":
            flags += ["--blocked-by", self.tasks["DEC"]["id"]]
        self.tasks[k] = cli(
            "issue",
            "create",
            "--project",
            self.project,
            "--title",
            title(k),
            "--description",
            brief(k),
            "--status",
            "backlog",
            "--no-start",
            *flags,
        )

    def move(self, k, status):
        row = self.tasks[k]
        print(k, row["status"], "→", status)
        if self.apply:
            latest = cli("issue", "get", row["id"])
            check(
                latest["status"] == row["status"]
                and latest["project_id"] == self.project
                and latest["title"] == title(k),
                "狀態已改變，請重新同步",
            )
            cli("issue", "status", row["id"], status)
            row["status"] = status

    def sync(self):
        self.load()
        if not self.tasks:
            self.create("F")
            if not self.apply:
                return "PREVIEW"
        parent = self.tasks["F"]["status"]
        if parent == "backlog":
            self.move("F", "pt_intake")
            return "INTAKE"
        if parent not in ("pt_scope", "pt_wait"):
            return parent
        if ("PM", "PT SCOPE v1") not in self.records("F"):
            return "SCOPE_REQUIRED"
        for k in ("DEC", "FE", "QA", "BE"):
            if k not in self.tasks:
                self.create(k)
        if len(self.tasks) != 5:
            return "PREVIEW"
        if parent == "pt_scope":
            self.move("F", "pt_wait")
            if not self.apply:
                return "PREVIEW"
        if self.tasks["BE"]["status"] != "backlog":
            check(self.tasks["DEC"]["status"] == "done", "未裁決即啟動後端，請暫停試點")
        for k in ("FE", "QA", "DEC"):
            if self.tasks[k]["status"] == "backlog":
                self.move(k, START[k])
        dec = self.tasks["DEC"]
        if dec["status"] not in ("pt_gate", "done"):
            return "DEBATING"
        records = self.records("DEC")
        answer = decision(records, "D4")
        if answer not in ("ALLOW", "UNIQUE"):
            return answer
        note = "PT RESOLUTION v1 " + answer
        prior = {
            line
            for who, line in records
            if who == "PM" and line.startswith("PT RESOLUTION ")
        }
        check(not prior or prior == {note}, "決策紀錄衝突")
        if dec["status"] == "pt_gate":
            if self.apply and not prior:
                cli(
                    "issue",
                    "comment",
                    "add",
                    dec["id"],
                    "--content",
                    note,
                    "--idempotency-key",
                    "pt-v1-" + dec["id"] + "-" + answer,
                )
            self.move("DEC", "done")
            return "RECORDED"
        check(prior == {note}, "缺少 PM 決策紀錄，請用 PM 帳號同步")
        if self.tasks["BE"]["status"] == "backlog":
            print("後端依據", note)
            if self.apply:
                cli(
                    "issue",
                    "comment",
                    "add",
                    self.tasks["BE"]["id"],
                    "--content",
                    note,
                    "--idempotency-key",
                    "pt-be-" + dec["id"] + "-" + answer,
                )
            self.move("BE", "pt_back")
            return "RESUMED"
        if any(self.tasks[k]["status"] != "done" for k in START):
            return "WAITING"
        if ("Asclepius", "PT CASES v1") not in self.records("QA"):
            return "MISSING_CASES"
        for k in OWNERS:
            if not verified(k, self.records(k)):
                return "STALE_OR_MISSING_" + k
        self.load()
        check(
            len(self.tasks) == 5
            and all(self.tasks[k]["status"] == "done" for k in START)
            and self.tasks["F"]["status"] == "pt_wait",
            "子單已變動",
        )
        self.move("F", "pt_integrate")
        return "INTEGRATING"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["check", "setup", "sync", "watch"])
    p.add_argument("--runtime", default=os.getenv("PT_RUNTIME"))
    p.add_argument("--pm", default=os.getenv("PT_PM"))
    p.add_argument("--apply", action="store_true")
    p.add_argument("--snapshot", help="check 時另存基線 JSON，不覆寫")
    p.add_argument("--budget", help="記錄已在供應商端設定的限額，含單位")
    p.add_argument("--isolated", action="store_true", help="確認已隔離測試環境")
    p.add_argument("--cycles", type=int, default=30)
    a = p.parse_args()
    check(a.runtime and a.pm, "請設定 PT_RUNTIME 與 PT_PM 或傳入 --runtime、--pm")
    check(1 <= a.cycles <= 480, "cycles 必須介於 1 到 480")
    auth = subprocess.run(
        ["multica", "auth", "status"], capture_output=True, text=True, timeout=30
    )
    check(
        auth.returncode == 0
        and any(
            line.startswith("User:") and line.endswith("(" + a.pm + ")")
            for line in (auth.stdout + "\n" + auth.stderr).splitlines()
        ),
        "請以指定 PM 登入 Multica CLI",
    )
    ids = preflight(a.runtime, a.pm)
    if a.command == "check":
        snapshot = {
            "ids": ids,
            "runtime": a.runtime,
            "workflow_ids": [w["id"] for w in cli("workflow", "list") or []],
            "status_keys": [
                s["key"]
                for s in cli("issue-status", "list", "--include-archived") or []
            ],
            "budget": a.budget,
            "isolated": a.isolated,
        }
        if a.snapshot:
            check(
                a.budget and a.isolated, "保存基線時請確認 --isolated 並指定 --budget"
            )
            with open(a.snapshot, "x", encoding="utf8") as f:
                json.dump(snapshot, f, ensure_ascii=False, indent=2)
        print("M0 設定核對通過。請另確認 Access、隔離與用量限制。")
        return
    # Local single writer. No server-side transaction across CLI operations.
    if a.apply:
        check(a.isolated and a.budget, "寫入前須確認 --isolated 和 --budget")
    lock = sqlite3.connect(Path(__file__).with_name(".pilot.lock"), timeout=0)
    try:
        lock.execute("BEGIN EXCLUSIVE")
        project = setup(ids, a.pm, a.command == "setup" and a.apply)
        if a.command == "setup":
            return
        check(project, "請先執行 setup --apply")
        pilot = Pilot(project["id"], ids, a.apply)
        for i in range(a.cycles if a.command == "watch" and a.apply else 1):
            if i:
                time.sleep(60)
            state = pilot.sync()
            print(state, flush=True)
            if state in ("pt_accept", "done", "PREVIEW"):
                break
    finally:
        lock.close()


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        sqlite3.Error,
        subprocess.SubprocessError,
    ) as err:
        sys.exit("停止，請檢查後重跑預覽。" + str(err))
