# News publication monitoring / 新聞發佈監察

The `Check published morning and evening briefs` workflow independently checks
the public trading news index at 03:00 and 12:00 UTC each day. It verifies all
morning (05:00 ET) and evening (20:30 ET) editions due in the last seven dates,
with a 90-minute publishing grace period. America/New_York handles DST. GitHub
may delay scheduled Actions; this is detection, not a guaranteed real-time SLA.

每日 03:00 及 12:00 UTC，獨立 GitHub workflow 會檢查交易站最近七日已到期嘅
晨報（05:00 ET）及晚報（20:30 ET），容許 90 分鐘發佈時間；會按紐約夏令時間換算。
GitHub 排程可能延遲，所以呢項係漏報偵測，唔係即時服務保證。

Missing editions, HTTP failures, or an unrecognized index cause a failed Actions
run. Notification delivery follows the repository user's existing GitHub Actions
notification settings; no notification settings or external credentials are changed.
The workflow cannot inspect or resume ChatGPT automations. After a failure, check
the two automation enabled states, then archive commits and the publisher workflow.
Do not disable a recurring brief merely because that day's article already exists.

缺稿、HTTP 錯誤或索引解析失敗會令 Actions 報失敗。通知由使用者既有 GitHub
通知設定決定，程式唔會更改通知設定或使用額外憑證。檢查本身無法讀取或恢復
ChatGPT 排程；失敗後先查兩個 automation 是否啟用，再查 archive 及發佈流程。
當日文章已存在應安全跳過該次寫入，唔應停用持續排程。

Run manually with `gh workflow run news-freshness.yml` or locally with
`python scripts/check_news_freshness.py`. For incident replay, pass an aware
timestamp using `--now 2026-12-17T17:00:00-05:00`.

可用以上指令手動檢查；`--now` 用於重播指定時點嘅到期規則，唔會改動網站。
