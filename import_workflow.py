"""Resolve a Multica workflow in the current workspace, without starting work."""

import argparse
import json
import subprocess
import sys
import pilot
from init import TEAMS, check, cli


def resolve():
    ids = {}
    for kind, names in (
        ("agent", [n for people in TEAMS.values() for n in people]),
        ("squad", TEAMS),
    ):
        rows = cli(kind, "list")
        for n in names:
            r = pilot.unique(rows, "name", n)
            check(
                r
                and not r.get("archived_at")
                and r.get("status") not in ("disabled", "archived"),
                "缺少可用的 " + n,
            )
            ids[n] = r["id"]
    check(len(set(ids.values())) == 14, "成員 ID 重複")
    for team, people in TEAMS.items():
        obj = cli("squad", "get", ids[team])
        check(
            obj["leader_id"] == ids[next(iter(people))]
            and obj["handoff_mode"] == "leader",
            team + " Leader 或協作模式不符",
        )
        roster = cli("squad", "member", "list", ids[team]) or []
        check(
            {(m["member_type"], m["member_id"]) for m in roster}
            == {("agent", ids[n]) for n in people},
            team + " 成員不符",
        )
    return ids


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply", action="store_true", help="建立缺少的狀態和專用 Workflow"
    )
    parser.add_argument("--out", help="另存本工作區完整 --steps-file JSON，不覆寫")
    args = parser.parse_args()
    ids = resolve()
    print(pilot.NAME)
    for key, who, *_ in pilot.ROUTES:
        if who:
            print(key, who, ids.get(who, "project_lead"))
    result = pilot.setup(ids, None, args.apply, workflow_only=True)
    if args.out:
        with open(args.out, "x", encoding="utf8") as f:
            json.dump(pilot.steps(ids), f, ensure_ascii=False, indent=2)
    if result:
        print("Workflow ID", result["id"])
    if not args.apply:
        print("唯讀預覽。確認工作區後使用 --apply。")


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        subprocess.SubprocessError,
    ) as exc:
        sys.exit("停止，請檢查 CLI、權限及設定後重新預覽。" + str(exc))
