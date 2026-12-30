# Pantheon M2 Display Name v1 匯入任務

請用目前工作區的 Multica CLI 建立一個獨立的 M0–M2 紙上試點 Workflow。下方資料為名稱對應表，不能直接當 API 請求。只建立流程與缺少的狀態，不建立專案、Issue、Agent 或執行任務，不改現有流程。

1. 用 multica agent list、squad list、workflow list 及 issue-status list --include-archived 搭配 --output json 讀取。若同名流程已存在只比對並回報，不覆寫。檢查 Olympus 的 Leader 是 Zeus，Superbrain 的 Leader 是 Athena。
2. 先逐一依 handler.type 和 lookup_name 精確查找唯一未封存對象，改成該工作區的 id 並移除 lookup_name。project_lead 不填 id。未能唯一對應即停止，禁止自行改派。
3. 檢查所有 pt_ 狀態。名稱為 PT 加一個空格及 key 去掉 pt_ 後首字母大寫。已存在但名稱、類別、key、啟動設定或封存狀態有衝突即停止。缺少時依 multica issue-status create --key pt_intake --name "PT Intake" --category started --color "#2563eb" 的模式建立。這也會增加工作區 Default 的欄位。
4. 將解析後的陣列存成 UTF-8 JSON。執行 multica workflow create --name "Pantheon M2 Display Name v1" --steps-file resolved.json --output json。再以 workflow get 核對 19 個狀態、接手者、指令與退件路由，回報 ID 和差異。若沒有管理權限請列出未完成步驟，不要求憑證。
5. 使用此流程需配合 Pantheon pilot.py 協調器執行父單及投票檢查。不要自行代替協調器。

