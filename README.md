# Multica Pantheon

兩套可獨立匯入 [Multica](https://multica.ai/docs/squads) 的 Squad。Olympus 負責軟體交付，Superbrain 透過三方辯論評估重大決策。可直接從 GitHub 匯入，無需安裝 Python 或打包。

## 匯入

在 Multica 開啟 **Squads → ＋ → Import squad**，選 GitHub URL，每次貼入一個資料夾網址。

**Olympus** · Zeus 主持，9 位成員 · [查看團隊指令](imports/olympus/SQUAD.md)

```text
https://github.com/blakelai/multica-pantheon/tree/main/imports/olympus
```

**Superbrain** · Athena 主持，3 位成員 · [查看團隊指令](imports/superbrain/SQUAD.md)

```text
https://github.com/blakelai/multica-pantheon/tree/main/imports/superbrain
```

1. 選擇你擁有且 Runtime 在線的 Agent 處理匯入。若偏好本機資料夾，下載並解壓本儲存庫，選取直接包含 `SQUAD.md` 的小隊目錄。
2. 在匯入 Issue 確認 Runtime、存取權限及同名成員的處理方式。已有舊版時先比對差異，避免建立重複成員。
3. 完成後核對 Leader、成員數和 **Leader assigns** 模式。用 **What members receive** 檢視實際指令。

匯入會建立小隊設定。請另行設定專案權限與 Workflow。兩隊可以單獨使用，跨隊決策可透過關聯 Issue 指派給 Superbrain。

## 試用

- **Olympus**　請為會員修改顯示名稱規劃驗收條件、介面契約與可平行工作。若同名政策尚未決定，指出哪些工作能先進行。只做規劃。
- **Superbrain**　會員是否應允許同名？請比較維持現狀、允許同名和強制唯一，列出三人的票據、保留意見與重評條件。

## 維護指令

每隊的 `SQUAD.md` 前置資料定義成員、角色及 Leader，正文保存團隊共同原則。各自的 `agents/*.md` 定義個人判斷、操作範圍、交付與升級條件。修改原始 Markdown 後重新匯入並核對結果。

Multica 在執行時提供協作協議和成員名冊。專案規範、特定狀態路由與留言格式請放在專案或 [Workflow](https://multica.ai/docs/workflows) 中。審議門檻與驗收要求是工作指引，實際權限及強制檢查由工作區和工程環境設定。

需要舊版 M0–M2 試點、封裝檔或 Python 工具時，請使用 [v2.0.0-m2](https://github.com/blakelai/multica-pantheon/tree/v2.0.0-m2)。

## Phase 1 需求探索與系統分析

[requirement-discovery](imports/olympus/skills/requirement-discovery/SKILL.md) 隨 Olympus 提供。已有小隊時，可從 Multica 的 Skills 選 Import from local，選取解壓後含 SKILL.md 的 requirement-discovery 資料夾，或直接選獨立 Skill ZIP。確認 Zeus、Hermes、Daedalus、Asclepius 和 Cerberus 已關聯該 Skill。匯入不會自動取得專案或程式庫權限。

在目標專案建立允許啟動的 Issue，指派給 Olympus。附上可讀的專案來源，將正文替換為自己的需求。

```markdown
[Discovery] 會員註冊與身份驗證

請使用 requirement-discovery 完成 Phase 1，回覆本單，不實作。
需求：使用者能以 Email 或 Google 註冊及登入，完成 Email 驗證後管理個人資料。
目標：降低註冊門檻。請找出帳號關聯與驗證政策的缺口。
參考：專案已連結的程式庫及需求文件。
```

### 驗收演練

1. 不提供程式庫。應收到 URD 草案和「待補證據」，不能宣稱已查過系統。
2. 提供可讀版本，但不指定相同信箱的處理政策。應列出影響、選項與受阻項目，避免擅自合併帳號。
3. PM 回覆政策後，檢查報告沿用原需求 ID，更新受影響的驗收條件。只有取得該版本的核准且阻塞已解除，才能標示可進入 Phase 2。全程不修改產品。

## Superbrain 決策審議

[decision-analysis](imports/superbrain/skills/decision-analysis/SKILL.md) 由 Athena、Prometheus 和 Epimetheus 共用。新匯入請核對三人皆已關聯；既有小隊可在 Skills 匯入該資料夾，再更新三人的關聯與 [團隊指令](imports/superbrain/SQUAD.md)。一般諮詢可只給初步意見。正式審議要有三個身份各自的投票與可查閱紀錄。

將下列範例指派給 Superbrain，或由 Olympus 在探索需求時建立關聯決策單。填入實際來源和限制後再提交。

```markdown
[Decision] 會員帳號關聯政策
請使用 decision-analysis。來源為〈Issue 連結與版本〉，受阻項目為 R-01／AC-02／G-01。
Google 登入與既有帳號信箱相同時，如何兼顧帳號安全與登入成功率？
比較維持現況、要求先驗證既有帳號後關聯，以及保留分開帳號。
請列出缺少的證據、具名選票、異議與待 PM 裁決事項。只分析，將結論連回來源。
```

驗收時檢查缺票是否維持 PENDING，D3 的 2 比 1 或 D4 的全票是否仍交授權人，核准與執行是否分開記錄。規則由 Agent 依指令執行，沒有強制的秘密投票、計時器或跨隊自動解鎖。

## 匯入時設定模型

本版使用 Claude Code。sonnet 與 opus 表示模型系列，依所選帳號的 Runtime 目錄解析為可用的模型 ID，不固定版本。每個 `agents/*.md` 的 `x-pantheon` 是本專案給匯入 Agent 讀取的自訂 YAML 欄位，並非 Multica 原生模型綁定。請在兩隊的 **Import squad** 額外指示欄分別貼上下段。只更新 Skill 不會改變既有 Agent 模型。

> 匯入本隊時逐一讀取 agents/*.md 的 x-pantheon。僅使用 Claude Code，先核對目標 Runtime、成員身分、可用模型和支援的推理強度。將 model 別名對應到可用的同系列正式 ID，再與 thinking_level 一起 分別設定 multica agent create 的 --model 和 --thinking-level，勿把設定加入 Instructions。既有同名成員先確認對應和變更範圍。只更新已確認的本隊 Agent，保留原權限、Skill 與其他設定。無支援或無權限時保留原值並列出原因，不擅自更換 Runtime 或升級費用。逐一以 multica agent get 回讀，回報姓名、期望值、實際值及差異，不輸出環境變數或憑證。

|小隊|成員|模型|推理強度|
|---|---|---|---|
|Olympus|Zeus、Hephaestus、Themis、Cerberus、Asclepius|sonnet|high|
|Olympus|Apollo、Atlas、Hermes|sonnet|medium|
|Olympus|Daedalus|opus|high|
|Superbrain|Athena|opus|xhigh|
|Superbrain|Prometheus、Epimetheus|opus|high|

既有小隊可在 Agent 編輯頁依表設定 Model 和 Thinking level，或將上段與表格交給有管理權的 Agent 核對後套用。若原有模型由其他 Runtime 提供，請依[官方設定說明](https://multica.ai/docs/agents-create)先檢查供應商支援的組合。更新後重新匯出可能遺失自訂欄位，請保留來源 Markdown。

## Olympus 的 Matt Pocock Skills

透過 Multica 的外部 Skill URL 引用 [Matt Pocock Skills 固定版本](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581)。下表僅列新增技能。原有需求探索、Claude 模型及推理強度均保留。

|成員|技能來源|適用情境|
|---|---|---|
|Zeus|[codebase-design](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/codebase-design)、[research](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/research)|評估工作邊界及查證技術依賴。|
|Hermes|[domain-modeling](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/domain-modeling)、[research](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/research)|整理領域詞彙，追溯業務規則來源。|
|Daedalus|[codebase-design](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/codebase-design)、[domain-modeling](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/domain-modeling)、[research](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/research)|設計模組介面、整理 ADR 並驗證技術假設。|
|Apollo|[prototype](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/prototype)、[tdd](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/tdd)、[diagnosing-bugs](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/diagnosing-bugs)|用可丟棄原型驗證互動，測試驅動實作並重現缺陷。|
|Hephaestus|[codebase-design](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/codebase-design)、[tdd](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/tdd)、[diagnosing-bugs](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/diagnosing-bugs)|設計後端契約，以行為測試驗證修復。|
|Asclepius|[tdd](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/tdd)、[diagnosing-bugs](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/diagnosing-bugs)|先重現問題並補回歸測試，產品修正交原作者。|
|Themis|[code-review](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/code-review)、[codebase-design](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/codebase-design)|從規範與需求兩面審查差異，檢視模組邊界。|
|Cerberus|[code-review](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/code-review)、[research](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/research)|依權限規範與官方文件查核風險，只在原單記錄。|
|Atlas|[diagnosing-bugs](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/diagnosing-bugs)、[research](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/research)|定位 CI 與環境異常，核對供應商文件。|

新小隊匯入 Olympus 時，請讓匯入 Agent 解析每份成員檔的 skills 清單。相同 URL 只需匯入一次，再關聯到對應成員。既有小隊可在 Skills 選 Import from URL，使用表中的技能連結，並在各成員設定中新增關聯。若已有同名技能，先核對來源與版本，避免覆寫其他團隊的內容。驗收時核對 7 個外部技能、21 個外部關聯和 5 個需求探索關聯。

技能只在適合的任務中使用。Phase 1 維持唯讀分析，沒有文件寫入授權時把研究結果留在 Issue。TDD 不授予 QA 修改產品的權限。code-review 預期使用子代理，若 Runtime 不允許，分兩輪核對規範與需求，揭露未做獨立平行審查。通用程式碼審查無法涵蓋所有安全檢查。任何工具安裝、外部發布或基礎設施變更都須符合原有授權。
