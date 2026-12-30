"""Build portable Multica packages using the standard library."""

import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from init import TEAMS
from profiles import ROLES, RULES, instructions
from pilot import ROUTES, steps, NAME

ROOT = Path(__file__).resolve().parent / "imports"


def build():
    ROOT.mkdir(exist_ok=True)
    with ZipFile(ROOT / "Pantheon-workflow.pyz", "w") as z:
        for src in ("init.py", "pilot.py", "profiles.py", "import_workflow.py"):
            path = "__main__.py" if src == "import_workflow.py" else src
            z.writestr(
                ZipInfo(path),
                (ROOT.parent / src).read_bytes(),
                compress_type=ZIP_DEFLATED,
            )
    for team, people in TEAMS.items():
        description = (
            "從需求、開發到獨立驗證與交付"
            if team == "Olympus"
            else "三人平等審議重大決策，保留異議與票據"
        )
        header = (
            f"---\nname: {team}\ndescription: {description}\nmode: leader\nmembers:\n"
        )
        files = {}
        for i, name in enumerate(people):
            slug = name.lower()
            role = ROLES[name][0]
            header += (
                f"  - agent: ./agents/{slug}.md\n    handle: {slug}\n    role: {role}\n"
            )
            if i == 0:
                header += "    leader: true\n"
            files[f"agents/{slug}.md"] = (
                f"---\nname: {name}\ndescription: {role}\n---\n\n{instructions(name)}\n"
            )
        files["SQUAD.md"] = header + "---\n\n" + RULES[team] + "\n"
        with ZipFile(ROOT / (team + ".squad"), "w") as z:
            for rel, content in sorted(files.items()):
                path = Path(team.lower()) / rel
                (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
                (ROOT / path).write_bytes(content.encode())
                z.writestr(
                    ZipInfo(path.as_posix()), content, compress_type=ZIP_DEFLATED
                )
    portable = []
    for key, owner, *_ in ROUTES:
        row = {"status_key": key}
        if key.startswith("pt_"):
            row = {
                "new_status": {
                    "name": "PT " + key[3:].title(),
                    "category": "started",
                    "color": "#2563eb",
                }
            }
        if owner == "PM":
            row["handler"] = {"type": "project_lead"}
        portable.append(row)

    def dump(obj):
        return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"

    (ROOT / "Pantheon.steps.json").write_text(dump(portable), encoding="utf8")
    ids = {n: n for n in [*TEAMS, *ROLES]}
    template = steps(ids)
    for row in template:
        h = row.get("handler", {})
        if "id" in h:
            h["lookup_name"] = h.pop("id")
    md = f"""# {NAME} 匯入任務

請用目前工作區的 Multica CLI 建立一個獨立的 M0–M2 紙上試點 Workflow。下方資料為名稱對應表，不能直接當 API 請求。只建立流程與缺少的狀態，不建立專案、Issue、Agent 或執行任務，不改現有流程。

1. 用 multica agent list、squad list、workflow list 及 issue-status list --include-archived 搭配 --output json 讀取。若同名流程已存在只比對並回報，不覆寫。檢查 Olympus 的 Leader 是 Zeus，Superbrain 的 Leader 是 Athena。
2. 先逐一依 handler.type 和 lookup_name 精確查找唯一未封存對象，改成該工作區的 id 並移除 lookup_name。project_lead 不填 id。未能唯一對應即停止，禁止自行改派。
3. 檢查所有 pt_ 狀態。名稱為 PT 加一個空格及 key 去掉 pt_ 後首字母大寫。已存在但名稱、類別、key、啟動設定或封存狀態有衝突即停止。缺少時依 multica issue-status create --key pt_intake --name "PT Intake" --category started --color "#2563eb" 的模式建立。這也會增加工作區 Default 的欄位。
4. 將解析後的陣列存成 UTF-8 JSON。執行 multica workflow create --name "{NAME}" --steps-file resolved.json --output json。再以 workflow get 核對 19 個狀態、接手者、指令與退件路由，回報 ID 和差異。若沒有管理權限請列出未完成步驟，不要求憑證。
5. 使用此流程需配合 Pantheon pilot.py 協調器執行父單及投票檢查。不要自行代替協調器。

```json
{dump(template)}```
"""
    (ROOT / "WORKFLOW.md").write_text(md, encoding="utf8")


if __name__ == "__main__":
    build()