```json
[
  {
    "status_key": "backlog"
  },
  {
    "status_key": "todo"
  },
  {
    "status_key": "pt_intake",
    "handler": {
      "type": "agent",
      "lookup_name": "Hermes"
    },
    "instructions": "限合成資料紙上演練，不讀寫程式庫、不部署、不另建單。只在本單留言，只依本步成功或退件路由移動本單。父單被喚醒時僅摘要，不自行移動。列出 AC 與需求缺口。",
    "next_status_key": "pt_design"
  },
  {
    "status_key": "pt_design",
    "handler": {
      "type": "agent",
      "lookup_name": "Daedalus"
    },
    "instructions": "限合成資料紙上演練，不讀寫程式庫、不部署、不另建單。只在本單留言，只依本步成功或退件路由移動本單。父單被喚醒時僅摘要，不自行移動。設計 UI 與 API 契約，隔離同名政策。",
    "next_status_key": "pt_scope",
    "back_status_key": "pt_intake"
  },
  {
    "status_key": "pt_scope",
    "handler": {
      "type": "project_lead"
    }
  },
  {
    "status_key": "pt_wait",
    "handler": {
      "type": "agent",
      "lookup_name": "Zeus"
    },
    "instructions": "限合成資料紙上演練，不讀寫程式庫、不部署、不另建單。只在本單留言，只依本步成功或退件路由移動本單。父單被喚醒時僅摘要，不自行移動。核對依賴並留交接摘要，禁止改狀態，由協調器統一推進。",
    "route_by_instructions": true
  },
  {
    "status_key": "pt_debate",
    "handler": {
      "type": "squad",
      "lookup_name": "Superbrain"
    },
    "instructions": "限合成資料紙上演練，不讀寫程式庫、不部署、不另建單。只在本單留言，只依本步成功或退件路由移動本單。父單被喚醒時僅摘要，不自行移動。依單內格式收集三份具名投票及異議，禁止代投。",
    "next_status_key": "pt_check"
  },
  {
    "status_key": "pt_check",
    "handler": {
      "type": "agent",
      "lookup_name": "Zeus"
    },
    "instructions": "限合成資料紙上演練，不讀寫程式庫、不部署、不另建單。只在本單留言，只依本步成功或退件路由移動本單。父單被喚醒時僅摘要，不自行移動。核實三票及授權，依單內格式留言。不得自行放行。",
    "next_status_key": "pt_gate",
    "back_status_key": "pt_debate"
  },
  {
    "status_key": "pt_gate",
    "handler": {
      "type": "project_lead"
    }
  },
  {
    "status_key": "pt_front",
    "handler": {
      "type": "agent",
      "lookup_name": "Apollo"
    },
    "instructions": "限合成資料紙上演練，不讀寫程式庫、不部署、不另建單。只在本單留言，只依本步成功或退件路由移動本單。父單被喚醒時僅摘要，不自行移動。提交 UI mock 規格及 BUILD 紀錄。",
    "next_status_key": "pt_review"
  },
  {
    "status_key": "pt_back",
    "handler": {
      "type": "agent",
      "lookup_name": "Hephaestus"
    },
    "instructions": "限合成資料紙上演練，不讀寫程式庫、不部署、不另建單。只在本單留言，只依本步成功或退件路由移動本單。父單被喚醒時僅摘要，不自行移動。依決策提交 API 規格及 BUILD 紀錄。",
    "next_status_key": "pt_review"
  },
  {
    "status_key": "pt_cases",
    "handler": {
      "type": "agent",
      "lookup_name": "Asclepius"
    },
    "instructions": "限合成資料紙上演練，不讀寫程式庫、不部署、不另建單。只在本單留言，只依本步成功或退件路由移動本單。父單被喚醒時僅摘要，不自行移動。設計 AC1–3 與同名測試，最後另留一則 PT CASES v1。",
    "next_status_key": "done"
  },
  {
    "status_key": "pt_review",
    "handler": {
      "type": "agent",
      "lookup_name": "Themis"
    },
    "instructions": "限合成資料紙上演練，不讀寫程式庫、不部署、不另建單。只在本單留言，只依本步成功或退件路由移動本單。父單被喚醒時僅摘要，不自行移動。獨立檢查最新 BUILD。前端第一次強制退件，要求補空白測試。退件依單內作者路由。 通過則另留 PT REVIEW <版本>，移至 pt_security。退件另留 PT REJECT <版本>，標題含 -FE] 回 pt_front，-BE] 回 pt_back。",
    "route_by_instructions": true
  },
  {
    "status_key": "pt_security",
    "handler": {
      "type": "agent",
      "lookup_name": "Cerberus"
    },
    "instructions": "限合成資料紙上演練，不讀寫程式庫、不部署、不另建單。只在本單留言，只依本步成功或退件路由移動本單。父單被喚醒時僅摘要，不自行移動。核對最新版本權限與資料處理。 通過則另留 PT SECURITY <版本>，移至 pt_qa。退件另留 PT REJECT <版本>，標題含 -FE] 回 pt_front，-BE] 回 pt_back。",
    "route_by_instructions": true
  },
  {
    "status_key": "pt_qa",
    "handler": {
      "type": "agent",
      "lookup_name": "Asclepius"
    },
    "instructions": "限合成資料紙上演練，不讀寫程式庫、不部署、不另建單。只在本單留言，只依本步成功或退件路由移動本單。父單被喚醒時僅摘要，不自行移動。核對最新版本及三項 AC，未通過不得完成。 通過則另留 PT QA <版本>，移至 done。退件另留 PT REJECT <版本>，標題含 -FE] 回 pt_front，-BE] 回 pt_back。",
    "route_by_instructions": true
  },
  {
    "status_key": "pt_integrate",
    "handler": {
      "type": "agent",
      "lookup_name": "Atlas"
    },
    "instructions": "限合成資料紙上演練，不讀寫程式庫、不部署、不另建單。只在本單留言，只依本步成功或退件路由移動本單。父單被喚醒時僅摘要，不自行移動。整合紙上成果、AC 對照及未驗證項目，禁止宣稱實際測試或上線。",
    "next_status_key": "pt_accept"
  },
  {
    "status_key": "pt_accept",
    "handler": {
      "type": "project_lead"
    }
  },
  {
    "status_key": "done"
  },
  {
    "status_key": "cancelled"
  }
]
```
