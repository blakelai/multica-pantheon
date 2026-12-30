# Pantheon｜匯入兩隊與完整工作流程

建議先用測試工作區。有管理權的使用者負責匯入。整包 ZIP 請先解壓，只有各自的 .squad 可直接交給 Squad 匯入介面。此版保留 M0–M2 會員顯示名稱紙上演練，無部署或正式資料操作。

## 1　Squads

開啟 Squads → ＋ → Import squad。依序選 imports/Superbrain.squad、imports/Olympus.squad，每次選一檔。也可選 imports 下各隊含 SQUAD.md 的目錄。指定由自己擁有、已在線的 Agent 執行匯入。等待匯入 Issue 成功後再檢查。可貼上這段客製要求：

> 保留檔案中的大小寫、角色、Instructions 原文和 leader 模式。依指定 Runtime 建立，Access 設 Only me，每位並行上限 1。不另加 Skill、外部服務或權限。同名時先列出現有 ID 與差異，禁止建立重複成員或直接覆寫。完成時回報實際成員、Leader、未完成項與需我指定的 Runtime。

|隊伍|Leader|其餘成員|
|---|---|---|
|Superbrain|Athena|Prometheus、Epimetheus|
|Olympus|Zeus|Hermes、Daedalus、Apollo、Hephaestus、Asclepius、Themis、Cerberus、Atlas|

已有 v1 時先備份，使用各隊 SQUAD.md 及 agents/*.md 第二條分隔線以下的正文比對 Instructions。新版 init.py 保留符合舊版的設定，不會自動更新既有 Agent。全新安裝也可使用 README.md 的 init.py 一次建立兩隊，兩條安裝路徑擇一即可。使用 What members receive 確認角色與協作模式。匯入後模型、Runtime、帳號、權限與實際費用仍由本地設定決定。

## 2　Workflow（三選一）

**A　完整接手流程，建議使用。** Python 3.9+，Multica CLI 0.19.0 或相容版本。先登入並確認目標工作區。下列指令在解壓後的 Pantheon 目錄執行。單獨下載 pyz 時去掉 imports/ 前綴即可。

```bash
multica workspace list
python3 imports/Pantheon-workflow.pyz
python3 imports/Pantheon-workflow.pyz --apply
```

第一次只讀。第二次由名稱解析實際 ID，檢查兩隊組成，最多建立 15 個 PT 自訂狀態和一套 Pantheon M2 Display Name v1 流程。新狀態也會出現在工作區的 Default Workflow。使用 4 個內建狀態，合計 19 欄。已存在時核對設定，差異則停止，不覆寫。不建立專案、不發 Issue、不啟動交付。加 --out resolved.json 可另存含該工作區 ID 的完整步驟檔；僅限當地使用且須先有對應狀態。勿公開此檔。pyz 是 Python 可執行壓縮檔，原始碼為 import_workflow.py、pilot.py、profiles.py、init.py。

**B　交給 Multica Agent。** 將 imports/WORKFLOW.md 附到有管理權限的匯入任務中，請 Agent 按內容解析名稱、建立並回讀。此檔含完整指令與路由表，不能直接當 CLI JSON。若執行身份無權新增狀態，請由有權人員執行 A。

**C　只匯入欄位與 PM 關卡。** 在空白工作區用官方 CLI 直接讀取 UTF-8 陣列。缺少工作區 ID 的自動交接不包含在這個檔案中。使用獨立名稱，練習欄位配置時才需要。

```bash
multica workflow create --name "Pantheon Layout" --steps-file imports/Pantheon.steps.json
```

若先做 C 再裝 A，請確認新狀態 key 是 pt_intake 等預期值，重名或自動產生不同 key 時先人工核對。未驗證其他版本的圖形介面專屬檔案格式。

## 3　驗收

僅需範本時到此即可。要執行完整演練，參閱 [M0–M2](M0-M2.md)，先以同一 PM、同一 Runtime 通過 check，再由 pilot.py setup --apply 依 SOP 建立私有專案並使用同名流程。不要把空白 Layout 當正式試點。協調器處理父單、三票與版本檢查；匯入檔本身不會常駐。投票非盲審。試點為 D4，最終由 PM 裁決。

離線再現：python3 build_imports.py 重建套件，python3 test_offline.py 和 python3 -m unittest test_imports test_pilot 驗證封裝、建立、重跑、版本與票決。尚未在真實工作區端到端執行。

## 官方依據

- [Agent 說明與指令](https://www.multica.ai/docs/agents-create)　Description 僅供介紹。個人指令指定起手檢查、操作界線、證據及升級時機。
- [Squads](https://www.multica.ai/docs/squads)　共享指令定義派工及交接，使用動態名冊的完整 mention，派出後結束當輪。
- [Workflows](https://www.multica.ai/docs/workflows) 與 [CLI](https://www.multica.ai/docs/cli)　接手者必須明確移動狀態。工作區 ID 不隨封裝搬移。
- [官方 Squad 封裝結構](https://github.com/multica-ai/multica/blob/4be41e52a018792c7c4ecd284596840ee4101ca8/server/internal/squadpack/pack.go) 與 [Workflow 步驟結構](https://github.com/multica-ai/multica/blob/4be41e52a018792c7c4ecd284596840ee4101ca8/server/internal/handler/issue_workflow.go)。
