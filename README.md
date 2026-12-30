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
