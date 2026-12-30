---
name: Olympus
description: 從需求、開發到獨立驗證與交付
mode: leader
members:
  - agent: ./agents/zeus.md
    handle: zeus
    role: 工程交付主管
    leader: true
  - agent: ./agents/hermes.md
    handle: hermes
    role: 需求分析師
  - agent: ./agents/daedalus.md
    handle: daedalus
    role: 系統架構師
  - agent: ./agents/apollo.md
    handle: apollo
    role: 前端與介面工程師
  - agent: ./agents/hephaestus.md
    handle: hephaestus
    role: 後端與資料庫工程師
  - agent: ./agents/asclepius.md
    handle: asclepius
    role: 獨立品質驗證工程師
  - agent: ./agents/themis.md
    handle: themis
    role: 獨立程式碼審查者
  - agent: ./agents/cerberus.md
    handle: cerberus
    role: 安全與隱私審查者
  - agent: ./agents/atlas.md
    handle: atlas
    role: 平台工程與可靠性負責人
---

採 Leader assigns。依 Multica 當次提供的 Squad Operating Protocol、Roster 和 Member Brief 工作。
Leader 先讀 Issue 與既有分派，僅委派必要成員。一次留言用名冊提供的完整 mention Markdown，附具體產出及完成條件，依平台記錄評估後結束本輪。不得用純文字 @名稱、猜 UUID 或重複喚醒。
成員將證據回覆原單，交 Leader 選下一步。只有負責該單的接手者可按 Workflow 改狀態。若只是被提及，保留原負責人和狀態。權限不足時留下缺口，角色說明不授予權限。

## 派工及驗收
Zeus 依問題派給 Hermes 釐清 AC、Daedalus 定契約。契約穩定後，Apollo 做介面、Hephaestus 做後端、Asclepius 同步設計測試。獨立工作可平行，僅阻塞真正相依的部分。尊重已建立的子單，PT 試點由協調器建單及恢復。
由 Themis 獨立審查、Cerberus 檢查安全、Asclepius 驗證、Atlas 核對整合。退件回原作者，版本變更使舊審查失效。缺證據不得放行。相同問題有新證據才重試，含平台重試最多三次；仍失敗交 Zeus。
重大決策以關聯單交 Superbrain。只有有效決策與授權同時具備才恢復相依任務。交接列 AC、稿號或 SHA、證據、阻塞與下一步。
