# Pantheon｜Multica 初始化 SOP

**新版匯入**　[Squad 與 Workflow 快速匯入](IMPORT.md)。請保留 profiles.py，供新版初始化與試點共用。

使用 Multica 協調 Olympus 工程小隊與 Superbrain 決策小隊。先依本文建立 12 位 Agent，再按 [M0–M2 操作指南](M0-M2.md) 執行會員顯示名稱試點。

試點採用合成資料與紙上演練。離線測試使用模擬 CLI，尚未在真實工作區驗收。請使用隔離工作區，新增的狀態也會出現在 Default Workflow。

[實施計畫](v2/PLAN.md) · [工作清單](v2/backlog.csv)

適用 Python 3.9+、可管理 Squad 的人類帳號、已連線的 Multica Runtime。腳本使用目前 CLI 工作區，不會安裝軟體、建立帳號或讀取你輸入的密鑰。建議先在空白測試工作區驗證。請勿同時開兩份腳本或中途切換工作區。

## 1. 準備

依 [官方 CLI 文件](https://www.multica.ai/docs/cli) 安裝 Multica。首次可執行 `multica setup`。已設定但需重新登入時用 `multica login`。自架版先確認 CLI 已連到正確伺服器。以下命令在解壓縮後的 Pantheon 目錄執行。Windows 可用 py -3 取代 python3。

```sh
python3 init.py
multica workspace list
multica workspace switch YOUR_WORKSPACE_SLUG
multica runtime list --output json
multica agent create --help
multica squad create --help
```

以實際工作區 slug 取代 YOUR_WORKSPACE_SLUG。選擇有權使用、提供者已登入的在線 Runtime，複製完整 id。若使用本機 Runtime 且尚未啟動，可執行 `multica daemon start`。確認 CLI 支援 --permission-mode、--max-concurrent-tasks 和 --handoff-mode。腳本按 [官方 CLI 原始碼](https://github.com/multica-ai/multica/tree/4add81837cf815598d06b0a1359f083b91b6edac/server/cmd/multica) 編寫。

## 2. 預覽、建立與回讀

將下列 RUNTIME_ID 換成剛才的完整 id。第一行只讀。確認預覽後才執行第二行。

```sh
python3 init.py --runtime RUNTIME_ID
python3 init.py --runtime RUNTIME_ID --apply
python3 init.py --runtime RUNTIME_ID
```

空白環境預計 24 次新增，包含 12 個 Agent、2 個 Squad、10 個非 Leader 成員。Multica 自動加入兩位 Leader。最後應顯示「待新增操作 0」。腳本核對角色說明、指令、Runtime、Leader、交接模式與成員分工。另在 Access 手動核對權限與並行上限，既有資源不會被重設。

* Superbrain 由 Athena 主持，Prometheus 和 Epimetheus 分別評估機會與風險。三人各一票。
* Olympus 由 Zeus 主持，Hermes、Daedalus、Apollo、Hephaestus、Asclepius、Themis、Cerberus、Atlas 負責交付。
* 新建 Agent 預設 private，每位最多一個並行任務，共用所選 Runtime 與預設模型。整體並行量另受 Runtime 限制。兩隊採 leader 交接模式。若要多人派工，請在 Access 逐一授權所需成員。
* 初始化僅建立角色與小隊，不會執行工作。角色提示不是權限控制。正式使用前請限制 Runtime 可讀寫的資料，為評估者配置唯讀存取，啟用分支保護及部署核准。盲審與秘密投票須另設隔離及收票機制。Jira、Repository、Workflow、排程和 CI/CD 尚未串接。

## 3. 驗收

在 Multica 建立兩張可啟動的 Issue，使用 Assignee 選取整個 Squad。實際派工會消耗模型額度。第一張完成後再做第二張。

**Superbrain 測試**

> 僅做紙上分析。兩人團隊每月發版一次，沒有效能數據。是否應拆分通知服務？比較維持現狀、先監測與立即拆分。三人分別提交觀點並互相質詢一輪，列出各票、異議、風險、重評條件。不可代投，不改外部系統。

核對活動紀錄有三個身份的實際輸入。若缺票須標 PENDING，不能僅憑 Athena 摘要判定成功。共享討論應標示非盲審。

**Olympus 測試**

> 僅規劃會員註冊，不讀寫 Repository、不部署。Zeus 請分派 Hermes 產出驗收條件、Daedalus 定義 API 草案、Asclepius 設計測試。彙整依賴、阻塞、後續負責人與可平行工作。若無法委派，請說明原因。

確認真實交接及證據。未啟動時檢查狀態是否允許自動執行、阻塞、Runtime、額度及 Agent Access。首次跨隊使用可由 PM 建立關聯 Issue 並選取 Superbrain，確認授權後再交回 Zeus。

## 4. 中斷與復原

腳本只新增，無交易式回滾。中斷後先預覽，再以相同參數套用。若提示同名衝突，先核對工作區及既有設定，勿刪除不明資源。要撤銷本次建立，依預覽及活動紀錄確認新增項目，先封存新 Squad 再封存新 Agent。離線測試可執行 `python3 test_offline.py`，最後應顯示 PASS。模擬測試不連線，無法驗證伺服器版本或 Runtime 權限。

參閱 [Squads](https://www.multica.ai/docs/squads) 與 [Agent 設定](https://www.multica.ai/docs/agents-create)。
