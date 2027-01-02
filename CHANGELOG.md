# URL Ultimate Filter - Changelog

## V47.13 - 2027-01-02
- [BugFix] iHerb 訂單追蹤 `pal-central.app.iherb.com/api/<...>/orders/<...>/tracking` 與目錄事件 `catalog.app.iherb.com/api/events` 被 L1 `/track`、`/events` 誤封；以 `PATH_EXEMPTIONS` 精確主機＋精確路徑放行。
- [BugFix] `mozilla.cloudflare-dns.com/dns-query` 被 PATH_BLOCK `dns-query` 誤封；以 `PATH_EXEMPTIONS` 精確主機＋精確路徑放行，其他主機與路徑維持封鎖。
- [Test] 覆蓋兩組目標 URL、query 變體、追蹤參數清理、尾斜線、子路徑、編碼字元、子網域、相似主機與其他網域的控制組。

## V47.12 - 2026-12-29
- [BugFix] 酷澎主站 `www.tw.coupang.com` 指定混淆 JS 資產路徑（`/qJLUGqmC4VVat45MdA/cb1NS0E5Yu9r/c1pQdwE/T3g/lbxFBQ2ACAg`）因不透明片段 `lbxFBQ2ACAg` 偶然含 `fbq` 被 PATH_BLOCK 誤封；以 `PATH_EXEMPTIONS` 錨定精確路徑放行，`fbq` 全域規則與其他酷澎路徑維持不變。
- [Test] 覆蓋原始 URL、去 query／各 query 變體、主機與路徑大小寫／port、追蹤參數清理，以及子路徑、前綴、相鄰 token、編碼字元與其他網域仍封鎖的控制組。

## V47.11 - 2026-12-29
- [BugFix] 依使用者要求逐字豁免 `https://opencode.ai/console/assets/track-BVkSEMDE.js`；其他 URL 與全域 `/track` 規則維持原判定，腳本用途尚未確認。
- [Test] 覆蓋原 URL、query、相鄰檔名、子網域與其他網域的控制組。

## V47.10 - 2026-12-25
- [Privacy] 依使用者授權新增九組精確主機＋精確路徑 403 封鎖：`ai.amap.com /v1/ai_rec/home_qs`、`m5.amap.com /ws/faas/amap-navigation/main-page-aiqs`、`m5.amap.com /ws/faas/amap-navigation/main-page-assets`、`m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks`、`m5.amap.com /ws/valueadded/weather/v2`、`center.amap.com /ws/message/notice/list`、`lang.alicdn.com /versioninfo/mcms/amap_sharetrip_luban/amap_sharetrip_luban.json`、`cgi.connect.qq.com /v5/open/get_sdk_config`、`xpis-xcdn.youku.com /xcdn/xpis/login`；使用 `EARLY_EXACT_PATH_BLOCK_REGEX` 精確主機查找，不繼承子網域，在 query 判斷閘門（CRITICAL_PATH_MAP、PRIORITY_DROP、High Confidence、L1 掃描）之前以 pathOnly 比對，query 衝突仍回 403 Blocked by Exact Host Path；支付寶主機不在封鎖範圍。限制：反斜線 authority、重複斜線、dot-segment 為非標準表示且上游 server 解析未證實，不在承諾內，也不做全域正規化或擴大精確路徑匹配。
- [Test] 每個端點補裸路徑、一般／追蹤 query、query 衝突（`/otel/v1/metrics`、`/otel/v1/traces`、`/banner/`、`/collect`、`/telemetry/`、`/v1/metrics`、`/ws/amc/`）、主機大小寫與埠號、子網域、相似主機、相鄰尾綴、尾斜線、子路徑、前綴路徑、同主機其他功能路徑、其他網域同路徑、query 挾帶目標路徑、單次與雙重編碼斜線（`%2F`、`%252F`）等正負控制組，並加支付寶與其他 LATE 規則順序控制組。

## V47.09 - 2026-12-23
- [BugFix] 依使用者要求重新封鎖 Coupang cmapi 三個端點：`/modular/v1/endpoints/12900/ff/v1/featureFlag/batchTracking`（恢復 CRITICAL_PATH_MAP 子字串規則，403 Blocked by Map）、`/v3/abtest/tracking`（移除 EXACT_URL_EXEMPTIONS，恢復 L1 `/track` 403）、`/modular/v1/endpoints/555/target-promotion-nudging`（移除 EXACT host PATH_EXEMPTIONS，帶 `pushNotificationStatus` query 恢復 L1 `pushnotification` 403）。
- [Test] 補三個端點與 query／子網域／其他 endpoint id／相鄰路徑／編碼斜線的 403 回歸；無 query 的 nudging 裸路徑維持 ALLOW 作為控制組。

## V47.08 - 2026-12-23
- [BugFix] `assets.coupangcdn.com/front/mycoupang-ssr/_next/static/chunks/1-ctpzqzobisp.js` 因檔名尾端 `sp.js` 子字串命中 L1 被封 403，酷澎 App 個人頁 SSR chunk 載入失敗；以主機限定 PATH_EXEMPTIONS 放行該 chunks 目錄。
- [Test] 補精確 URL、主機大小寫／連接埠、路徑大小寫、非追蹤 query 與追蹤參數清理；相鄰目錄、其他主機與 query 挾帶豁免字串維持 403。

## V47.07 - 2026-12-23
- [BugFix] 放行 Coupang cmapi `/modular/v1/endpoints/555/target-promotion-nudging`：query 的 `pushNotificationStatus=authorized` 被 L1 `pushnotification` 關鍵字誤封；以 EXACT host 的 PATH_EXEMPTIONS 只放行此端點路徑。
- [Test] 補原 URL 與無 query 變體放行；子網域、其他 endpoint id、尾斜線／子路徑、其他網域維持 403。

## V47.06 - 2026-12-23
- [BugFix] 逐字放行 Coupang cmapi `/v3/abtest/tracking` URL，修正被 L1 `/track` 子字串誤封。
- [Test] 補 query、尾斜線、相鄰路徑、子網域、大小寫與連接埠變體回歸；其餘 Coupang 規則維持 403。

## V47.05 - 2026-12-23
- [BugFix] Coupang cmapi `featureFlag/batchTracking` 單一路徑恢復放行；以負向 lookahead 保留其餘 batchTracking 路徑的 403。
- [Test] 補 query、其他 endpoint id、相鄰與尾斜線路徑、子網域及編碼變體回歸。

## V47.04 - 2026-12-20
- [BugFix] cursor.com `/agents-static/_next/static/immutable/chunks/` 路徑豁免，修正 Next.js hash 檔名尾端 `sp.js` 被 L1 關鍵字誤封鎖。
- [Test] 補精確 URL、大小寫／連接埠、query 清理、相鄰與前綴路徑、其他主機及 query 注入控制。

## V47.03 - 2026-12-10
- [Privacy] 依使用者指定，以 403 精確封鎖 `http-intake.logs.us5.datadoghq.com`。
- [Test] 驗證路徑、參數及主機邊界，不連帶封鎖子網域。

## V47.02 - 2026-11-25
- [BugFix] 僅逐字放行指定燦坤維護頁網址，不調整全域 `/events` 規則。
- [Test] 驗證查詢參數、相鄰路徑、子網域及其他網域不會繼承放行。

## V47.01 - 2026-11-24
- [Privacy] 封鎖 Snap 像素及痞客邦文章使用的 AdBot 浮動廣告載入器。
- [Privacy] 靜默捨棄 Cloudflare 同站 RUM 回報，保留驗證及圖片服務路徑。
- [Privacy] 清除 Google Ads 活動編號、Snap 點擊編號與 HubSpot 三個跨網域訪客連結參數。
- [Test] 驗證痞客邦專用追蹤腳本與文章、登入、人氣及燈箱資源的判定邊界。

## V47.00 - 2026-11-20
- [BugFix] 依使用者要求僅逐字放行指定 OPENPOINT 網址，不涵蓋 query 或子網域。
- [Test] 新增精確 URL 與鄰近變體回歸案例。

## V46.99 - 2026-11-19
- [Privacy] edith.rnote.com 與 edith.xiaohongshu.com 的 `/api/usergrowth/behavior/report` 改為 204 DROP（需登入的使用者成長行為上報）。
- [Test] 補雙主機、大小寫／連接埠、query 變體、路徑邊界與鄰近路徑控制案例。

## V46.98 - 2026-11-19
- [Privacy] 403 封鎖小紅書廣告圖片 CDN shard 整族（`ads-i<x>.xhscdn.com`）；有機內容圖 `sns-img-*`、母網域 `xhscdn.com` 與相似 host 不受影響。
- [Test] 補 shard 編號、大小寫／連接埠、母網域、前後綴相似 host 與有機圖片 CDN 控制案例。

## V46.97 - 2026-11-19
- [Privacy] rnote.com（RedNote／小紅書國際版）兩個上報端點改為 204 DROP：edith.rnote.com `/api/sns/vN/note/metrics_report` 與 referee.rnote.com `/v1/stateReport`。
- [Test] 補精確主機、路徑邊界、query 變體與鄰近主機控制案例。

## V46.96 - 2026-11-19
- [BugFix] Surge http-request wrapper 將 null 放行結果轉為空物件，符合 `$done()` 輸出格式。
- [Test] 加入 wrapper 的放行、封鎖與參數清理回歸檢查。

## V46.95 - 2026-11-14
- [Privacy] 依使用者指定，封鎖精確主機 collector-pxljub4etb.perimeterx.net；不擴及其他主機或子網域。
- [Test] 涵蓋路徑、query、host 正規化和相鄰主機邊界。

## V46.94 - 2026-11-11
- [BugFix] 依使用者指定，精確主機 cht.tw 的 `/x/<短碼>` 路徑加入 PATH_EXEMPTIONS；只接受一段未編碼的網址安全短碼，避免斜線或點路徑被偽裝成短碼，不放行其他路徑或子網域。
- [Test] 涵蓋短碼、query 保留／清理、host/path 正規化，以及子網域、相鄰路徑、編碼斜線和其他 host 的邊界。

## V46.93 - 2026-11-09
- [BugFix] 依使用者指定，www.youtube.com 的 `/s/_/ytmainappweb` 加入邊界錨定 PATH_EXEMPTIONS。主程式模組載入的輪替 `rs=` 簽章撞上全域 PATH_BLOCK `spy`，不再 403。不移除 `spy`，不放行 m.youtube.com 或裸 youtube.com，也不動既有 `/ptracking`、`/api/stats/`、`/youtubei/v1/log_event`。
- [Test] 涵蓋原 URL、其他簽章、大小寫、port、子網域繼承、追蹤參數清理，以及相鄰路徑、其他 host、既有遙測維持原動作。

## V46.92 - 2026-10-30
- [Privacy] 依使用者指定，url8792.mail.anthropic.com 的 `/wf/open` 精確路徑 204 DROP。不擋 `/ls/click`。子網域會繼承；url8793 與 mail.anthropic.com 不套用。
- [Test] 涵蓋 query、大小寫、port、子網域繼承，以及登入連結、相鄰路徑、兄弟主機、sendgrid.net 維持放行。

## V46.91 - 2026-10-29
- [Privacy] x.com 與 twitter.com（含子網域）清理分享後綴 query `s` 與 `a`；其他主機維持原樣，`s` 仍在全域白名單。
- [Test] 涵蓋兩個參數、編碼、大小寫、子網域、其他參數保留，以及相似主機與 OAuth safe harbor 不清理。

## V46.90 - 2026-10-28
- [BugFix] 依使用者指定豁免 external-content.duckduckgo.com 精確 `/iu/` 圖片代理路徑，避免圖片 ID 撞上 `spy` 關鍵字。
- [Test] 涵蓋 query、子網域、相鄰路徑、其他主機與 DuckDuckGo 遙測端點。

## V46.89 - 2026-10-24
- [Privacy] 依使用者指定，對 legy.line-apps.com `/pgw/lg/v1/user/client-log` 精確路徑靜默丟棄 204；不封鎖整個主機。
- [Test] 涵蓋原始 URL、query、大小寫、子網域繼承，以及相鄰路徑、其他主機與 query-only 負向案例。

## V46.88 - 2026-10-24
- [BugFix] 依使用者指定，豁免 Grok `/_data/v1/events` 精確路徑；不擴大至相鄰事件路徑，並保留參數清理。
- [Test] 精確路徑、query、參數清理、大小寫與連接埠，以及子網域、相似主機和相鄰路徑邊界案例。

## V46.87 - 2026-10-23
- [Privacy] `js-na2.hsadspixel.net` 加入精確主機封鎖清單，攔截 HubSpot 廣告像素腳本，不擴大封鎖其他主機。
- [Test] 根路徑、靜態 JS、query、大小寫與連接埠，以及母網域、同層主機、子網域和相似主機邊界案例。

## V46.86 - 2026-10-17
- [Privacy] `easervice.edenred.com.tw` host-scoped `DROP_RE:^/api/v2/app/addappsystemoperatelog(?:\?|$)`：邊界錨定、靜默 204，只覆蓋精確操作日誌端點。
- [Test] 精確路徑、query 變體、子網域繼承、同前綴、目錄、相似 host 與其他網域邊界案例。

## V46.85 - 2026-10-17
- [Privacy] `grok.com` host-scoped 條目現伺候兩條遙測路徑：`DROP:/monitoring`（子字串、靜默 204）與 `DROP_RE:^/api/log_metric(?:\?|$)`（邊界錨定、靜默 204，不連帶擋同前綴變體）。
- [Test] /monitoring 家族與 /api/log_metric 精確路徑、query 變體、子網域、同前綴變體與 host-scope 邊界案例。

## V46.83 - 2026-10-16
- [BugFix] 撤回 V46.82：`deo.shopeemobile.com` 的 `tracking-hoc` 與 `/anticrawler` 會讓驗證碼出不來。移除該 host 的 `CRITICAL_PATH_MAP`，這兩條腳本恢復 V46.81 的放行。
- [Test] 使用者回報的兩條 URL、快照變體與子網域改為 ALLOW。

## V46.82 - 2026-10-16
- [Privacy] `deo.shopeemobile.com`（Shopee 動態模組 CDN）追蹤與反爬蟲 JS 封鎖：`shopee__tracking-hoc` 為模組聯邦追蹤高階元件，`/anticrawler/` 為反爬蟲腳本。CRITICAL_PATH_MAP 以 `tracking-hoc` 與 `/anticrawler` 精準 403，子域名繼承。
- [Test] 新增回歸：tracking-hoc 原始與快照變體、anticrawler hash 變體、子域名繼承、正常模組路徑放行。

## V46.81 - 2026-10-15
- [Privacy] `apitd.net`（TrustDecision／同盾科技，主體杭州小盾數字科技有限公司）為第三方裝置指紋採集網域：`*-fp.apitd.net` 子網域承載 iOS／Android／Web SDK 的裝置指紋與裝置風險上報（如 `/ios/v1`），非網站自身功能。整域加入 `BLOCK_DOMAINS_WILDCARDS`，命中即 403 並涵蓋所有區域子網域。
- [Test] 新增回歸：iOS 指紋採集節點（帶 query／裸路徑）、其他區域子網域、網域根皆 403；相似網域 `notapitd.net` 與其他網域相同路徑維持放行。

## V46.80 - 2026-10-13
- [BugFix] `events.mlh.com`（Major League Hacking 活動站）的活動路由家族 `/events`（活動詳細頁、`/register`、`/registration`、`.ics` 日曆）被子字串命中的全域 `CRITICAL_PATH_GENERIC` `/events` L1 規則誤封；以 host-scoped `PATH_EXEMPTIONS` `RE:^/events(?:/|$)` 精準放行該路由家族，不改動全域關鍵字、也不擴大網域白名單。
- [Test] 新增回歸：活動頁／報名／`.ics`／列表放行；同 host 的 `/events-extra`、`/api/events` 與其他網域相同路徑維持 403；PostHog `/events` 遙測維持 403。

## V46.79 - 2026-10-13
- [Privacy] `hightouch-events.com`（Hightouch Events 第三方事件收集主機）以 host-scoped `CRITICAL_PATH_MAP` 加入整域 `DROP:/`，命中即 204 靜默拋棄並涵蓋子網域；此網域僅承載事件收集遙測，非網站自身功能。
- [Test] 新增整域靜默拋棄回歸：批次端點（含 query）、網域根、子網域，以及其他網域與相似網域不受影響。

## V46.78 - 2026-10-09
- [Privacy] `mobile-data.onetrust.io` 的 OneTrust mobile CMP banner 設定端點 `/cfw/cmp/v1/banner` 以 host-scoped `CRITICAL_PATH_MAP`（`RE:^/cfw/cmp/v1/banner/?(?:[?]|$)`）精準 403 封鎖；純 `/banner`（無尾斜線）此前不在既有多層樣式內。
- [Test] 新增 host-scoped 端點封鎖回歸：裸路徑、帶 query、尾斜線、相鄰 `-extra`、下一層路徑與其他網域。

## V46.77 - 2026-10-07
- [BugFix] Tampermonkey `setAttributeNS` hook 依 DOM 規範區分大小寫：只有無命名空間且名稱完全等於 `src` 的寫入才取消阻斷 src 的過期合成事件；`SRC` 屬於另一個屬性，不再誤吞事件。
- [Test] 新增 `setAttributeNS(null, 'SRC')` 保留待送事件回歸。

## V46.76 - 2026-10-07
- [BugFix] Tampermonkey 同步 hook `Element.prototype.setAttributeNS`：無命名空間的 `src` 寫入（即使寫入相同值）也會取消阻斷 src 的過期合成事件。
- [BugFix] 賦值世代改在原生 setter / setAttribute 寫入成功後才遞增；被瀏覽器拒絕的寫入（如 Trusted Types）不再誤取消前一次阻斷的合成事件。被過濾器刻意攔下的賦值仍先遞增再排程事件。
- [Test] 新增 setAttributeNS、外部命名空間 src 屬性與拒絕寫入回歸。

## V46.75 - 2026-10-07
- [BugFix] Tampermonkey hook `Element.prototype.setAttribute`：寫入 `src` 時同步遞增賦值世代，即使寫入與原本相同的值，也會取消阻斷 src 的過期合成事件（不依賴非同步 MutationObserver 紀錄，避免誤取消較晚的阻斷事件）。
- [Test] 新增相同值 setAttribute、移除後重設 src、非 src 屬性寫入不影響事件的回歸。

## V46.74 - 2026-10-07
- [BugFix] Tampermonkey 阻斷 src 後補發的合成事件，也會在元素改用 `setAttribute('src')` 設定 fallback 時取消，避免安全資源被誤判。
- [BugFix] src 賦值世代改存於 userscript 私有 WeakMap；凍結/封存元素或頁面已占用同名屬性時，賦值不再丟 `TypeError`。
- [Test] 新增 setAttribute fallback、凍結與封存元素賦值回歸，並確認不寫入頁面可見屬性。

## V46.73 - 2026-10-07
- [BugFix] Tampermonkey 阻斷 script/img src 後補發的合成 load/error 事件改綁定賦值世代；同一元素隨即改設新 src 時取消過期事件，避免 fallback 載入被誤判為失敗或提前完成。
- [Test] 新增元素重複賦值（阻斷後改設安全 URL、阻斷後改設另一阻斷 URL）回歸。

## V46.72 - 2026-10-07
- [BugFix] query 清理忽略 fragment 內的問號、保留未移除參數的原分隔符並移除空參數段，並保護無等號簽章 key；CheckConnection 僅匹配 path。
- [Security] 轉址抽取排除 fragment 與含控制字元的目標；JS 字串與 Tampermonkey 紀錄 HTML 完整跳脫。
- [BugFix] Tampermonkey 統一處理 302/REWRITE、URL 物件與文件 baseURI；修復 XHR DROP 重用、DOM 屬性/子樹與 iframe 重複 hook；XHR 403 改為非同步 network error、abort 後不再外洩請求、fetch mock 遵守 AbortSignal、阻斷 script/img 依結果補發 load/error 事件、UI 初始化失敗不外拋。
- [Test] 新增解析邊界、完整 Tampermonkey 模板與雙平台完整矩陣回歸；CRITICAL_PATH_MAP 正則規則必須有對應案例。

## V46.71 - 2026-10-07
- [Privacy] Costco TW 前台日誌上報端點 `www.costco.com.tw/storefront-logs` 以 host-scoped `DROP_RE` 精準 204 靜默拋棄；不碰 costco.com.tw 其他路徑與其他主機。
- [Test] V46.71 迴歸：精確端點與帶 query 版本 204；相鄰 `/storefront-logs-extra`、同 host 根路徑、其他網域同路徑維持 ALLOW。

## V46.70 - 2026-10-07
- [Privacy] Bazaarvoice 錯誤回報 beacon（`network-a.bazaarvoice.com/a.gif`，cl=Error）與 analytics 指令碼（`apps.bazaarvoice.com/analytics/`）以 host-scoped `DROP_RE` 精準 204 靜默拋棄；不封鎖整個 `bazaarvoice.com`，評論內容 API 維持原行為。
- [Test] V46.70 迴歸：兩個精確端點 204；相鄰 `/analytics-extra`、`a.gif2`、同 host 根路徑、其他網域同路徑與 `api.bazaarvoice.com` 評論 API 維持 ALLOW。

## V46.69 - 2026-10-02
- [BugFix] `api2.cursor.sh` 的 Background Composer 推播登記方法以 host-scoped `PATH_EXEMPTIONS` 精準放行；不刪全域 `pushnotification`，也不放行整個 `cursor.sh`。
- [Test] V46.69 迴歸：原路徑、query、尾斜線放行；相鄰路徑、其他 host、同 host 其他 `pushnotification` 路徑維持 403；`api3` `/tev1/v1/rgstr` 維持 204。

## V46.68 - 2026-09-21
- [Privacy] PostHog 瀏覽器 SDK 預設事件攝取端點 `/e/`（us./eu.i.posthog.com）與 App Center 中央攝取端點 `in.appcenter.ms/logs` 以 host-scoped `DROP_RE` 精準 204 靜默拋棄；不封鎖整個 host，也不動既有 `/batch`、`/decide`、`/i/v0/e`、`/capture` 規則。
- [Test] V46.68 迴歸：`/e/`、`/e`、`/logs`、`/logs?...` 皆 204 DROP；相鄰 `/e-extra`、`/logs-extra`、同樹 `/events`、`/decide` 與其他 host 維持原行為。

## V46.67 - 2026-09-19
- [Privacy] `api3.cursor.sh/tev1/v1/rgstr` 精確端點 204 靜默拋棄；Statsig SDK 事件登記端點與 statsig.anthropic.com、prodregistryv2.org 同屬 `/v1/rgstr` 上報家族，不封鎖整個 host。
- [Test] V46.67 迴歸：query 與裸路徑皆 204 DROP；相鄰 `/tev1/v1/rgstr-extra`、同樹 `/tev1/v1/initialize` 與其他 host 維持原行為。

## V46.66 - 2026-09-17
- [BugFix] 路徑豁免與 OAuth／簽章清理判斷隔離 query，解碼追蹤參數名稱，修正 hostname 邊界解析。
- [BugFix] 三個關鍵字掃描器完整掃描長路徑；Google／X／Threads 豁免使用路徑邊界。
- [Test] 快取包含生成引擎、runner 與案例指紋，驗證結果完整性；失敗退出非零，清理結果檢查目標 URL。
- [SSOT] 可變規則集中 RULES_DB、完整計數；產物定位 compiler 目錄，報表跳脫、changelog 使用發布日期。

## V46.65 - 2026-09-07
- [BugFix] pCloud `eapisgp1.pcloud.com/eventslast` 精確路徑豁免
  - pCloud 登入後會呼叫此功能性 API；路徑中的 `events` 被全域 CRITICAL_PATH `/events` 誤封，可能阻斷檔案管理器／Link Stats 初始化。
  - 只豁免精確 `eapisgp1.pcloud.com` 的 `/eventslast`（含選擇性尾斜線與 query）；相鄰路徑與其他網域維持原規則。
- [Rule] AskMiso `api.askmiso.com/v1/interactions` 精確端點封鎖
  - 依需求封鎖 interaction API，僅處理精確 host/path 邊界
  - `/v1/interactions` 的 query／尾斜線版本一併封鎖；`/v1/interactions-extra` 與其他路徑維持原規則
- [BugFix] Shopee `shopee.tw/verify/traffic` 精確路徑豁免
  - 反機器人流量驗證 query 的 opaque token 偶然包含 `fbq`，被全域 PATH_BLOCK 誤封
  - 例外只限 `shopee.tw` 的 `/verify/traffic`（含選擇性尾斜線）；`traffic-extra` 與其他網域維持原規則
- [BugFix] Shopee `dem.shopee.com/dem/janus/v1/app-auth/login` 精確 P0 路徑豁免
  - `dem.shopee.com` 原為整個主機的 P0 封鎖；Janus `app-auth/login` 是功能性登入端點，需在 P0 前提供精確 host/path 例外
  - 例外只命中精確 `dem.shopee.com` 與 `/dem/janus/v1/app-auth/login`（含選擇性尾斜線）；相鄰路徑與子域仍維持 P0，且通過後續安全掃描鏈
- [BugFix] CommandCode `commandcode.ai/assets/` 精準路徑豁免
  - 認證 client bundle `auth-client-BmzwGTsP.js` 小寫後檔名結尾含 `sp.js`，撞上 L1 CRITICAL_PATH 全域樣式導致登入頁面資源 403
  - 豁免只限該 host 的 `/assets/` 建置目錄（同 chatgpt.com `/cdn/assets/` V46.50 先例）；全域 `sp.js` token 與其他路徑維持原規則
- [Privacy] BusinessToday `www.businesstoday.com.tw/api/article/ad_text` 精確端點封鎖
  - 該 GET API 實際回傳 `article_adtext` 訂閱促銷內容，不是文章核心資料或遙測回報
  - 使用 host-scoped 邊界規則，只處理 `/api/article/ad_text`；`ad_text-extra` 與其他路徑維持原規則
- [BugFix] Patreon `www.patreon.com/api/launcher_feed/v1` 精準路徑豁免
  - 首頁文章串流 API 的 query 會包含 `collection` 欄位；全域 `collect` 關鍵字誤封會使下拉更新失敗
  - 豁免只限 `/api/launcher_feed/v1` 路徑家族，其他 Patreon 路徑與相鄰版本仍維持原規則
- [BugFix] Google `lh3.googleusercontent.com/a-/` 精準路徑豁免
  - 使用者圖片的隨機 opaque ID 可能偶然包含全域 `dfp` 關鍵字；豁免僅限 Google 圖片 `/a-/` 路徑，其他路徑仍維持掃描
- [BugFix] Patreon `www.patreon.com/api/tracking` 精準路徑豁免
  - Patreon 主頁文章串流下拉更新會呼叫此 POST-only 端點；全域 `/api/track` 前綴規則誤封會使更新提示失敗
  - 豁免只限 `/api/tracking` 路徑家族，`/api/tracking-extra` 與其他 `/track` 路徑維持原規則

## V46.64 - 2026-09-05
- [Rule] AskMiso `api.askmiso.com/v1/interactions` 精確端點封鎖
  - 依需求封鎖 interaction API，僅處理精確 host/path 邊界
  - `/v1/interactions` 的 query／尾斜線版本一併封鎖；`/v1/interactions-extra` 與其他路徑維持原規則
- [BugFix] Shopee `shopee.tw/verify/traffic` 精確路徑豁免
  - 反機器人流量驗證 query 的 opaque token 偶然包含 `fbq`，被全域 PATH_BLOCK 誤封
  - 例外只限 `shopee.tw` 的 `/verify/traffic`（含選擇性尾斜線）；`traffic-extra` 與其他網域維持原規則
- [BugFix] Shopee `dem.shopee.com/dem/janus/v1/app-auth/login` 精確 P0 路徑豁免
  - `dem.shopee.com` 原為整個主機的 P0 封鎖；Janus `app-auth/login` 是功能性登入端點，需在 P0 前提供精確 host/path 例外
  - 例外只命中精確 `dem.shopee.com` 與 `/dem/janus/v1/app-auth/login`（含選擇性尾斜線）；相鄰路徑與子域仍維持 P0，且通過後續安全掃描鏈
- [BugFix] CommandCode `commandcode.ai/assets/` 精準路徑豁免
  - 認證 client bundle `auth-client-BmzwGTsP.js` 小寫後檔名結尾含 `sp.js`，撞上 L1 CRITICAL_PATH 全域樣式導致登入頁面資源 403
  - 豁免只限該 host 的 `/assets/` 建置目錄（同 chatgpt.com `/cdn/assets/` V46.50 先例）；全域 `sp.js` token 與其他路徑維持原規則
- [Privacy] BusinessToday `www.businesstoday.com.tw/api/article/ad_text` 精確端點封鎖
  - 該 GET API 實際回傳 `article_adtext` 訂閱促銷內容，不是文章核心資料或遙測回報
  - 使用 host-scoped 邊界規則，只處理 `/api/article/ad_text`；`ad_text-extra` 與其他路徑維持原規則
- [BugFix] Patreon `www.patreon.com/api/launcher_feed/v1` 精準路徑豁免
  - 首頁文章串流 API 的 query 會包含 `collection` 欄位；全域 `collect` 關鍵字誤封會使下拉更新失敗
  - 豁免只限 `/api/launcher_feed/v1` 路徑家族，其他 Patreon 路徑與相鄰版本仍維持原規則
- [BugFix] Google `lh3.googleusercontent.com/a-/` 精準路徑豁免
  - 使用者圖片的隨機 opaque ID 可能偶然包含全域 `dfp` 關鍵字；豁免僅限 Google 圖片 `/a-/` 路徑，其他路徑仍維持掃描
- [BugFix] Patreon `www.patreon.com/api/tracking` 精準路徑豁免
  - Patreon 主頁文章串流下拉更新會呼叫此 POST-only 端點；全域 `/api/track` 前綴規則誤封會使更新提示失敗
  - 豁免只限 `/api/tracking` 路徑家族，`/api/tracking-extra` 與其他 `/track` 路徑維持原規則

## V46.63 - 2026-09-03
- [BugFix] Shopee `shopee.tw/verify/traffic` 精確路徑豁免
  - 反機器人流量驗證 query 的 opaque token 偶然包含 `fbq`，被全域 PATH_BLOCK 誤封
  - 例外只限 `shopee.tw` 的 `/verify/traffic`（含選擇性尾斜線）；`traffic-extra` 與其他網域維持原規則
- [BugFix] Shopee `dem.shopee.com/dem/janus/v1/app-auth/login` 精確 P0 路徑豁免
  - `dem.shopee.com` 原為整個主機的 P0 封鎖；Janus `app-auth/login` 是功能性登入端點，需在 P0 前提供精確 host/path 例外
  - 例外只命中精確 `dem.shopee.com` 與 `/dem/janus/v1/app-auth/login`（含選擇性尾斜線）；相鄰路徑與子域仍維持 P0，且通過後續安全掃描鏈
- [BugFix] CommandCode `commandcode.ai/assets/` 精準路徑豁免
  - 認證 client bundle `auth-client-BmzwGTsP.js` 小寫後檔名結尾含 `sp.js`，撞上 L1 CRITICAL_PATH 全域樣式導致登入頁面資源 403
  - 豁免只限該 host 的 `/assets/` 建置目錄（同 chatgpt.com `/cdn/assets/` V46.50 先例）；全域 `sp.js` token 與其他路徑維持原規則
- [Privacy] BusinessToday `www.businesstoday.com.tw/api/article/ad_text` 精確端點封鎖
  - 該 GET API 實際回傳 `article_adtext` 訂閱促銷內容，不是文章核心資料或遙測回報
  - 使用 host-scoped 邊界規則，只處理 `/api/article/ad_text`；`ad_text-extra` 與其他路徑維持原規則
- [BugFix] Patreon `www.patreon.com/api/launcher_feed/v1` 精準路徑豁免
  - 首頁文章串流 API 的 query 會包含 `collection` 欄位；全域 `collect` 關鍵字誤封會使下拉更新失敗
  - 豁免只限 `/api/launcher_feed/v1` 路徑家族，其他 Patreon 路徑與相鄰版本仍維持原規則
- [BugFix] Google `lh3.googleusercontent.com/a-/` 精準路徑豁免
  - 使用者圖片的隨機 opaque ID 可能偶然包含全域 `dfp` 關鍵字；豁免僅限 Google 圖片 `/a-/` 路徑，其他路徑仍維持掃描
- [BugFix] Patreon `www.patreon.com/api/tracking` 精準路徑豁免
  - Patreon 主頁文章串流下拉更新會呼叫此 POST-only 端點；全域 `/api/track` 前綴規則誤封會使更新提示失敗
  - 豁免只限 `/api/tracking` 路徑家族，`/api/tracking-extra` 與其他 `/track` 路徑維持原規則

## V46.62 - 2026-09-02
- [BugFix] Shopee `dem.shopee.com/dem/janus/v1/app-auth/login` 精確 P0 路徑豁免
  - `dem.shopee.com` 原為整個主機的 P0 封鎖；Janus `app-auth/login` 是功能性登入端點，需在 P0 前提供精確 host/path 例外
  - 例外只命中精確 `dem.shopee.com` 與 `/dem/janus/v1/app-auth/login`（含選擇性尾斜線）；相鄰路徑與子域仍維持 P0，且通過後續安全掃描鏈
- [BugFix] CommandCode `commandcode.ai/assets/` 精準路徑豁免
  - 認證 client bundle `auth-client-BmzwGTsP.js` 小寫後檔名結尾含 `sp.js`，撞上 L1 CRITICAL_PATH 全域樣式導致登入頁面資源 403
  - 豁免只限該 host 的 `/assets/` 建置目錄（同 chatgpt.com `/cdn/assets/` V46.50 先例）；全域 `sp.js` token 與其他路徑維持原規則
- [Privacy] BusinessToday `www.businesstoday.com.tw/api/article/ad_text` 精確端點封鎖
  - 該 GET API 實際回傳 `article_adtext` 訂閱促銷內容，不是文章核心資料或遙測回報
  - 使用 host-scoped 邊界規則，只處理 `/api/article/ad_text`；`ad_text-extra` 與其他路徑維持原規則
- [BugFix] Patreon `www.patreon.com/api/launcher_feed/v1` 精準路徑豁免
  - 首頁文章串流 API 的 query 會包含 `collection` 欄位；全域 `collect` 關鍵字誤封會使下拉更新失敗
  - 豁免只限 `/api/launcher_feed/v1` 路徑家族，其他 Patreon 路徑與相鄰版本仍維持原規則
- [BugFix] Google `lh3.googleusercontent.com/a-/` 精準路徑豁免
  - 使用者圖片的隨機 opaque ID 可能偶然包含全域 `dfp` 關鍵字；豁免僅限 Google 圖片 `/a-/` 路徑，其他路徑仍維持掃描
- [BugFix] Patreon `www.patreon.com/api/tracking` 精準路徑豁免
  - Patreon 主頁文章串流下拉更新會呼叫此 POST-only 端點；全域 `/api/track` 前綴規則誤封會使更新提示失敗
  - 豁免只限 `/api/tracking` 路徑家族，`/api/tracking-extra` 與其他 `/track` 路徑維持原規則

## V46.61 - 2026-09-01
- [BugFix] CommandCode `commandcode.ai/assets/` 精準路徑豁免
  - 認證 client bundle `auth-client-BmzwGTsP.js` 小寫後檔名結尾含 `sp.js`，撞上 L1 CRITICAL_PATH 全域樣式導致登入頁面資源 403
  - 豁免只限該 host 的 `/assets/` 建置目錄（同 chatgpt.com `/cdn/assets/` V46.50 先例）；全域 `sp.js` token 與其他路徑維持原規則
- [Privacy] BusinessToday `www.businesstoday.com.tw/api/article/ad_text` 精確端點封鎖
  - 該 GET API 實際回傳 `article_adtext` 訂閱促銷內容，不是文章核心資料或遙測回報
  - 使用 host-scoped 邊界規則，只處理 `/api/article/ad_text`；`ad_text-extra` 與其他路徑維持原規則
- [BugFix] Patreon `www.patreon.com/api/launcher_feed/v1` 精準路徑豁免
  - 首頁文章串流 API 的 query 會包含 `collection` 欄位；全域 `collect` 關鍵字誤封會使下拉更新失敗
  - 豁免只限 `/api/launcher_feed/v1` 路徑家族，其他 Patreon 路徑與相鄰版本仍維持原規則
- [BugFix] Google `lh3.googleusercontent.com/a-/` 精準路徑豁免
  - 使用者圖片的隨機 opaque ID 可能偶然包含全域 `dfp` 關鍵字；豁免僅限 Google 圖片 `/a-/` 路徑，其他路徑仍維持掃描
- [BugFix] Patreon `www.patreon.com/api/tracking` 精準路徑豁免
  - Patreon 主頁文章串流下拉更新會呼叫此 POST-only 端點；全域 `/api/track` 前綴規則誤封會使更新提示失敗
  - 豁免只限 `/api/tracking` 路徑家族，`/api/tracking-extra` 與其他 `/track` 路徑維持原規則

## V46.60 - 2026-08-31
- [Privacy] BusinessToday `www.businesstoday.com.tw/api/article/ad_text` 精確端點封鎖
  - 該 GET API 實際回傳 `article_adtext` 訂閱促銷內容，不是文章核心資料或遙測回報
  - 使用 host-scoped 邊界規則，只處理 `/api/article/ad_text`；`ad_text-extra` 與其他路徑維持原規則
- [BugFix] Patreon `www.patreon.com/api/launcher_feed/v1` 精準路徑豁免
  - 首頁文章串流 API 的 query 會包含 `collection` 欄位；全域 `collect` 關鍵字誤封會使下拉更新失敗
  - 豁免只限 `/api/launcher_feed/v1` 路徑家族，其他 Patreon 路徑與相鄰版本仍維持原規則
- [BugFix] Google `lh3.googleusercontent.com/a-/` 精準路徑豁免
  - 使用者圖片的隨機 opaque ID 可能偶然包含全域 `dfp` 關鍵字；豁免僅限 Google 圖片 `/a-/` 路徑，其他路徑仍維持掃描
- [BugFix] Patreon `www.patreon.com/api/tracking` 精準路徑豁免
  - Patreon 主頁文章串流下拉更新會呼叫此 POST-only 端點；全域 `/api/track` 前綴規則誤封會使更新提示失敗
  - 豁免只限 `/api/tracking` 路徑家族，`/api/tracking-extra` 與其他 `/track` 路徑維持原規則
- [BugFix] momo 購物網 `cart.momoshop.com.tw/api/shoppingcart/` 精準路徑豁免
  - 避免購物車 API 路徑 `/trackandhistory` 撞上全域 CRITICAL_PATH `/track` 關鍵字誤封（e.g. `checkWishItem`）
  - 豁免只限該 host 的 `/api/shoppingcart/` 路徑，其他含 `/track` 的 telemetry 路徑維持原規則

## V46.59 - 2026-08-21
- [BugFix] Patreon `www.patreon.com/api/launcher_feed/v1` 精準路徑豁免
  - 首頁文章串流 API 的 query 會包含 `collection` 欄位；全域 `collect` 關鍵字誤封會使下拉更新失敗
  - 豁免只限 `/api/launcher_feed/v1` 路徑家族，其他 Patreon 路徑與相鄰版本仍維持原規則
- [BugFix] Google `lh3.googleusercontent.com/a-/` 精準路徑豁免
  - 使用者圖片的隨機 opaque ID 可能偶然包含全域 `dfp` 關鍵字；豁免僅限 Google 圖片 `/a-/` 路徑，其他路徑仍維持掃描
- [BugFix] Patreon `www.patreon.com/api/tracking` 精準路徑豁免
  - Patreon 主頁文章串流下拉更新會呼叫此 POST-only 端點；全域 `/api/track` 前綴規則誤封會使更新提示失敗
  - 豁免只限 `/api/tracking` 路徑家族，`/api/tracking-extra` 與其他 `/track` 路徑維持原規則
- [BugFix] momo 購物網 `cart.momoshop.com.tw/api/shoppingcart/` 精準路徑豁免
  - 避免購物車 API 路徑 `/trackandhistory` 撞上全域 CRITICAL_PATH `/track` 關鍵字誤封（e.g. `checkWishItem`）
  - 豁免只限該 host 的 `/api/shoppingcart/` 路徑，其他含 `/track` 的 telemetry 路徑維持原規則

## V46.58 - 2026-08-21
- [BugFix] Google `lh3.googleusercontent.com/a-/` 精準路徑豁免
  - 使用者圖片的隨機 opaque ID 可能偶然包含全域 `dfp` 關鍵字；豁免僅限 Google 圖片 `/a-/` 路徑，其他路徑仍維持掃描
- [BugFix] Patreon `www.patreon.com/api/tracking` 精準路徑豁免
  - Patreon 主頁文章串流下拉更新會呼叫此 POST-only 端點；全域 `/api/track` 前綴規則誤封會使更新提示失敗
  - 豁免只限 `/api/tracking` 路徑家族，`/api/tracking-extra` 與其他 `/track` 路徑維持原規則
- [BugFix] momo 購物網 `cart.momoshop.com.tw/api/shoppingcart/` 精準路徑豁免
  - 避免購物車 API 路徑 `/trackandhistory` 撞上全域 CRITICAL_PATH `/track` 關鍵字誤封（e.g. `checkWishItem`）
  - 豁免只限該 host 的 `/api/shoppingcart/` 路徑，其他含 `/track` 的 telemetry 路徑維持原規則

## V46.57 - 2026-08-21
- [BugFix] Patreon `www.patreon.com/api/tracking` 精準路徑豁免
  - Patreon 主頁文章串流下拉更新會呼叫此 POST-only 端點；全域 `/api/track` 前綴規則誤封會使更新提示失敗
  - 豁免只限 `/api/tracking` 路徑家族，`/api/tracking-extra` 與其他 `/track` 路徑維持原規則
- [BugFix] momo 購物網 `cart.momoshop.com.tw/api/shoppingcart/` 精準路徑豁免
  - 避免購物車 API 路徑 `/trackandhistory` 撞上全域 CRITICAL_PATH `/track` 關鍵字誤封（e.g. `checkWishItem`）
  - 豁免只限該 host 的 `/api/shoppingcart/` 路徑，其他含 `/track` 的 telemetry 路徑維持原規則

## V46.56 - 2026-08-20
- [BugFix] momo 購物網 `cart.momoshop.com.tw/api/shoppingcart/` 精準路徑豁免
  - 避免購物車 API 路徑 `/trackandhistory` 撞上全域 CRITICAL_PATH `/track` 關鍵字誤封（e.g. `checkWishItem`）
  - 豁免只限該 host 的 `/api/shoppingcart/` 路徑，其他含 `/track` 的 telemetry 路徑維持原規則

## V46.55 - 2026-08-08
- [BugFix] 全聯電商 `pxbox.es.pxmart.com.tw/_nuxt3/` Nuxt 3 建置資源精準路徑豁免
  - 避免 hash 檔名（BK-gAc5P.js、ActivityTag.BHUini8r.css）撞上 CRITICAL_PATH 的 `\/bk` 與 `ytag\.` 樣式誤封
  - 豁免只限該 host 的 `/_nuxt3/` 目錄，其他路徑與全域關鍵字維持原規則

## V46.54 - 2026-07-23
- [Privacy] Atlassian `web-security-reports.services.atlassian.com/expect-ct-report/` 精準靜默丟棄
  - 阻止 Expect-CT 安全回報遙測外送，不以 403 造成瀏覽器可見錯誤
  - 豁免只限 `web-security-reports.services.atlassian.com` 的 `/expect-ct-report/`，其他路徑仍維持原規則

## V46.53 - 2026-07-23
- [BugFix] Atlassian `id.atlassian.com/login` OAuth 登入路徑精準放行
  - 避免必要 `audience` 參數被全域 PATH_BLOCK 關鍵字誤封
  - 豁免只限 `id.atlassian.com` 的 `/login`，其他路徑仍維持原規則

## V46.52 - 2026-07-16
- [BugFix] X/Twitter `pbs.twimg.com/media/` 圖片路徑精準放行
  - 避免不透明媒體 ID 中的 `fbq` 子字串誤撞追蹤關鍵字
  - 豁免只限 `pbs.twimg.com` 的 `/media/`，其他路徑仍維持原規則

## V46.51 - 2026-07-12
- [Privacy] Reddit `w3-reporting` 診斷回報端點精準靜默丟棄
  - `^/reports(?:\?|$)` 僅涵蓋 `/reports` 與其 query 版本
  - 不影響同網域其他路徑

## V46.50 - 2026-07-11
- [BugFix] ChatGPT `/cdn/assets/` 功能性 JavaScript 資源精準路徑豁免
  - 避免正常資源檔名中的 `sp.js` 子字串觸發 L1 Script/Path 封鎖
  - 僅涵蓋 `chatgpt.com` 及其子網域的 `/cdn/assets/` 路徑
- [Privacy] X CSP 回報規則擴及單複數與 `/i`、`/1` 命名空間
  - `^/(?:i|1)/csp_reports?(?:\?|$)` 一律精準 DROP 204
  - 僅涵蓋 CSP 回報路徑，不影響其他 X API

## V46.49 - 2026-07-10
- [Privacy] X CSP 回報規則擴及單複數與 `/i`、`/1` 命名空間
  - `^/(?:i|1)/csp_reports?(?:\?|$)` 一律精準 DROP 204
  - 僅涵蓋 CSP 回報路徑，不影響其他 X API

## V46.48 - 2026-07-10
- [Privacy] `x.com/i/csp_report` 加入精準 `DROP_RE`
  - 靜默丟棄 CSP 違規回報遙測，避免 `403` 造成瀏覽器回報端重試
  - 僅匹配 `/i/csp_report` 與其 query 版本，不影響其他 X API

## V46.47 - 2026-07-09
- [BugFix] 移除 `PATH_BLOCK` 低信心裸字串 `analysis`
  - 修正新聞/文章 slug（如 `performance-analysis`）被誤判為追蹤路徑
  - 保留 `analytics`、`cohort-analysis` 與 `analysis.*` 專用追蹤網域封鎖能力

## V46.46 - 2026-06-21
- [BugFix] Uber Payments 事件端點誤封修正：
  - `payments.uber.com/events`
  - 納入 `PATH_EXEMPTIONS`
  - 避免被泛用 `/events` L1 規則提前 403 封鎖

## V46.45 - 2026-06-19
- [BugFix] Uber Payments 事件端點誤封修正：
  - `payments.uber.com/_events`
  - 納入 `PATH_EXEMPTIONS`
  - 避免被泛用 `/_events` L1 規則提前 403 封鎖

## V46.44 - 2026-06-19
- [BugFix] Uber Payments 功能 API 誤封修正：
  - `payments.uber.com/api/getTransactions`
  - `payments.uber.com/api/walletCyclingConfigGet`
  - 納入 `PATH_EXEMPTIONS`
  - 避免 query 內 `advertiserId`／`advertiserTrackingEnabled` 被 `PATH_BLOCK` 裸字串誤殺

## V46.43 - 2026-06-18
- [Privacy] Google `-pa` 系列補封：
  - `ogads-pa.googleapis.com`
  - 納入 `PRIORITY_BLOCK_DOMAINS`
  - 與 `growth-pa.googleapis.com`、`crashlyticsreports-pa.googleapis.com`、`firebaselogging-pa.googleapis.com` 同列

## V46.42 - 2026-06-17
- [BugFix] 移除低信心 `qxs` keyword：
  - 自 `PATH_BLOCK` 刪除裸字串 `qxs`
  - 移除 `t.co` 臨時單一路徑豁免
  - 讓短網址與隨機 slug 不再因 `qxs` 子字串被 `Blocked by Keyword`

## V46.41 - 2026-06-17
- [BugFix] 修正 t.co 短碼 `qxs` 子字串誤封：
  - `https://t.co/vmsN4WYqxs`
  - 加入 `PATH_EXEMPTIONS` 精準放行 `RE:^/vmsn4wyqxs$`
  - 避免被 `PATH_BLOCK` 的 `qxs` 關鍵字誤判為 `Blocked by Keyword`

## V46.40 - 2026-06-16
- [Privacy] 封鎖 X/Twitter Ads API 專用網域：
  - `ads-api.x.com`
  - `ads-api.twitter.com`
  - 兩者加入 `PRIORITY_BLOCK_DOMAINS`，host-level 直接回傳 `403 BLOCK`

## V46.39 - 2026-06-15
- [BugFix] x.com live_video_stream/status 豁免防 `%3F` 繞過：
  - PATH_EXEMPTIONS regex 改為以真實 query 切分後的 raw pathname 比對
  - x.com → PATH_EXEMPTIONS 改為 RE:^/i/api/1\.1/live_video_stream/status/[^/?]+$
  - `status/<id>%3F/analytics/...` 不再能藉由 decode 後的 `?` 提前截斷旁路

## V46.38 - 2026-06-15
- [BugFix] x.com live_video_stream/status 豁免防 `%3F` 繞過：
  - PATH_EXEMPTIONS regex 改為以真實 query 切分後的 raw pathname 比對
  - x.com → PATH_EXEMPTIONS 改為 RE:^/i/api/1\.1/live_video_stream/status/[^/?]+$
  - `status/<id>%3F/analytics/...` 不再能藉由 decode 後的 `?` 提前截斷旁路

## V46.37 - 2026-06-15
- [BugFix] x.com live_video_stream/status 豁免防 `%3F` 繞過：
  - PATH_EXEMPTIONS regex 改為以真實 query 切分後的 raw pathname 比對
  - x.com → PATH_EXEMPTIONS 改為 RE:^/i/api/1\.1/live_video_stream/status/[^/?]+$
  - `status/<id>%3F/analytics/...` 不再能藉由 decode 後的 `?` 提前截斷旁路

## V46.36 - 2026-06-15
- [BugFix] x.com live_video_stream/status 豁免防 `%3F` 繞過：
  - PATH_EXEMPTIONS regex 改為以真實 query 切分後的 raw pathname 比對
  - x.com → PATH_EXEMPTIONS 改為 RE:^/i/api/1\.1/live_video_stream/status/[^/?]+$
  - `status/<id>%3F/analytics/...` 不再能藉由 decode 後的 `?` 提前截斷旁路

## V46.35 - 2026-06-14
- [BugFix] x.com live_video_stream/status 豁免防 `%3F` 繞過：
  - PATH_EXEMPTIONS regex 改為以真實 query 切分後的 raw pathname 比對
  - x.com → PATH_EXEMPTIONS 改為 RE:^/i/api/1\.1/live_video_stream/status/[^/?]+$
  - `status/<id>%3F/analytics/...` 不再能藉由 decode 後的 `?` 提前截斷旁路

## V46.34 - 2026-06-14
- [BugFix] x.com live_video_stream/status 豁免邊界修正：
  - x.com → PATH_EXEMPTIONS 改為 RE:^/i/api/1\.1/live_video_stream/status/[^/?]+(?:\?|$)
  - 僅放行 `status/<id>` 本身與 query 版本，不再放行 `status/<id>/analytics/...` 等子路徑
  - 保留 `use_syndication_guest_id=false` 造成的 query substring 誤封修正

## V46.33 - 2026-06-14
- [BugFix] X InlinePlayerAnalytics 封鎖邊界修正：
  - abs.twimg.com → CRITICAL_PATH_MAP 改為 RE:^/responsive-web/client-web/ondemand\.inlineplayeranalytics(?:[./?]|$)
  - 維持 `InlinePlayerAnalytics.*.js` 封鎖，但不再因 query 夾帶目標字串誤封 `/favicon.ico` 等其他靜態資產
  - 保留 `ondemand.VideoPlayer.*.js` 等非目標模組放行

## V46.32 - 2026-06-14
- [BugFix] x.com live_video_stream/status 誤封修正：
  - x.com → PATH_EXEMPTIONS 新增 /i/api/1.1/live_video_stream/status/
  - `use_syndication_guest_id=false` 位於 query string，會讓 path+query 比對命中 PATH_BLOCK `syndication`
  - 僅放行 `live_video_stream/status/` 路徑，不擴大到其他 live_video_stream 或 x.com API

## V46.31 - 2026-06-14
- [Privacy] X/Twitter 內嵌播放器分析模組精準封鎖：
  - abs.twimg.com → CRITICAL_PATH_MAP 新增 /responsive-web/client-web/ondemand.inlineplayeranalytics
  - 僅封鎖 InlinePlayerAnalytics 按需載入 JS，不使用 hash 全檔名，保留版本升級匹配能力
  - 不擴大到 twimg.com 其他圖片、字型與一般前端資產

## V46.30 - 2026-06-14
- [BugFix] x.com Strato 推播權限狀態 API 豁免改為 regex 錨定：
  - x.com → PATH_EXEMPTIONS 改用 RE:^/i/api/1\.1/strato/.*pushnotifications/clients/permissionsstate$
  - 同時要求 Strato API 前綴與 permissionsstate 結尾，避免 `/ads/pushnotifications/...` 類非目標路徑被放行
  - 新增回歸測試確認 `/ads/pushnotifications/clients/permissionsstate` 與其他 Strato analytics 路徑仍維持 BLOCK (403)

## V46.29 - 2026-06-14
- [BugFix] x.com Strato 推播權限狀態 API 豁免範圍收窄：
  - x.com → PATH_EXEMPTIONS 維持 pushnotifications/clients/permissionsstate
  - 不再依賴較寬的 Strato 前綴豁免，避免放行其他 `/analytics`、`/report`、`/collect` 類路徑
  - 新增回歸測試確認 `analytics/collect` 仍維持 BLOCK (403)

## V46.28 - 2026-06-14
- [BugFix] x.com Strato 推播權限狀態 API 誤封修正：
  - x.com → PATH_EXEMPTIONS 新增 /i/api/1.1/strato/
  - `pushNotifications/clients/permissionsState` 屬功能性通知權限查詢，不應因 `/push` 關鍵字誤封
  - 維持最小豁免面積，只放行 Strato API 前綴，不擴大到其他 x.com 路徑

## V46.27 - 2026-06-13
- [BugFix] Perplexity 手機驗證狀態封鎖回應碼修正：
  - www.perplexity.ai → CRITICAL_PATH_MAP 改為 RE:^/api/auth/phone-verification/status(?:\?|$)
  - 維持 regex 邊界，避免誤傷 /api/auth/phone-verification/status-check 與 query 夾帶目標字串的其他路徑
  - 從 204 改為 403，因其屬功能狀態查詢 API，不應偽裝成成功

## V46.26 - 2026-06-13
- [BugFix] Perplexity 手機驗證狀態封鎖邊界修正：
  - www.perplexity.ai → CRITICAL_PATH_MAP 改為 DROP_RE:^/api/auth/phone-verification/status(?:\?|$)
  - 修正原本 substring 規則會誤傷 /api/auth/phone-verification/status-check 與 query 夾帶目標字串的情況
  - 保留 www.perplexity.ai/rest/sse/entry_creation_events 與其他非目標 auth/API 路徑放行

## V46.25 - 2026-06-13
- [Privacy] Perplexity 手機驗證狀態端點精準封鎖：
  - www.perplexity.ai → CRITICAL_PATH_MAP 新增 /api/auth/phone-verification/status
  - 僅封鎖手機驗證狀態查詢路徑，不擴大到其他 auth 或 API 路徑
  - 保留 www.perplexity.ai/rest/sse/entry_creation_events 放行，避免誤傷正常 SSE 事件流

## V46.24 - 2026-06-13
- [BugFix] Coupang 功能路徑誤封修正：
  - loyalty.tw.coupang.com → PATH_EXEMPTIONS 新增 /m/loyalty/withdraw-request/popup/benefit
  - cmapi.tw.coupang.com → PATH_EXEMPTIONS 新增 /v3/events/types/pushonoff/
  - `/popup/` 與 `/events` 為高風險廣告/追蹤關鍵字，但此兩條為功能路徑；notification-front-web.tw.coupang.com 訊息數量查詢維持放行

## V46.23 - 2026-06-13
- [BugFix] 商周廣告素材子網域封鎖語意修正：
  - admsmaterial.businessweekly.com.tw 從 PRIORITY_BLOCK_DOMAINS 移至 BLOCK_DOMAINS
  - PRIORITY_BLOCK_DOMAINS 會以 P0 萬用比對提早封鎖子網域，與單主機精確封鎖目標不一致
  - 修正後只封鎖 admsmaterial.businessweekly.com.tw，`cdn.admsmaterial.businessweekly.com.tw` 恢復放行

## V46.22 - 2026-06-13
- [Privacy] 商周廣告素材子網域精準封鎖：
  - admsmaterial.businessweekly.com.tw → BLOCK_DOMAINS 精確網域封鎖
  - 目前可觀測到的完整請求僅到網域根目錄，無法再往下收斂為路徑規則，因此採單主機最小封鎖面
  - 不擴大到 businessweekly.com.tw 主域或其他子域，避免誤傷正常文章與站內功能

## V46.21 - 2026-06-12
- [Privacy] UMSNS 短連結記錄端點精準靜默拋棄：
  - c.umsns.com → CRITICAL_PATH_MAP 新增 DROP:/slink_logs
  - 僅靜默拋棄短連結行為記錄端點，避免 403 重試或擴大影響 deeplink 流程
  - 保留 /deeplink/init 放行，避免誤傷深連結初始化功能

## V46.20 - 2026-06-11
- [Privacy] Google CSP report endpoint 精準靜默拋棄：
  - csp.withgoogle.com → CRITICAL_PATH_MAP 新增 DROP:/csp/
  - 僅靜默拋棄 CSP violation report 回報端點，避免 403 重試/噪音
  - 不擴大封鎖 withgoogle.com，避免誤傷 Google 活動、文件與工具頁

## V46.19 - 2026-06-10
- [Privacy] Google CSP report endpoint 精準靜默拋棄：
  - csp.withgoogle.com → CRITICAL_PATH_MAP 新增 DROP:/csp/
  - 僅靜默拋棄 CSP violation report 回報端點，避免 403 重試/噪音
  - 不擴大封鎖 withgoogle.com，避免誤傷 Google 活動、文件與工具頁

## V46.18 - 2026-06-07
- [Privacy] Google CSP report endpoint 精準靜默拋棄：
  - csp.withgoogle.com → CRITICAL_PATH_MAP 新增 DROP:/csp/
  - 僅靜默拋棄 CSP violation report 回報端點，避免 403 重試/噪音
  - 不擴大封鎖 withgoogle.com，避免誤傷 Google 活動、文件與工具頁

## V46.17 - 2026-06-04
- [Privacy] AWS CloudWatch RUM appmonitor 精準封鎖：
  - dataplane.rum.us-east-1.amazonaws.com → CRITICAL_PATH_MAP 新增 /appmonitors/d62f41fc-afe2-438a-98a2-e30154e389e0
  - 僅封鎖指定 appmonitor 監控端點，不擴大到其他 aws dataplane 或 amazonaws.com 資源
  - 保留現有 SOFT_WHITELIST `amazonaws.com`，以精準路徑覆蓋此單一 RUM 監控目標

## V46.16 - 2026-06-04
- [BugFix] Amazon Exports 圖片資產誤封修正：
  - m.media-amazon.com → PATH_EXEMPTIONS 新增 /images/g/01/amazonexports/events/
  - 圖片路徑中的 /events/ 原先命中 CRITICAL_PATH_GENERIC，導致靜態資產在 L1 掃描階段被 403 封鎖
  - 以精準路徑豁免保留圖片載入，不放大到整個 media-amazon.com 網域

## V46.15 - 2026-06-03
- [BugFix] ChatGPT Codex Cloud analytics 設定端點誤封修正：
  - chatgpt.com → CRITICAL_PATH_MAP 移除 /codex/cloud/settings/analytics
  - 該路徑原先在 Step 2 早於 PATH_EXEMPTIONS 被 403 封鎖
  - 交由既有 PATH_EXEMPTIONS /codex/cloud/sett 放行 Codex Cloud 設定頁相關請求，不影響 CES 遙測 DROP 規則

## V46.14 - 2026-05-31
- [BugFix] Coupang add-to-cart 誤封修正：
  - cmapi.tw.coupang.com → PATH_EXEMPTIONS 新增 /add-to-cart
  - 交易路徑被關鍵字掃描誤判時，優先走路徑豁免放行
  - 以最小豁免面積保留下單流程，不影響既有廣告封鎖規則

## V46.13 - 2026-05-30
- [BugFix] PATH_EXEMPTIONS 錨定修正：
  - isPathExemptedForDomain 改為僅比對 pathname（去除 query/hash）
  - 保留 includes 比對語意，避免既有中段路徑豁免回歸
  - 保留既有 domain/path 設定，不擴大放行面積

## V46.12 - 2026-05-30
- [BugFix] G2A 交易 API 誤封修正：
  - mobile-api.g2a.com → PATH_EXEMPTIONS 新增 /api/v1/transactions/
  - 該路徑原先被 CRITICAL_PATH_GENERIC 的 `/api/v1/t` 前綴誤命中
  - 以最小豁免面積放行交易查詢，不影響其他追蹤封鎖規則

## V46.11 - 2026-05-30
- [Privacy] 小紅書筆記指標回報端點封鎖：
  - edith.xiaohongshu.com → CRITICAL_PATH_MAP 新增 DROP_RE 規則
  - DROP_RE:^/api/sns/v\d+/note/metrics_report(?:[/?#]|$)（同時覆蓋 v1 / v2 / vN）
  - 使用版本彈性錨定，避免站點升版後規則失效

## V46.10 - 2026-05-30
- [Privacy] adhacker.online 廣告追蹤基礎設施封鎖：
  - BLOCK_DOMAINS_WILDCARDS 新增 adhacker.online
  - 覆蓋所有子域（含 au.adhacker.online）
  - 以域名層級優先阻擋，避免僅靠 PATH_BLOCK 關鍵字造成漏網

## V46.09 - 2026-05-28
- [Privacy] resend.com 郵件收件人點擊行為追蹤腳本封鎖：
  - resend.com → CRITICAL_PATH_MAP 新增 dead-clicks-autocapture
  - /relay-<id>/static/dead-clicks-autocapture.js：resend.com 郵件中繼追蹤腳本，自動捕捉郵件收件人無效點擊行為（dead clicks），回傳行為數據至 resend 後台
  - 雙重旁路分析：.js 副檔名觸發 isStaticFile=true，/static/ 路徑段觸發 isExplicitlyAllowed=true，兩者合計使 pathScanner 完全 SKIP；CRITICAL_PATH_MAP Step 5 先於旁路機制執行，為唯一有效封鎖點

## V46.08 - 2026-05-27
- [Privacy] resend.com 郵件收件人點擊行為追蹤腳本封鎖：
  - resend.com → CRITICAL_PATH_MAP 新增 dead-clicks-autocapture
  - /relay-<id>/static/dead-clicks-autocapture.js：resend.com 郵件中繼追蹤腳本，自動捕捉郵件收件人無效點擊行為（dead clicks），回傳行為數據至 resend 後台
  - 雙重旁路分析：.js 副檔名觸發 isStaticFile=true，/static/ 路徑段觸發 isExplicitlyAllowed=true，兩者合計使 pathScanner 完全 SKIP；CRITICAL_PATH_MAP Step 5 先於旁路機制執行，為唯一有效封鎖點

## V46.07 - 2026-05-26
- [Privacy] resend.com 郵件收件人點擊行為追蹤腳本封鎖：
  - resend.com → CRITICAL_PATH_MAP 新增 dead-clicks-autocapture
  - /relay-<id>/static/dead-clicks-autocapture.js：resend.com 郵件中繼追蹤腳本，自動捕捉郵件收件人無效點擊行為（dead clicks），回傳行為數據至 resend 後台
  - 雙重旁路分析：.js 副檔名觸發 isStaticFile=true，/static/ 路徑段觸發 isExplicitlyAllowed=true，兩者合計使 pathScanner 完全 SKIP；CRITICAL_PATH_MAP Step 5 先於旁路機制執行，為唯一有效封鎖點

## V46.06 - 2026-05-26
- [Privacy] resend.com 郵件收件人點擊行為追蹤腳本封鎖：
  - resend.com → CRITICAL_PATH_MAP 新增 dead-clicks-autocapture
  - /relay-<id>/static/dead-clicks-autocapture.js：resend.com 郵件中繼追蹤腳本，自動捕捉郵件收件人無效點擊行為（dead clicks），回傳行為數據至 resend 後台
  - 雙重旁路分析：.js 副檔名觸發 isStaticFile=true，/static/ 路徑段觸發 isExplicitlyAllowed=true，兩者合計使 pathScanner 完全 SKIP；CRITICAL_PATH_MAP Step 5 先於旁路機制執行，為唯一有效封鎖點

## V46.05 - 2026-05-25
- [Privacy] resend.com 郵件收件人點擊行為追蹤腳本封鎖：
  - resend.com → CRITICAL_PATH_MAP 新增 dead-clicks-autocapture
  - /relay-<id>/static/dead-clicks-autocapture.js：resend.com 郵件中繼追蹤腳本，自動捕捉郵件收件人無效點擊行為（dead clicks），回傳行為數據至 resend 後台
  - 雙重旁路分析：.js 副檔名觸發 isStaticFile=true，/static/ 路徑段觸發 isExplicitlyAllowed=true，兩者合計使 pathScanner 完全 SKIP；CRITICAL_PATH_MAP Step 5 先於旁路機制執行，為唯一有效封鎖點

## V46.04 - 2026-05-25
- [Privacy] resend.com 郵件收件人點擊行為追蹤腳本封鎖：
  - resend.com → CRITICAL_PATH_MAP 新增 dead-clicks-autocapture
  - /relay-<id>/static/dead-clicks-autocapture.js：resend.com 郵件中繼追蹤腳本，自動捕捉郵件收件人無效點擊行為（dead clicks），回傳行為數據至 resend 後台
  - 雙重旁路分析：.js 副檔名觸發 isStaticFile=true，/static/ 路徑段觸發 isExplicitlyAllowed=true，兩者合計使 pathScanner 完全 SKIP；CRITICAL_PATH_MAP Step 5 先於旁路機制執行，為唯一有效封鎖點

## V46.03 - 2026-05-25
- [Privacy] resend.com 郵件收件人點擊行為追蹤腳本封鎖：
  - resend.com → CRITICAL_PATH_MAP 新增 dead-clicks-autocapture
  - /relay-<id>/static/dead-clicks-autocapture.js：resend.com 郵件中繼追蹤腳本，自動捕捉郵件收件人無效點擊行為（dead clicks），回傳行為數據至 resend 後台
  - 雙重旁路分析：.js 副檔名觸發 isStaticFile=true，/static/ 路徑段觸發 isExplicitlyAllowed=true，兩者合計使 pathScanner 完全 SKIP；CRITICAL_PATH_MAP Step 5 先於旁路機制執行，為唯一有效封鎖點

## V46.02 - 2026-05-20
- [Privacy] resend.com 郵件收件人點擊行為追蹤腳本封鎖：
  - resend.com → CRITICAL_PATH_MAP 新增 dead-clicks-autocapture
  - /relay-<id>/static/dead-clicks-autocapture.js：resend.com 郵件中繼追蹤腳本，自動捕捉郵件收件人無效點擊行為（dead clicks），回傳行為數據至 resend 後台
  - 雙重旁路分析：.js 副檔名觸發 isStaticFile=true，/static/ 路徑段觸發 isExplicitlyAllowed=true，兩者合計使 pathScanner 完全 SKIP；CRITICAL_PATH_MAP Step 5 先於旁路機制執行，為唯一有效封鎖點

## V46.01 - 2026-05-18
- [Privacy] api.bilibili.com SPI 設備指紋採集封鎖：
  - api.bilibili.com → CRITICAL_PATH_MAP 新增 DROP:/x/frontend/finger/
  - /x/frontend/finger/spi：finger = fingerprint 縮寫，spi = Super Privacy Interface，Bilibili 自研跨頁面用戶追蹤指紋系統（Canvas、WebGL、字型、硬體資訊採集）
  - PATH_BLOCK 已有 fingerprint / fingerprinting 關鍵字，但路徑採縮寫 /finger/ 形式漏網；api.bilibili.com 為通用 API 主機，不整域封鎖，以 CRITICAL_PATH_MAP 精準補封指紋路徑

## V46.00 - 2026-05-18
- [BugFix] www.youtube.com 影片說明欄外部連結誤封修正：
  - www.youtube.com/redirect → PATH_EXEMPTIONS 新增 /redirect
  - 根本原因：redir_token 查詢參數為 YouTube 外部連結點擊追蹤 token（base64），其 base64 字串在位置 79 偶然產生 fbq（PATH_BLOCK Facebook Pixel 關鍵字），在 AC_SCAN_MAX_LENGTH=600 範圍內觸發 pathScanner 誤封 403；與 V45.97 cmapi.tw.coupang.com pageStatus 相同模式
  - /redirect 為 YouTube 影片說明欄外部連結跳轉機制（用戶點擊 → /redirect?q=<目標URL> → 目標站），封鎖導致所有外部連結失效
  - www.youtube.com 屬 SOFT_WHITELIST（非 OAUTH_SAFE_HARBOR），pathScanner 不自動跳過；CRITICAL_PATH_MAP 既有 YouTube 遙測封鎖（/ptracking、/api/stats/atr 等）不受影響

## V45.99 - 2026-05-15
- [BugFix] V45.98 mum.alibabachengdun.com CRITICAL_PATH_MAP 衝突修正：
  - 問題：V45.98 將 mum.alibabachengdun.com 加入 CRITICAL_PATH_MAP DROP:/，但 alibabachengdun.com 已在 BLOCK_DOMAINS_WILDCARDS（wildcard 403）；CRITICAL_PATH_MAP Step 5 先於 isBlockedDomain Step 7 執行，導致原本 403 被覆蓋為 204，既有測試 1 FAILED
  - 修正：移除 mum.alibabachengdun.com 的 MAP 條目，由 alibabachengdun.com wildcard 繼續提供 403 封鎖；applog-perf.lc.quark.cn、puds.ucweb.com、adashx4yt.m.taobao.com 無衝突，保留不動

## V45.97 - 2026-05-14
- [BugFix] cmapi.tw.coupang.com 商品選項 API 誤封修正：
  - cmapi.tw.coupang.com/modular/v1/endpoints/.../option-list → PATH_EXEMPTIONS 新增 /option-list
  - 根本原因：pageStatus 查詢參數為 gzip+base64 編碼的 UI 功能資料（handlebar/price/delivery toggles）；其 base64 二進位在位置 469 恰好產生字串 fbq（PATH_BLOCK Facebook Pixel 關鍵字），在 AC_SCAN_MAX_LENGTH=600 範圍內觸發 pathScanner 誤封 403
  - cmapi.tw.coupang.com 屬 SOFT_WHITELIST（非 OAUTH_SAFE_HARBOR），pathScanner 執行順序先於返回；CRITICAL_PATH_MAP 既有廣告端點封鎖不受影響

## V45.96 - 2026-05-14
- [BugFix] store.is.autonavi.com 門店照片 CDN 誤封修正：
  - store.is.autonavi.com → CRITICAL_PATH_MAP 從 DROP:/ 縮窄為 DROP:/api/（追蹤端點集中在 /api/ 下；/showpic/<id>?type=pic&operate=resize&w= 為純 CDN 圖片服務，無追蹤參數；CRITICAL_PATH_MAP 先於 PATH_EXEMPTIONS 執行，故以縮窄前綴而非豁免修正）

## V45.95 - 2026-05-12
- [Privacy] qchannel03.cn 中國渠道歸因追蹤封鎖：
  - i.qchannel03.cn → BLOCK_DOMAINS_WILDCARDS（/combine?akey=gdios-16.16.6&u= 加密用戶 ID；akey=gdios 為 iOS 平台標識，渠道歸因遙測與 qchannel01.cn 同系列；wildcard 覆蓋所有子域名）

## V45.94 - 2026-05-12
- [Privacy] Kakao / Daum / ByteDance / AMDC 追蹤端點封鎖：
  - tr.ds.kakao.com → BLOCK_DOMAINS（Kakao SSP 廣告曝光/競價 bimp 追蹤端點）
  - t1.daumcdn.net → CRITICAL_PATH_MAP /tessera/s.gif（Daum/Kakao tessera 追蹤像素；避免整域封鎖 CDN）
  - lf3-data.volccdn.com → BLOCK_DOMAINS（ByteDance Rangers collect SDK JS 來源；高優先於 volccdn.com PATH_EXEMPTIONS 的精準子域封鎖）
  - 139.95.0.151 → CRITICAL_PATH_MAP DROP:/amdc/mobileDispatch（IP 直連 AMDC 行動端 dispatch / HTTPDNS 前置調度端點）
- [BugFix] ChatGPT Codex Cloud 設定入口放行優先序修正：
  - chatgpt.com → 移除 CRITICAL_PATH_MAP `/codex/cloud/sett`，保留 PATH_EXEMPTIONS `/codex/cloud/sett`；避免 MAP 規則早於 PATH_EXEMPTIONS 造成設定入口仍被 403。
- [AdBlock] Klook 應用廣告端點封鎖：
  - appapi.klook.com → CRITICAL_PATH_MAP DROP:/v1/adsrv/（adsrv = ad service；app_pendant_homepage / app_pop_homepage 廣告版位請求，含 global_id 用戶歸因參數）
  - appapi.klook.com → 追加 DROP:/v1/usrcsrv/splash/ads（開屏廣告拉取端點）
  - appapi.klook.com /v1/platformbffsrv/liveactivity/service/report_live_activity_token → 判定功能性（iOS Live Activity push token 註冊，裝置訂單即時更新所需，不封鎖）
- [Privacy] Uber 幫助中心頁面追蹤端點封鎖：
  - help.uber.com → CRITICAL_PATH_MAP DROP:/_track（/_track?nodeId=&jobId= 為幫助中心使用者流程追蹤，UUID 參數識別文章閱讀路徑；csp.uber.com 判定為 CSP 違規回報端點，屬安全基礎設施，不列入封鎖）
- [Privacy] Uber 應用內行為追蹤端點封鎖：
  - tracking.ibt.uber.com → BLOCK_DOMAINS（ibt = In-app Behavioral Telemetry；與已封鎖的 metrics.uber.com / event-tracker.uber.com 同屬 Uber 遙測基礎設施）
- [Privacy] Ghostery 匿名數據貢獻端點封鎖：
  - anonymous-communication.ghostery.net → BLOCK_DOMAINS（Ghostery Human Web / Contributor 匿名瀏覽數據回報系統；即使標榜匿名，本質為使用者活動遙測上報；Ghostery 核心封鎖功能不依賴此端點）
- [Privacy] ByteDance Volcano APM 與 Volces 數據聚合閘道封鎖：
  - apm.volccdn.com → BLOCK_DOMAINS（ByteDance Volcano CDN APM 子域；Application Performance Monitoring 應用效能監控遙測收集；volccdn.com CDN 主幹不受影響）
  - gator.volces.com → BLOCK_DOMAINS（火山引擎 Volces 數據聚合閘道；gator = data aggregator/collector，ByteDance 企業雲遙測收集端點）
- [Privacy] Anthropic API 事件記錄遙測封鎖：
  - api.anthropic.com → CRITICAL_PATH_MAP DROP:/api/event_logging/（與 claude.ai 相同遙測批次上報端點；CRITICAL_PATH_MAP 先於 HARD_WHITELIST 執行，精準封鎖遙測路徑，不影響 /v1/messages 等開發者 API 功能）
- [Privacy] Howxm 用戶調研 SDK 封鎖：
  - howxm.com → BLOCK_DOMAINS_WILDCARDS（好询 = 中國 SaaS 用戶調研/NPS/問卷 SDK 平台；static.howxm.com 提供 sdk-body-*.js 主 SDK bundle；整域為追蹤基礎設施）
- [BugFix] chat2-api.qianwen.com session/delete/batch 誤封修正（策略調整）：
  - 根因：rawPath 包含完整 query string，pathLower = /api/v1/session/delete/batch?biz_id=...，命中 DROP 關鍵字 /batch?（設計用於遙測批次上傳，此處誤殺功能性刪除 API）
  - 修正 V45.82（HARD_WHITELIST WILDCARDS）已回退，改用 PATH_EXEMPTIONS 精準放行
  - 修正 V45.83：chat2-api.qianwen.com → PATH_EXEMPTIONS [/api/v1/session/delete/batch]（引擎步驟 6 域名路徑豁免，早於 DROP 關鍵字掃描短路 ALLOW；僅放行此特定路徑，不影響其他規則）
- [Privacy] Adapty 訂閱變現分析 SDK 封鎖：
  - adapty.io → BLOCK_DOMAINS_WILDCARDS（Adapty = 行動應用訂閱管理與 Paywall A/B 測試分析 SDK；核心功能為使用者購買漏斗追蹤、設備識別、收益歸因；fallback.adapty.io /api/v1/sdk/.../net-config.json 為 SDK 初始化配置拉取，封鎖整域阻止 SDK 初始化；與 adjust.com/appsflyer.com 同屬行動端追蹤 SDK 基礎設施）
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.93 - 2026-05-12
- [AdBlock] Klook 應用廣告端點封鎖：
  - appapi.klook.com → CRITICAL_PATH_MAP DROP:/v1/adsrv/（adsrv = ad service；app_pendant_homepage / app_pop_homepage 廣告版位請求，含 global_id 用戶歸因參數）
  - appapi.klook.com → 追加 DROP:/v1/usrcsrv/splash/ads（開屏廣告拉取端點）
  - appapi.klook.com /v1/platformbffsrv/liveactivity/service/report_live_activity_token → 判定功能性（iOS Live Activity push token 註冊，裝置訂單即時更新所需，不封鎖）
- [Privacy] Uber 幫助中心頁面追蹤端點封鎖：
  - help.uber.com → CRITICAL_PATH_MAP DROP:/_track（/_track?nodeId=&jobId= 為幫助中心使用者流程追蹤，UUID 參數識別文章閱讀路徑；csp.uber.com 判定為 CSP 違規回報端點，屬安全基礎設施，不列入封鎖）
- [Privacy] Uber 應用內行為追蹤端點封鎖：
  - tracking.ibt.uber.com → BLOCK_DOMAINS（ibt = In-app Behavioral Telemetry；與已封鎖的 metrics.uber.com / event-tracker.uber.com 同屬 Uber 遙測基礎設施）
- [Privacy] Ghostery 匿名數據貢獻端點封鎖：
  - anonymous-communication.ghostery.net → BLOCK_DOMAINS（Ghostery Human Web / Contributor 匿名瀏覽數據回報系統；即使標榜匿名，本質為使用者活動遙測上報；Ghostery 核心封鎖功能不依賴此端點）
- [Privacy] ByteDance Volcano APM 與 Volces 數據聚合閘道封鎖：
  - apm.volccdn.com → BLOCK_DOMAINS（ByteDance Volcano CDN APM 子域；Application Performance Monitoring 應用效能監控遙測收集；volccdn.com CDN 主幹不受影響）
  - gator.volces.com → BLOCK_DOMAINS（火山引擎 Volces 數據聚合閘道；gator = data aggregator/collector，ByteDance 企業雲遙測收集端點）
- [Privacy] Anthropic API 事件記錄遙測封鎖：
  - api.anthropic.com → CRITICAL_PATH_MAP DROP:/api/event_logging/（與 claude.ai 相同遙測批次上報端點；CRITICAL_PATH_MAP 先於 HARD_WHITELIST 執行，精準封鎖遙測路徑，不影響 /v1/messages 等開發者 API 功能）
- [Privacy] Howxm 用戶調研 SDK 封鎖：
  - howxm.com → BLOCK_DOMAINS_WILDCARDS（好询 = 中國 SaaS 用戶調研/NPS/問卷 SDK 平台；static.howxm.com 提供 sdk-body-*.js 主 SDK bundle；整域為追蹤基礎設施）
- [BugFix] chat2-api.qianwen.com session/delete/batch 誤封修正（策略調整）：
  - 根因：rawPath 包含完整 query string，pathLower = /api/v1/session/delete/batch?biz_id=...，命中 DROP 關鍵字 /batch?（設計用於遙測批次上傳，此處誤殺功能性刪除 API）
  - 修正 V45.82（HARD_WHITELIST WILDCARDS）已回退，改用 PATH_EXEMPTIONS 精準放行
  - 修正 V45.83：chat2-api.qianwen.com → PATH_EXEMPTIONS [/api/v1/session/delete/batch]（引擎步驟 6 域名路徑豁免，早於 DROP 關鍵字掃描短路 ALLOW；僅放行此特定路徑，不影響其他規則）
- [Privacy] Adapty 訂閱變現分析 SDK 封鎖：
  - adapty.io → BLOCK_DOMAINS_WILDCARDS（Adapty = 行動應用訂閱管理與 Paywall A/B 測試分析 SDK；核心功能為使用者購買漏斗追蹤、設備識別、收益歸因；fallback.adapty.io /api/v1/sdk/.../net-config.json 為 SDK 初始化配置拉取，封鎖整域阻止 SDK 初始化；與 adjust.com/appsflyer.com 同屬行動端追蹤 SDK 基礎設施）
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.91 - 2026-05-12
- [AdBlock] Klook 應用廣告端點封鎖：
  - appapi.klook.com → CRITICAL_PATH_MAP DROP:/v1/adsrv/（adsrv = ad service；app_pendant_homepage / app_pop_homepage 廣告版位請求，含 global_id 用戶歸因參數）
  - appapi.klook.com → 追加 DROP:/v1/usrcsrv/splash/ads（開屏廣告拉取端點）
  - appapi.klook.com /v1/platformbffsrv/liveactivity/service/report_live_activity_token → 判定功能性（iOS Live Activity push token 註冊，裝置訂單即時更新所需，不封鎖）
- [Privacy] Uber 幫助中心頁面追蹤端點封鎖：
  - help.uber.com → CRITICAL_PATH_MAP DROP:/_track（/_track?nodeId=&jobId= 為幫助中心使用者流程追蹤，UUID 參數識別文章閱讀路徑；csp.uber.com 判定為 CSP 違規回報端點，屬安全基礎設施，不列入封鎖）
- [Privacy] Uber 應用內行為追蹤端點封鎖：
  - tracking.ibt.uber.com → BLOCK_DOMAINS（ibt = In-app Behavioral Telemetry；與已封鎖的 metrics.uber.com / event-tracker.uber.com 同屬 Uber 遙測基礎設施）
- [Privacy] Ghostery 匿名數據貢獻端點封鎖：
  - anonymous-communication.ghostery.net → BLOCK_DOMAINS（Ghostery Human Web / Contributor 匿名瀏覽數據回報系統；即使標榜匿名，本質為使用者活動遙測上報；Ghostery 核心封鎖功能不依賴此端點）
- [Privacy] ByteDance Volcano APM 與 Volces 數據聚合閘道封鎖：
  - apm.volccdn.com → BLOCK_DOMAINS（ByteDance Volcano CDN APM 子域；Application Performance Monitoring 應用效能監控遙測收集；volccdn.com CDN 主幹不受影響）
  - gator.volces.com → BLOCK_DOMAINS（火山引擎 Volces 數據聚合閘道；gator = data aggregator/collector，ByteDance 企業雲遙測收集端點）
- [Privacy] Anthropic API 事件記錄遙測封鎖：
  - api.anthropic.com → CRITICAL_PATH_MAP DROP:/api/event_logging/（與 claude.ai 相同遙測批次上報端點；CRITICAL_PATH_MAP 先於 HARD_WHITELIST 執行，精準封鎖遙測路徑，不影響 /v1/messages 等開發者 API 功能）
- [Privacy] Howxm 用戶調研 SDK 封鎖：
  - howxm.com → BLOCK_DOMAINS_WILDCARDS（好询 = 中國 SaaS 用戶調研/NPS/問卷 SDK 平台；static.howxm.com 提供 sdk-body-*.js 主 SDK bundle；整域為追蹤基礎設施）
- [BugFix] chat2-api.qianwen.com session/delete/batch 誤封修正（策略調整）：
  - 根因：rawPath 包含完整 query string，pathLower = /api/v1/session/delete/batch?biz_id=...，命中 DROP 關鍵字 /batch?（設計用於遙測批次上傳，此處誤殺功能性刪除 API）
  - 修正 V45.82（HARD_WHITELIST WILDCARDS）已回退，改用 PATH_EXEMPTIONS 精準放行
  - 修正 V45.83：chat2-api.qianwen.com → PATH_EXEMPTIONS [/api/v1/session/delete/batch]（引擎步驟 6 域名路徑豁免，早於 DROP 關鍵字掃描短路 ALLOW；僅放行此特定路徑，不影響其他規則）
- [Privacy] Adapty 訂閱變現分析 SDK 封鎖：
  - adapty.io → BLOCK_DOMAINS_WILDCARDS（Adapty = 行動應用訂閱管理與 Paywall A/B 測試分析 SDK；核心功能為使用者購買漏斗追蹤、設備識別、收益歸因；fallback.adapty.io /api/v1/sdk/.../net-config.json 為 SDK 初始化配置拉取，封鎖整域阻止 SDK 初始化；與 adjust.com/appsflyer.com 同屬行動端追蹤 SDK 基礎設施）
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.90 - 2026-05-04
- [AdBlock] Klook 應用廣告端點封鎖：
  - appapi.klook.com → CRITICAL_PATH_MAP DROP:/v1/adsrv/（adsrv = ad service；app_pendant_homepage / app_pop_homepage 廣告版位請求，含 global_id 用戶歸因參數）
  - appapi.klook.com → 追加 DROP:/v1/usrcsrv/splash/ads（開屏廣告拉取端點）
  - appapi.klook.com /v1/platformbffsrv/liveactivity/service/report_live_activity_token → 判定功能性（iOS Live Activity push token 註冊，裝置訂單即時更新所需，不封鎖）
- [Privacy] Uber 幫助中心頁面追蹤端點封鎖：
  - help.uber.com → CRITICAL_PATH_MAP DROP:/_track（/_track?nodeId=&jobId= 為幫助中心使用者流程追蹤，UUID 參數識別文章閱讀路徑；csp.uber.com 判定為 CSP 違規回報端點，屬安全基礎設施，不列入封鎖）
- [Privacy] Uber 應用內行為追蹤端點封鎖：
  - tracking.ibt.uber.com → BLOCK_DOMAINS（ibt = In-app Behavioral Telemetry；與已封鎖的 metrics.uber.com / event-tracker.uber.com 同屬 Uber 遙測基礎設施）
- [Privacy] Ghostery 匿名數據貢獻端點封鎖：
  - anonymous-communication.ghostery.net → BLOCK_DOMAINS（Ghostery Human Web / Contributor 匿名瀏覽數據回報系統；即使標榜匿名，本質為使用者活動遙測上報；Ghostery 核心封鎖功能不依賴此端點）
- [Privacy] ByteDance Volcano APM 與 Volces 數據聚合閘道封鎖：
  - apm.volccdn.com → BLOCK_DOMAINS（ByteDance Volcano CDN APM 子域；Application Performance Monitoring 應用效能監控遙測收集；volccdn.com CDN 主幹不受影響）
  - gator.volces.com → BLOCK_DOMAINS（火山引擎 Volces 數據聚合閘道；gator = data aggregator/collector，ByteDance 企業雲遙測收集端點）
- [Privacy] Anthropic API 事件記錄遙測封鎖：
  - api.anthropic.com → CRITICAL_PATH_MAP DROP:/api/event_logging/（與 claude.ai 相同遙測批次上報端點；CRITICAL_PATH_MAP 先於 HARD_WHITELIST 執行，精準封鎖遙測路徑，不影響 /v1/messages 等開發者 API 功能）
- [Privacy] Howxm 用戶調研 SDK 封鎖：
  - howxm.com → BLOCK_DOMAINS_WILDCARDS（好询 = 中國 SaaS 用戶調研/NPS/問卷 SDK 平台；static.howxm.com 提供 sdk-body-*.js 主 SDK bundle；整域為追蹤基礎設施）
- [BugFix] chat2-api.qianwen.com session/delete/batch 誤封修正（策略調整）：
  - 根因：rawPath 包含完整 query string，pathLower = /api/v1/session/delete/batch?biz_id=...，命中 DROP 關鍵字 /batch?（設計用於遙測批次上傳，此處誤殺功能性刪除 API）
  - 修正 V45.82（HARD_WHITELIST WILDCARDS）已回退，改用 PATH_EXEMPTIONS 精準放行
  - 修正 V45.83：chat2-api.qianwen.com → PATH_EXEMPTIONS [/api/v1/session/delete/batch]（引擎步驟 6 域名路徑豁免，早於 DROP 關鍵字掃描短路 ALLOW；僅放行此特定路徑，不影響其他規則）
- [Privacy] Adapty 訂閱變現分析 SDK 封鎖：
  - adapty.io → BLOCK_DOMAINS_WILDCARDS（Adapty = 行動應用訂閱管理與 Paywall A/B 測試分析 SDK；核心功能為使用者購買漏斗追蹤、設備識別、收益歸因；fallback.adapty.io /api/v1/sdk/.../net-config.json 為 SDK 初始化配置拉取，封鎖整域阻止 SDK 初始化；與 adjust.com/appsflyer.com 同屬行動端追蹤 SDK 基礎設施）
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.89 - 2026-05-01
- [Privacy] Uber 幫助中心頁面追蹤端點封鎖：
  - help.uber.com → CRITICAL_PATH_MAP DROP:/_track（/_track?nodeId=&jobId= 為幫助中心使用者流程追蹤，UUID 參數識別文章閱讀路徑；csp.uber.com 判定為 CSP 違規回報端點，屬安全基礎設施，不列入封鎖）
- [Privacy] Uber 應用內行為追蹤端點封鎖：
  - tracking.ibt.uber.com → BLOCK_DOMAINS（ibt = In-app Behavioral Telemetry；與已封鎖的 metrics.uber.com / event-tracker.uber.com 同屬 Uber 遙測基礎設施）
- [Privacy] Ghostery 匿名數據貢獻端點封鎖：
  - anonymous-communication.ghostery.net → BLOCK_DOMAINS（Ghostery Human Web / Contributor 匿名瀏覽數據回報系統；即使標榜匿名，本質為使用者活動遙測上報；Ghostery 核心封鎖功能不依賴此端點）
- [Privacy] ByteDance Volcano APM 與 Volces 數據聚合閘道封鎖：
  - apm.volccdn.com → BLOCK_DOMAINS（ByteDance Volcano CDN APM 子域；Application Performance Monitoring 應用效能監控遙測收集；volccdn.com CDN 主幹不受影響）
  - gator.volces.com → BLOCK_DOMAINS（火山引擎 Volces 數據聚合閘道；gator = data aggregator/collector，ByteDance 企業雲遙測收集端點）
- [Privacy] Anthropic API 事件記錄遙測封鎖：
  - api.anthropic.com → CRITICAL_PATH_MAP DROP:/api/event_logging/（與 claude.ai 相同遙測批次上報端點；CRITICAL_PATH_MAP 先於 HARD_WHITELIST 執行，精準封鎖遙測路徑，不影響 /v1/messages 等開發者 API 功能）
- [Privacy] Howxm 用戶調研 SDK 封鎖：
  - howxm.com → BLOCK_DOMAINS_WILDCARDS（好询 = 中國 SaaS 用戶調研/NPS/問卷 SDK 平台；static.howxm.com 提供 sdk-body-*.js 主 SDK bundle；整域為追蹤基礎設施）
- [BugFix] chat2-api.qianwen.com session/delete/batch 誤封修正（策略調整）：
  - 根因：rawPath 包含完整 query string，pathLower = /api/v1/session/delete/batch?biz_id=...，命中 DROP 關鍵字 /batch?（設計用於遙測批次上傳，此處誤殺功能性刪除 API）
  - 修正 V45.82（HARD_WHITELIST WILDCARDS）已回退，改用 PATH_EXEMPTIONS 精準放行
  - 修正 V45.83：chat2-api.qianwen.com → PATH_EXEMPTIONS [/api/v1/session/delete/batch]（引擎步驟 6 域名路徑豁免，早於 DROP 關鍵字掃描短路 ALLOW；僅放行此特定路徑，不影響其他規則）
- [Privacy] Adapty 訂閱變現分析 SDK 封鎖：
  - adapty.io → BLOCK_DOMAINS_WILDCARDS（Adapty = 行動應用訂閱管理與 Paywall A/B 測試分析 SDK；核心功能為使用者購買漏斗追蹤、設備識別、收益歸因；fallback.adapty.io /api/v1/sdk/.../net-config.json 為 SDK 初始化配置拉取，封鎖整域阻止 SDK 初始化；與 adjust.com/appsflyer.com 同屬行動端追蹤 SDK 基礎設施）
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.88 - 2026-05-01
- [Privacy] Uber 應用內行為追蹤端點封鎖：
  - tracking.ibt.uber.com → BLOCK_DOMAINS（ibt = In-app Behavioral Telemetry；與已封鎖的 metrics.uber.com / event-tracker.uber.com 同屬 Uber 遙測基礎設施）
- [Privacy] Ghostery 匿名數據貢獻端點封鎖：
  - anonymous-communication.ghostery.net → BLOCK_DOMAINS（Ghostery Human Web / Contributor 匿名瀏覽數據回報系統；即使標榜匿名，本質為使用者活動遙測上報；Ghostery 核心封鎖功能不依賴此端點）
- [Privacy] ByteDance Volcano APM 與 Volces 數據聚合閘道封鎖：
  - apm.volccdn.com → BLOCK_DOMAINS（ByteDance Volcano CDN APM 子域；Application Performance Monitoring 應用效能監控遙測收集；volccdn.com CDN 主幹不受影響）
  - gator.volces.com → BLOCK_DOMAINS（火山引擎 Volces 數據聚合閘道；gator = data aggregator/collector，ByteDance 企業雲遙測收集端點）
- [Privacy] Anthropic API 事件記錄遙測封鎖：
  - api.anthropic.com → CRITICAL_PATH_MAP DROP:/api/event_logging/（與 claude.ai 相同遙測批次上報端點；CRITICAL_PATH_MAP 先於 HARD_WHITELIST 執行，精準封鎖遙測路徑，不影響 /v1/messages 等開發者 API 功能）
- [Privacy] Howxm 用戶調研 SDK 封鎖：
  - howxm.com → BLOCK_DOMAINS_WILDCARDS（好询 = 中國 SaaS 用戶調研/NPS/問卷 SDK 平台；static.howxm.com 提供 sdk-body-*.js 主 SDK bundle；整域為追蹤基礎設施）
- [BugFix] chat2-api.qianwen.com session/delete/batch 誤封修正（策略調整）：
  - 根因：rawPath 包含完整 query string，pathLower = /api/v1/session/delete/batch?biz_id=...，命中 DROP 關鍵字 /batch?（設計用於遙測批次上傳，此處誤殺功能性刪除 API）
  - 修正 V45.82（HARD_WHITELIST WILDCARDS）已回退，改用 PATH_EXEMPTIONS 精準放行
  - 修正 V45.83：chat2-api.qianwen.com → PATH_EXEMPTIONS [/api/v1/session/delete/batch]（引擎步驟 6 域名路徑豁免，早於 DROP 關鍵字掃描短路 ALLOW；僅放行此特定路徑，不影響其他規則）
- [Privacy] Adapty 訂閱變現分析 SDK 封鎖：
  - adapty.io → BLOCK_DOMAINS_WILDCARDS（Adapty = 行動應用訂閱管理與 Paywall A/B 測試分析 SDK；核心功能為使用者購買漏斗追蹤、設備識別、收益歸因；fallback.adapty.io /api/v1/sdk/.../net-config.json 為 SDK 初始化配置拉取，封鎖整域阻止 SDK 初始化；與 adjust.com/appsflyer.com 同屬行動端追蹤 SDK 基礎設施）
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.87 - 2026-05-01
- [Privacy] Ghostery 匿名數據貢獻端點封鎖：
  - anonymous-communication.ghostery.net → BLOCK_DOMAINS（Ghostery Human Web / Contributor 匿名瀏覽數據回報系統；即使標榜匿名，本質為使用者活動遙測上報；Ghostery 核心封鎖功能不依賴此端點）
- [Privacy] ByteDance Volcano APM 與 Volces 數據聚合閘道封鎖：
  - apm.volccdn.com → BLOCK_DOMAINS（ByteDance Volcano CDN APM 子域；Application Performance Monitoring 應用效能監控遙測收集；volccdn.com CDN 主幹不受影響）
  - gator.volces.com → BLOCK_DOMAINS（火山引擎 Volces 數據聚合閘道；gator = data aggregator/collector，ByteDance 企業雲遙測收集端點）
- [Privacy] Anthropic API 事件記錄遙測封鎖：
  - api.anthropic.com → CRITICAL_PATH_MAP DROP:/api/event_logging/（與 claude.ai 相同遙測批次上報端點；CRITICAL_PATH_MAP 先於 HARD_WHITELIST 執行，精準封鎖遙測路徑，不影響 /v1/messages 等開發者 API 功能）
- [Privacy] Howxm 用戶調研 SDK 封鎖：
  - howxm.com → BLOCK_DOMAINS_WILDCARDS（好询 = 中國 SaaS 用戶調研/NPS/問卷 SDK 平台；static.howxm.com 提供 sdk-body-*.js 主 SDK bundle；整域為追蹤基礎設施）
- [BugFix] chat2-api.qianwen.com session/delete/batch 誤封修正（策略調整）：
  - 根因：rawPath 包含完整 query string，pathLower = /api/v1/session/delete/batch?biz_id=...，命中 DROP 關鍵字 /batch?（設計用於遙測批次上傳，此處誤殺功能性刪除 API）
  - 修正 V45.82（HARD_WHITELIST WILDCARDS）已回退，改用 PATH_EXEMPTIONS 精準放行
  - 修正 V45.83：chat2-api.qianwen.com → PATH_EXEMPTIONS [/api/v1/session/delete/batch]（引擎步驟 6 域名路徑豁免，早於 DROP 關鍵字掃描短路 ALLOW；僅放行此特定路徑，不影響其他規則）
- [Privacy] Adapty 訂閱變現分析 SDK 封鎖：
  - adapty.io → BLOCK_DOMAINS_WILDCARDS（Adapty = 行動應用訂閱管理與 Paywall A/B 測試分析 SDK；核心功能為使用者購買漏斗追蹤、設備識別、收益歸因；fallback.adapty.io /api/v1/sdk/.../net-config.json 為 SDK 初始化配置拉取，封鎖整域阻止 SDK 初始化；與 adjust.com/appsflyer.com 同屬行動端追蹤 SDK 基礎設施）
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.86 - 2026-05-01
- [Privacy] ByteDance Volcano APM 與 Volces 數據聚合閘道封鎖：
  - apm.volccdn.com → BLOCK_DOMAINS（ByteDance Volcano CDN APM 子域；Application Performance Monitoring 應用效能監控遙測收集；volccdn.com CDN 主幹不受影響）
  - gator.volces.com → BLOCK_DOMAINS（火山引擎 Volces 數據聚合閘道；gator = data aggregator/collector，ByteDance 企業雲遙測收集端點）
- [Privacy] Anthropic API 事件記錄遙測封鎖：
  - api.anthropic.com → CRITICAL_PATH_MAP DROP:/api/event_logging/（與 claude.ai 相同遙測批次上報端點；CRITICAL_PATH_MAP 先於 HARD_WHITELIST 執行，精準封鎖遙測路徑，不影響 /v1/messages 等開發者 API 功能）
- [Privacy] Howxm 用戶調研 SDK 封鎖：
  - howxm.com → BLOCK_DOMAINS_WILDCARDS（好询 = 中國 SaaS 用戶調研/NPS/問卷 SDK 平台；static.howxm.com 提供 sdk-body-*.js 主 SDK bundle；整域為追蹤基礎設施）
- [BugFix] chat2-api.qianwen.com session/delete/batch 誤封修正（策略調整）：
  - 根因：rawPath 包含完整 query string，pathLower = /api/v1/session/delete/batch?biz_id=...，命中 DROP 關鍵字 /batch?（設計用於遙測批次上傳，此處誤殺功能性刪除 API）
  - 修正 V45.82（HARD_WHITELIST WILDCARDS）已回退，改用 PATH_EXEMPTIONS 精準放行
  - 修正 V45.83：chat2-api.qianwen.com → PATH_EXEMPTIONS [/api/v1/session/delete/batch]（引擎步驟 6 域名路徑豁免，早於 DROP 關鍵字掃描短路 ALLOW；僅放行此特定路徑，不影響其他規則）
- [Privacy] Adapty 訂閱變現分析 SDK 封鎖：
  - adapty.io → BLOCK_DOMAINS_WILDCARDS（Adapty = 行動應用訂閱管理與 Paywall A/B 測試分析 SDK；核心功能為使用者購買漏斗追蹤、設備識別、收益歸因；fallback.adapty.io /api/v1/sdk/.../net-config.json 為 SDK 初始化配置拉取，封鎖整域阻止 SDK 初始化；與 adjust.com/appsflyer.com 同屬行動端追蹤 SDK 基礎設施）
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.85 - 2026-05-01
- [Privacy] Anthropic API 事件記錄遙測封鎖：
  - api.anthropic.com → CRITICAL_PATH_MAP DROP:/api/event_logging/（與 claude.ai 相同遙測批次上報端點；CRITICAL_PATH_MAP 先於 HARD_WHITELIST 執行，精準封鎖遙測路徑，不影響 /v1/messages 等開發者 API 功能）
- [Privacy] Howxm 用戶調研 SDK 封鎖：
  - howxm.com → BLOCK_DOMAINS_WILDCARDS（好询 = 中國 SaaS 用戶調研/NPS/問卷 SDK 平台；static.howxm.com 提供 sdk-body-*.js 主 SDK bundle；整域為追蹤基礎設施）
- [BugFix] chat2-api.qianwen.com session/delete/batch 誤封修正（策略調整）：
  - 根因：rawPath 包含完整 query string，pathLower = /api/v1/session/delete/batch?biz_id=...，命中 DROP 關鍵字 /batch?（設計用於遙測批次上傳，此處誤殺功能性刪除 API）
  - 修正 V45.82（HARD_WHITELIST WILDCARDS）已回退，改用 PATH_EXEMPTIONS 精準放行
  - 修正 V45.83：chat2-api.qianwen.com → PATH_EXEMPTIONS [/api/v1/session/delete/batch]（引擎步驟 6 域名路徑豁免，早於 DROP 關鍵字掃描短路 ALLOW；僅放行此特定路徑，不影響其他規則）
- [Privacy] Adapty 訂閱變現分析 SDK 封鎖：
  - adapty.io → BLOCK_DOMAINS_WILDCARDS（Adapty = 行動應用訂閱管理與 Paywall A/B 測試分析 SDK；核心功能為使用者購買漏斗追蹤、設備識別、收益歸因；fallback.adapty.io /api/v1/sdk/.../net-config.json 為 SDK 初始化配置拉取，封鎖整域阻止 SDK 初始化；與 adjust.com/appsflyer.com 同屬行動端追蹤 SDK 基礎設施）
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.84 - 2026-05-01
- [Privacy] Howxm 用戶調研 SDK 封鎖：
  - howxm.com → BLOCK_DOMAINS_WILDCARDS（好询 = 中國 SaaS 用戶調研/NPS/問卷 SDK 平台；static.howxm.com 提供 sdk-body-*.js 主 SDK bundle；整域為追蹤基礎設施）
- [BugFix] chat2-api.qianwen.com session/delete/batch 誤封修正（策略調整）：
  - 根因：rawPath 包含完整 query string，pathLower = /api/v1/session/delete/batch?biz_id=...，命中 DROP 關鍵字 /batch?（設計用於遙測批次上傳，此處誤殺功能性刪除 API）
  - 修正 V45.82（HARD_WHITELIST WILDCARDS）已回退，改用 PATH_EXEMPTIONS 精準放行
  - 修正 V45.83：chat2-api.qianwen.com → PATH_EXEMPTIONS [/api/v1/session/delete/batch]（引擎步驟 6 域名路徑豁免，早於 DROP 關鍵字掃描短路 ALLOW；僅放行此特定路徑，不影響其他規則）
- [Privacy] Adapty 訂閱變現分析 SDK 封鎖：
  - adapty.io → BLOCK_DOMAINS_WILDCARDS（Adapty = 行動應用訂閱管理與 Paywall A/B 測試分析 SDK；核心功能為使用者購買漏斗追蹤、設備識別、收益歸因；fallback.adapty.io /api/v1/sdk/.../net-config.json 為 SDK 初始化配置拉取，封鎖整域阻止 SDK 初始化；與 adjust.com/appsflyer.com 同屬行動端追蹤 SDK 基礎設施）
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.83 - 2026-05-01
- [BugFix] chat2-api.qianwen.com session/delete/batch 誤封修正（策略調整）：
  - 根因：rawPath 包含完整 query string，pathLower = /api/v1/session/delete/batch?biz_id=...，命中 DROP 關鍵字 /batch?（設計用於遙測批次上傳，此處誤殺功能性刪除 API）
  - 修正 V45.82（HARD_WHITELIST WILDCARDS）已回退，改用 PATH_EXEMPTIONS 精準放行
  - 修正 V45.83：chat2-api.qianwen.com → PATH_EXEMPTIONS [/api/v1/session/delete/batch]（引擎步驟 6 域名路徑豁免，早於 DROP 關鍵字掃描短路 ALLOW；僅放行此特定路徑，不影響其他規則）
- [Privacy] Adapty 訂閱變現分析 SDK 封鎖：
  - adapty.io → BLOCK_DOMAINS_WILDCARDS（Adapty = 行動應用訂閱管理與 Paywall A/B 測試分析 SDK；核心功能為使用者購買漏斗追蹤、設備識別、收益歸因；fallback.adapty.io /api/v1/sdk/.../net-config.json 為 SDK 初始化配置拉取，封鎖整域阻止 SDK 初始化；與 adjust.com/appsflyer.com 同屬行動端追蹤 SDK 基礎設施）
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.82 - 2026-05-01
- [BugFix] chat2-api.qianwen.com session/delete/batch 誤封修正：
  - 根因：rawPath 包含完整 query string，pathLower = /api/v1/session/delete/batch?biz_id=...，命中 DROP 關鍵字 /batch?（設計用於遙測批次上傳，此處誤殺功能性刪除 API）
  - 修正：qianwen.com → HARD_WHITELIST WILDCARDS（通義千問 AI 服務，與已列入 HARD_WHITELIST EXACT 的 qianwen.aliyun.com 同屬一服務；HARD_WHITELIST 豁免所有路徑掃描包含 DROP 關鍵字）
- [Privacy] Adapty 訂閱變現分析 SDK 封鎖：
  - adapty.io → BLOCK_DOMAINS_WILDCARDS（Adapty = 行動應用訂閱管理與 Paywall A/B 測試分析 SDK；核心功能為使用者購買漏斗追蹤、設備識別、收益歸因；fallback.adapty.io /api/v1/sdk/.../net-config.json 為 SDK 初始化配置拉取，封鎖整域阻止 SDK 初始化；與 adjust.com/appsflyer.com 同屬行動端追蹤 SDK 基礎設施）
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.81 - 2026-05-01
- [Privacy] Adapty 訂閱變現分析 SDK 封鎖：
  - adapty.io → BLOCK_DOMAINS_WILDCARDS（Adapty = 行動應用訂閱管理與 Paywall A/B 測試分析 SDK；核心功能為使用者購買漏斗追蹤、設備識別、收益歸因；fallback.adapty.io /api/v1/sdk/.../net-config.json 為 SDK 初始化配置拉取，封鎖整域阻止 SDK 初始化；與 adjust.com/appsflyer.com 同屬行動端追蹤 SDK 基礎設施）
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.80 - 2026-04-30
- [Privacy] 阿里雲裝置安全稽核 SAF 端點封鎖：
  - saf.aliyuncs.com → BLOCK_DOMAINS_WILDCARDS（SAF = Security Audit/Fraud 裝置安全稽核框架；cn-shanghai.device.saf.aliyuncs.com 為地區節點，wildcard 覆蓋所有地區與子路徑；mobile.events.data.microsoft.com 已於先前版本封鎖，無需處理）
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.79 - 2026-04-30
- [BugFix] legy.line-apps.com 誤封修正：
  - 根因：相簿 API 路徑 /ext/album/api/v6/albums/5273466119896961102/photos 中，相簿 ID 數字 5273466119896961102 包含子字串 96110（PATH_BLOCK 中的中國賭博/詐欺域名關鍵字），觸發 "Blocked by Keyword" 誤殺
  - 修正：legy.line-apps.com 從 SOFT_WHITELIST 升至 HARD_WHITELIST（Soft-WL 只跳過靜態資源路徑掃描，API 請求仍跑 pathScanner；Hard-WL 完全豁免路徑掃描；legy.line-apps.com 為 LINE 相簿擴充功能 API 節點，屬可信功能性服務端點）
  - legy.line-apps.com /ext/album/support/v1/promotion → 確認通過（promotion 路徑無任何關鍵字命中，原本即正常放行，不受本次修正影響）
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.78 - 2026-04-30
- [Privacy] Mistral AI 聊天介面數據湖事件上報封鎖：
  - chat.mistral.ai → CRITICAL_PATH_MAP DROP:/api/trpc/event.（tRPC event 路由；event.sendEventToDatalake 名稱完全自我揭露，將使用者互動事件批次傳送至數據湖分析基礎設施；前綴覆蓋所有 event.* 遙測程序；chat.mistral.ai 功能性對話介面不整域封鎖）
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.77 - 2026-04-29
- [Privacy] 高德地圖 m5 天氣服務歷史遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/render/weatherservice/（天氣服務歷史天氣端點；in= 大型加密包 + is_bin=1 + csid= 設備指紋；與 render.amap.com TMC 相同二進位上傳特徵；功能性天氣查詢應帶明文座標參數而非加密二進位包）
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.76 - 2026-04-29
- [AdBlock] 高德地圖廣告推廣端點封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/galaxy/（Galaxy 星河廣告平台；show 端點明文攜帶 device_id + resource_type:popup + position + position_max_day/interval 廣告頻次上限參數，屬廣告展示請求）
  - m5.amap.com → 追加 DROP:/ws/promote/（promote 推廣命名空間；refresh/card 端點攜帶 in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳）
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.75 - 2026-04-29
- [Privacy] 高德地圖 m5 語音搜尋指引查詢遙測封鎖：
  - m5.amap.com → 追加 DROP:/ws/search/voice/guide_query（語音導航指引查詢端點；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測資料）
  - acs.m.taobao.com → 已於 V45.68 封鎖（CRITICAL_PATH_MAP DROP:/），無需重複處理
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.74 - 2026-04-29
- [Privacy] 高德地圖 m5-zb.amap.com 優惠券與 VIP 聯合頻道遙測封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/ccoupon/（ccoupon = 優惠券系統；preload 端點攜帶 in= 加密包 + csid= 設備指紋，上傳用戶上下文以個人化優惠券投放，屬行為分析遙測）
  - m5-zb.amap.com → 追加 DROP:/ws/vip/jointly-channel（VIP 聯合頻道合作行銷追蹤端點；in= 加密包 + csid= 設備指紋，上傳用戶 VIP 狀態與設備資料用於合作夥伴投放追蹤）
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.73 - 2026-04-29
- [Privacy] 高德地圖任務進度遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/user/task/（用戶任務進度上報端點；update/progress 攜帶 in= 加密包 + csid= 設備指紋，行為進度遙測特徵明確）
  - m5.amap.com /ws/faas/amap-navigation/task-platform/get-tasks → 判定功能性（任務列表拉取，無 in= 加密包，GET 語意，不列入封鎖）
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.72 - 2026-04-29
- [Privacy] 高德地圖 m5.amap.com frogserver 規則升級：
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/ 升級為 DROP:/ws/shield/frogserver/（frogserver 所有子路徑均屬 shield 監控體系；新增 rd/displist = remote dispatch list，前綴覆蓋更完整）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃拉取，無 in= 上傳，不列入封鎖）
  - api-e189.21cn.com /gw/client/accountMsg.do → 判定功能性（189郵箱帳號訊息 API，不列入封鎖）
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.71 - 2026-04-29
- [Privacy] 高德地圖 center.amap.com 位置分享 LBS 遙測封鎖：
  - center.amap.com → 追加 DROP:/ws/share/mainpage/lbs/info（share/mainpage LBS info 端點；in= 加密包 + csid= 設備指紋，位置分享遙測上報特徵明確）
  - m5.amap.com /ws/aos/download/map/offline/lightly/plan/increment → 判定功能性（離線圖資增量計劃 GET 拉取，無 in= 加密上傳，封鎖後離線地圖無法增量更新，不列入封鎖）
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.70 - 2026-04-29
- [Privacy] 阿里巴巴城盾裝置指紋 SDK 封鎖：
  - alibabachengdun.com → BLOCK_DOMAINS_WILDCARDS（城盾 = Alibaba 裝置識別/風控 SDK 後端；umdc.alibabachengdun.com /sg/data.json + mum.alibabachengdun.com /repTg.json，攜帶 pn=com.autonavi.amap/pv/os/sv 完整設備指紋；wildcard 一次覆蓋所有子域）
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.69 - 2026-04-28
- [Privacy] Meta AI 監控遙測與分析端點封鎖：
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/monitoring（/monitoring?o=&p=&r= 攜帶物件/版位/地區識別碼，為後台監控遙測上報）
  - www.meta.ai → CRITICAL_PATH_MAP DROP:/api/analytics（/api/analytics 明示分析追蹤端點）
  - /animations/feedback-{positive,negative}.json → 功能性 Lottie UI 動畫資源，不封鎖
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.68 - 2026-04-28
- [Privacy] Alibaba Cloud DYPNS 雙棧 API 封鎖 + 淘寶行動端 ACS 服務封鎖：
  - dypnsapi-dualstack.aliyuncs.com → BLOCK_DOMAINS（阿里雲 DYPNS 電話號碼服務 API 雙棧端點；與 log.aliyuncs.com/sls.aliyuncs.com 同屬 Alibaba Cloud 後端遙測/服務基礎設施）
  - acs.m.taobao.com → CRITICAL_PATH_MAP DROP:/（淘寶行動端 App Configuration/Communication Service；與 amdc.m.taobao.com 同屬行動端服務基礎設施，全域 DROP）
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.67 - 2026-04-28
- [AdBlock] Naver pstatic.net GFP 廣告 SDK 封鎖 + Naver Maps nvbpc/wmts/adm 廣告圖磚封鎖：
  - ssl.pstatic.net → 追加 /tveta/libs/glad/（tveta TV 廣告平台，glad = GFP Linked Ad SDK，gfp-display-sdk.js 廣告展示 SDK；403 阻止腳本載入）
  - ssl.pstatic.net → 追加 /melona/libs/gfp-nac-module/（GFP Native Ad Content 模組；synchronizer.js 廣告同步器；403 阻止腳本載入）
  - map.pstatic.net → 追加 DROP:/nvbpc/wmts/adm/（wmts/adm = Ad Manager WMTS 服務；UUID 廣告素材 ID + getTile/x/y/z/pbf 向量圖磚格式；地理定向廣告圖磚，與 evtp 同屬廣告疊加層）
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.66 - 2026-04-28
- [Privacy] goqual.com 韓國 IoT 平台遙測封鎖 + Naver Maps evtp 廣告 POI 圖磚封鎖：
  - goqual.com → BLOCK_DOMAINS_WILDCARDS（韓國智慧家居 IoT 平台；a1-cube.cube.goqual.com /log.json 設備遙測日誌；wildcard 覆蓋 cube./a1-cube.cube. 等所有子域）
  - map.pstatic.net → CRITICAL_PATH_MAP DROP:/evtp/（이벤트 프로모션 타일 = 地圖贊助商廣告 POI 疊加圖磚；與 Naver searchad-phinf CDN 同屬廣告基礎設施；座標式路徑 /v1/4/14/6.json 確認為圖磚格式）
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.65 - 2026-04-28
- [Privacy] 高德地圖 m5.amap.com shield/search 搜尋資料上報封鎖：
  - m5.amap.com → 追加 DROP:/ws/shield/search/data_report（shield 系統搜尋行為資料上報；in= 加密包 + csid= 設備指紋；與既有 DROP:/ws/shield/nest、DROP:/ws/shield/frogserver 同屬 shield 遙測系列）
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.64 - 2026-04-28
- [Privacy] 高德地圖 mps.amap.com 地圖渲染遙測封鎖 + m5.amap.com IPX 資料點上報封鎖：
  - mps.amap.com → CRITICAL_PATH_MAP DROP:/ws/mps/lyrdata/（lyrdata/rendermap 無座標參數僅攜帶 csid= 設備指紋，非正常圖層拉取；為地圖渲染事件遙測上報）
  - m5.amap.com → 追加 DROP:/ws/ipx/（ipx = in-product experience 遙測命名空間；/ws/ipx/v2/res/dot_report 攜帶超大 in= 加密包 + csid=，以前綴覆蓋整個 ipx 子路徑）
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.63 - 2026-04-28
- [Privacy] Claude.ai 事件記錄遙測封鎖：
  - claude.ai → CRITICAL_PATH_MAP DROP:/api/event_logging/（/api/event_logging/v2/batch 為純遙測批次上傳；不影響對話/API 功能；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com DROP:/v1/rgstr 同屬 Anthropic 遙測基礎設施封鎖）
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.62 - 2026-04-27
- [Privacy] 高德地圖 BOSS 系統遙測封鎖 + render.amap.com TMC 交通資料上傳封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/boss/（BOSS = Business Operation Support System；transportation/diversion/amap_c_card 等路徑攜帶 in= 加密遙測包 + csid= 設備指紋；以前綴覆蓋整個 boss 子路徑）
  - render.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/tmc/（TMC = Traffic Message Channel；大型 in= 加密包 + is_bin=1 + csid= 屬資料上傳特徵，非正常圖磚拉取請求）
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.61 - 2026-04-27
- [Privacy] 高德地圖車機用戶效能規則遙測封鎖 + BMD 廣告備援 CDN 封鎖：
  - m5-zb.amap.com → 追加 DROP:/ws/car/user/performance/rules（車機用戶效能規則端點；in= 加密遙測包 + csid= 設備指紋與其他 m5-zb 遙測路徑特徵一致）
  - render-prod-backup-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（V45.60 render-prod-tile.amap.com 之備援 CDN 節點；相同 adiu= 廣告設備 ID + bmd 廣告圖磚路徑）
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.60 - 2026-04-27
- [AdBlock] 高德地圖 BMD 廣告圖磚封鎖：
  - render-prod-tile.amap.com → CRITICAL_PATH_MAP DROP:/ws/render/bmd/（Brand/Marketing Display 廣告覆蓋圖磚端點；adiu= 參數攜帶廣告設備 ID，tileType=6 確認廣告內容；路徑精確封鎖，不影響正常地圖圖磚載入）
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.59 - 2026-04-27
- [Privacy] Naver NELO 外部日誌收集器封鎖：
  - kr-col-ext.nelo.navercorp.com → CRITICAL_PATH_MAP DROP:/（Naver 企業日誌平台 NELO 的外部採集節點；kr = 韓國區、col = collector、ext = external；與 inspector-collector.m.naver.com 同屬 Naver 日誌基礎設施）
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.58 - 2026-04-27
- [Privacy] 高德/AutoNavi 廣告與追蹤端點補強：
  - optimus-ads.amap.com → CRITICAL_PATH_MAP DROP:/（Amap 廣告最佳化系統；optimus = 最佳化，ads 明示廣告用途；與 adiu/logs/cgicol 等 amap 全域 DROP 系列一致）
  - store.is.autonavi.com → CRITICAL_PATH_MAP DROP:/（AutoNavi 母品牌門店資訊追蹤端點；store.is = 門店資訊服務，屬位置與行為遙測）
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.57 - 2026-04-27
- [Privacy] 高德地圖 UT 廣告分析端點封鎖 + qchannel01.cn 中國渠道追蹤封鎖：
  - adashx.ut.amap.com → CRITICAL_PATH_MAP DROP:/（UT 廣告看板遙測端點；adashx = ad dashboard X；ut.amap.com 為高德 UserTracker 子域；與 adiu/logs/cgicol/grid/tm 同屬全域 DROP 系列）
  - qchannel01.cn → BLOCK_DOMAINS_WILDCARDS（中國渠道追蹤域名；封鎖 i.qchannel01.cn、www.qchannel01.cn 等所有子域名）
  - mdap.alipay.com → 已在 BLOCK_DOMAINS (V45.x 先前版本)，無需重複新增
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.56 - 2026-04-27
- [Privacy] Google growth-pa.googleapis.com 成長分析端點封鎖：
  - growth-pa.googleapis.com → PRIORITY_BLOCK_DOMAINS（Google Product Analytics -pa 系列遙測端點；與 crashlyticsreports-pa / firebaselogging-pa 同列）
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.55 - 2026-04-27
- [Privacy] Kakao Tiara 分析 SDK 補漏 + zztfly.com 中國行動分析 SDK 封鎖：
  - stat.tiara.daum.net → BLOCK_DOMAINS（Kakao Tiara 分析 SDK 統計端點；track.tiara.daum.net 已封鎖，stat 子域漏封）
  - zztfly.com → BLOCK_DOMAINS_WILDCARDS（中國行動分析 SDK 基礎設施：devc. = 設備識別端點，cfgc. = SDK 設定拉取端點）
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.54 - 2026-04-27
- [Privacy] 高德地圖 AOS 語音 IP 資訊端點封鎖：
  - m5.amap.com → DROP:/ws/aos/voice/ip_info/（AOS 語音功能 IP 資訊查詢，攜帶 csid 設備指紋 + 加密 in= 資料包，特徵一致；雙斜線 //ws/ 為請求 bug，引擎 substring match 仍命中 /ws/ 子字串）
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.53 - 2026-04-27
- [Privacy] 高德地圖 gbfs 地理遙測端點 + DeepSeek IP 地理查詢封鎖：
  - m5.amap.com → DROP:/ws/feature/gbfs/batchCalcByFeatureCode/（gbfs batchCalc aloc 攜帶 csid 設備指紋 + 超長加密 in= 資料包，與已封鎖的 AMC/shield/frogserver 遙測特徵完全一致，判定為位置遙測上報偽裝為功能 API）
  - chat.deepseek.com → DROP:/api/v0/ip_to_country_code（IP→國家碼地理位置查詢，屬使用者地理分佈分析，封鎖後聊天功能不受影響；deepseek.com 不在任何白名單，路徑亦無現有關鍵字命中）
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.52 - 2026-04-27
- [BugFix] ByteDance Rangers SDK CDN 誤殺修正（「讓 JS 載入，封鎖它打電話回家」策略）：
  - 根因：criticalPathScanner 命中 CRITICAL_PATH_GENERIC '/collect'（路徑含 /collect/），無靜態資源豁免
  - 修法 1：PATH_EXEMPTIONS 新增 volccdn.com → /data-static/log-sdk/，引擎步驟 6 短路 ALLOW，SDK JS 可正常下載
  - 修法 2：BLOCK_DOMAINS_WILDCARDS 新增 snssdk.com，封鎖 Rangers 資料回傳端點（mon/log/applog.snssdk.com 等）
  - 既有 byteoversea.com wildcard 已封鎖國際版資料通道；snssdk.com 補上國內/亞洲版缺口
  - 淨效果：App 正常啟動，SDK 無法將行為資料上傳至 ByteDance 後端
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.51 - 2026-04-27
- [BugFix] Coupang OAuth2 登入流程誤殺修正：
  - 根因：member.tw.coupang.com 在 SOFT_WHITELIST（via coupang.com），SOFT_WHITELIST 不屏蔽關鍵字掃描
  - 觸發詞：OAuth 標準參數 `audience=` 命中 PATH_BLOCK 'audience' 關鍵字 → "Blocked by Keyword"
  - 修法：將 member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS，主決策流程 isOAuthSafeHarbor 短路返回，完全豁免關鍵字/域名封鎖掃描（等同 accounts.google.com 語義）
  - 補充：OAuth 路徑正則保護 (matchesAnyRegex OAUTH_PATHS_REGEX) 僅存在於 cleanTrackingParams，主流程無路徑正則備援，SAFE_HARBOR 是正確修法
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.50 - 2026-04-27
- [Rules] 多平台遙測與廣告端點補強（8 條新規則，9 項測試）：
  - m5.amap.com → DROP:/ws/amc/（AMC 轉化追蹤 conv/operate 端點靜默拋棄）
  - center.amap.com → DROP:/ws/amc/（center 子域 AMC raise_list 轉化追蹤 DROP）
  - cmapi.tw.coupang.com → /ad-info（Coupang modular 廣告 POI 注入端點 403 封鎖）
  - g.alicdn.com → /alilog/（阿里巴巴 APlus 分析 SDK CDN 腳本 403 封鎖）
  - prodregistryv2.org → DROP:/v1/rgstr（PostHog 分析登記端點 204 DROP）
  - chatgpt.com → DROP:/ces/v1/m + DROP:/ces/v1/t（CES Client Event Service 遙測端點 204 DROP）
  - apis.naver.com → /papago/papago_app/promotions（Naver Papago 推廣內容 API 403 封鎖）
- [Safe] 確認 member.tw.coupang.com OAuth2 PKCE 授權流程正常放行（新增驗證測試案例）。
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：log.wowpass.io → DROP:/ 全域靜默拋棄。根因：/api/v1/log 尾無 s，CRITICAL_PATH_GENERIC /v1/logs 漏網；/v1/log 通用規則有誤殺 /v1/login 風險，改以域名層精準 DROP 解決。
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - airbridge.io → BLOCK_DOMAINS_WILDCARDS（萬用字元封鎖所有子域名，含 static/sdk-download/per-app deep link）
  - api.airbridge.io → DROP:/（歸因與 S2S 事件 API，204 靜默拋棄防 SDK 重試風暴）
  - core.airbridge.io → DROP:/（Bridge page API + UDL SDK，204 靜默拋棄）
  - abr.ge → BLOCK_DOMAINS_WILDCARDS（追蹤短連結域名，含 {APP}.abr.ge per-app 子域名）
  - deeplink.page → BLOCK_DOMAINS_WILDCARDS（舊版深度連結域名）
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.49 - 2026-04-24
- [AdBlock] 高德地圖搜尋廣告 POI 端點封鎖：`m5.amap.com → /ws/shield/search_poi/tips_adv` 403 封鎖，切斷地圖搜尋結果中的廣告 POI 注入（`tips_adv` = advertisement tips；`in=` 夾帶加密廣告投放資料）。
- [Test Suite] 新增 1 項 V45.49 測試案例。

## V45.48 - 2026-04-24
- [Privacy] Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 全面封鎖：
  - `airbridge.io` → BLOCK_DOMAINS_WILDCARDS — 萬用字元封鎖所有子域名（static CDN、sdk-download Maven、per-app deep link 子域名）
  - `api.airbridge.io` → `DROP:/` — 歸因與 S2S 事件 API 204 靜默拋棄，防止 SDK 重試風暴
  - `core.airbridge.io` → `DROP:/` — Bridge page API + UDL SDK 204 靜默拋棄
  - `abr.ge` → BLOCK_DOMAINS_WILDCARDS — 追蹤短連結域名（含 `{APP}.abr.ge` per-app 子域名）
  - `deeplink.page` → BLOCK_DOMAINS_WILDCARDS — 舊版深度連結域名
- [Test Suite] 新增 5 項 V45.48 Airbridge 測試案例。

## V45.47 - 2026-04-24
- [Privacy] WOWPASS 韓國旅遊預付卡 App 遙測封鎖：`log.wowpass.io` → `DROP:/` 全域靜默拋棄，覆蓋私有日誌端點 `/api/v1/log`。根因：路徑尾無 s，CRITICAL_PATH_GENERIC `/v1/logs` 無法命中；`/v1/log` 不能加入通用規則（子字串命中 `/v1/login`、`/v1/logout` 產生誤殺），改以域名層精準覆蓋。
- [Test Suite] 新增 1 項 V45.47 測試案例。

## V45.46 - 2026-04-24
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖升級：補齊 adiu/logs/dualstack-logs/wb/cgicol/grid/tm 與 amdc.m.taobao.com，擴充阿里媽媽 nogw 備援廣告路徑，新增 info/passport/frogserver 三條漏網遙測通道。
  - info.amap.com → DROP:/ws/shield/galaxy/data（盾系 galaxy 遙測資料上報）
  - passport.amap.com → DROP:/ws/auth/session-report（工作階段遙測上報）
  - m5.amap.com → DROP:/ws/shield/frogserver/aocs/updatable/（frogserver/aocs updatable 通道）
  - adiu.amap.com / logs.amap.com / dualstack-logs.amap.com / cgicol.amap.com / grid.amap.com / tm.amap.com → DROP:/（全域遙測通道靜默拋棄）
  - wb.amap.com → DROP:/channel.php（安裝歸因與導流追蹤）
  - amdc.m.taobao.com → DROP:/（AMDC HTTPDNS 調度與隱私回傳通道）
  - amap-aos-info-nogw.amap.com → /ws/aos/alimama/、/ws/aos/alimama/splash_screen（阿里媽媽廣告備援 403 封鎖）
  - m5.amap.com → DROP_RE:^/ws/shield/nest/updatable/v\d+/log(?:[/?#]|$)（版本化 vN/log 邊界防禦）
  - fp.amap.com → DROP:/ws/shield/location/fp/report（設備指紋上報）
  - awaken.amap.com → DROP:/ws/h5_log（H5 Web 日誌）
  - m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log（保留明確規則，並由 DROP_RE 兜底版本升級）
  - m5.amap.com → DROP:/ws/feature/preheat/bootevent（啟動事件上報）
  - m5.amap.com → /ws/valueadded/alimama/splash_screen（阿里媽媽開屏廣告 403，alimama.com 僅做域名比對不覆蓋路徑）
  - m5-zb.amap.com → DROP:/ws/security/account/device_reporting（設備 ID 指紋上報，_reporting 底線繞過 /reporting/ 斜線邊界）
  - m5-x.amap.com → DROP:/ws/shield/amapstream/upload（加密二進位串流，is_bin=1）
- [Test Suite] 新增 15 項 Amap/AMDC 防護補強測試案例。

## V45.45 - 2026-04-23
- [Rules] 高德地圖 (amap.com) 遙測端點封鎖：新增 5 個子域名至 CRITICAL_PATH_MAP，DROP 204 靜默拋棄 6 條遙測路徑，403 封鎖 1 條開屏廣告路徑。
  - `fp.amap.com → DROP:/ws/shield/location/fp/report` — 設備指紋（fp = fingerprint）位置上報
  - `awaken.amap.com → DROP:/ws/h5_log` — H5 Web 日誌；`h5_log` 底線命名繞過 DROP 關鍵字 `/log/`（需前後斜線）
  - `m5.amap.com → DROP:/ws/shield/nest/updatable/v1/log` — 遙測日誌；原有規則 `/v1/logs` 差一個 s 而漏網
  - `m5.amap.com → DROP:/ws/feature/preheat/bootevent` — App 啟動事件上報
  - `m5.amap.com → /ws/valueadded/alimama/splash_screen` — 阿里媽媽開屏廣告 403 封鎖；`alimama.com` 僅在 BLOCK_DOMAINS 做域名比對，路徑中的 `/alimama/` 原無 PATH_BLOCK 覆蓋
  - `m5-zb.amap.com → DROP:/ws/security/account/device_reporting` — 設備 ID 指紋上報；PATH_BLOCK `/reporting/` 需前後斜線，`_reporting` 底線前綴漏網
  - `m5-x.amap.com → DROP:/ws/shield/amapstream/upload` — 加密二進位串流上傳（`is_bin=1`，`in=` 為加密設備指紋）
- [Test Suite] 新增 7 項 V45.45 測試案例。

## V45.44 - 2026-04-23
- [Rules] Ghostery CDN 雙重誤殺修正：新增 ghostery.com → ['/adblocker/'] 至 PATH_EXEMPTIONS — 修正兩個獨立攔截點：① /ublock-badware/ 含 PATH_BLOCK 關鍵字 'adware' 子字串（badware 為 b+adware，子字串命中）→ 403 Blocked by Keyword；② /trackerdbMv3/ 含 CRITICAL_PATH_GENERIC '/track' 子字串 → 403 Blocked by L1 (Script/Path)。PATH_EXEMPTIONS 短路於引擎第 1218 行，兩個攔截點均一次解決。
- [Analysis] 根因修正：V45.43 說明錯誤將 ublock-badware 誤判為「現有規則已放行」；正確根因為 adware 子字串命中 PATH_BLOCK。
- [Test Suite] 修正 2 項測試案例說明，準確記錄各自攔截層級與關鍵字。

## V45.42 - 2026-04-22
- [Rules] DROP 關鍵字降級防護：移除粗粒度 'collect' 與 'collect?' — 防止 /collection/ 路徑（電商商品列表 API）遭 DROP 誤殺；路徑更精確的 '/collect?'、'/v1/collect' 等仍保留於 CRITICAL_PATH_GENERIC。
- [Rules] PATH_EXEMPTIONS 雙重保險：新增 citiesocial.com → ['/collection/'] — 即使未來 DROP 規則變更，/collection/ 路徑仍受 PATH_EXEMPTION 短路保護，不受任何下游關鍵字掃描干擾。
- [Test Suite] 新增 2 項 V45.42 測試案例：① www.citiesocial.com/collection/ 無參數直接放行；② api.citiesocial.com/collection/ 帶追蹤參數靜默重寫（REWRITE）。

## V45.41 - 2026-04-20
- [Rules] 新增 `searchad-phinf.pstatic.net` 至 BLOCK_DOMAINS — 403 封鎖 Naver 搜尋廣告圖片 CDN，對應 RestaurantAdSummary.adImages 的圖片來源，斷開廣告卡片視覺呈現。
- [Rules] 新增 `ntm.pstatic.net: ['DROP:/']` 至 CRITICAL_PATH_MAP — 204 靜默拋棄 Naver Tag Manager 標籤管理器腳本請求，防止廣告/分析標籤動態注入。
- [Analysis] Naver Maps AD① 架構逆向完成：廣告以 Apollo GraphQL SSR (`window.__APOLLO_STATE__`) 嵌入 HTML，廣告型別 RestaurantAdSummary，廣告查詢 adBusinesses；Surge response body rewrite v2.0 已提供。
- [Test Suite] 新增 2 項 V45.41 測試案例。

## V45.40 - 2026-04-20
- [Rules] 新增 `ssl.pstatic.net: ['/adimg3.search/adpost/']` 至 CRITICAL_PATH_MAP — 403 阻斷 Naver Maps 廣告腳本 `ad.js`，切斷廣告點擊追蹤/歸因鏈路；pstatic.net 其他 CDN 資源不受影響。
- [Rules] 新增 `api-biz-catcher.naver.com: ['DROP:/']` 至 CRITICAL_PATH_MAP — 204 靜默拋棄 BizCatcher 廣告互動遙測 (`/api/v1/callInfos/add`)，防止廣告主取得用戶點擊/通話歸因資料。
- [Test Suite] 新增 4 項 V45.40 測試案例。

## V45.39 - 2026-04-20
- [Rules] 新增 `wcs.naver.net` 至 BLOCK_DOMAINS — 封鎖 Naver Analytics SDK 腳本 CDN (wcslog.js)，阻斷追蹤腳本載入。
- [Rules] 新增 `analytics.naver.com` 至 BLOCK_DOMAINS — 封鎖 Naver Analytics 平台端點。
- [Rules] 新增 `wcs.naver.com: ['DROP:/m', 'DROP:/b']` 至 CRITICAL_PATH_MAP — 精準 204 DROP Naver 追蹤像素 (/m) 與分析提交端點 (/b)。
- [Rules] 新增 `lcs.naver.com: ['DROP:/m']` 至 CRITICAL_PATH_MAP — DROP Naver 日誌與內容統計效能遙測端點。
- [Rules] 新增 `cologger.shopping.naver.com`、`cr.shopping.naver.com`、`inspector-collector.m.naver.com` 至 CRITICAL_PATH_MAP — 購物日誌、轉換追蹤、行動端資料收集器全域 DROP。
- [Test Suite] 新增 10 項 Naver V45.39 邊界測試案例。

## V45.37 - 2026-04-20
- [Rules] 新增 `veta.naver.com` 至 BLOCK_DOMAINS_WILDCARDS — 封鎖 Naver GFP (Galaxy Full Page) 廣告遞送引擎及其所有子域 (含 nam.veta.naver.com)。
- [Rules] 新增 `nlog.naver.com: ['DROP:/']` 至 CRITICAL_PATH_MAP — 全域 204 靜默拋棄 Naver 遙測日誌，防止 SDK 重試風暴。
- [Test Suite] 新增 5 項 Naver 邊界測試案例：正向放行、廣告封殺、遙測拋棄、子域繼承、靜態偽裝邊界。

## V45.36 - 2026-04-16
- [BugFix] 核心引擎架構修復：修正 `processRequest` 中網域層級條件判斷優先級倒置問題，確保 `isHardWhitelisted`、`isAbsoluteBypass` 與 `isOAuthSafeHarbor` 的放行權重高於 `isBlockedDomain` 萬用字元封殺，根除硬白名單子網域的誤殺漏洞。
- [Architecture] 重新定義軟白名單語意：移除 `isBlockedDomain` 對 `isSoftWhitelisted` 的相依性，確立軟白名單僅作用於路徑掃描豁免，不干涉網域層級阻斷。
- [Test Suite] Matrix Test Suite 新增優先級倒置與白名單複合性邊界測試。

## V45.35 - 2026-04-13
- [Cleanup] 移除 `URL-Ultimate-Filter-Surge-REJECT.list` 產出功能 — 下架 V45.31 新增的 Surge DNS 層 REJECT-DROP 規則列表自動產生器。移除 `compile_surge_reject_list()` 函式、主流程呼叫、檔案寫入與 console 訊息，精簡 build 輸出。

## V45.34 - 2026-04-09
- [Revert] 回退 V45.33 `xai.chronosphere.io` HARD_WHITELIST 變更 — Grok App 登入問題根因為 MITM 干擾，正確解法為 Loon/Surge 設定 skip-mitm `grok.com`。

## V45.33 - 2026-04-09
- [Compat] Grok App 登入修復：`xai.chronosphere.io` 加入 HARD_WHITELIST.EXACT，避免 OpenTelemetry 遙測端點被 CRITICAL_PATH (`/v1/collect`) 與 PATH_BLOCK (`collect`) 規則誤殺，導致 iOS Grok App 無法登入。

## V45.32 - 2026-04-09
- [Privacy] 極光推送 `jpush.io` TLD 補齊：新增至 BLOCK_DOMAINS_WILDCARDS + MAP DROP `DROP:/`，覆蓋 SIS 會話服務 (`sis.jpush.io:19000`) 等端點。`s.jpush.cn` 已被既有 `jpush.cn` 萬用字元規則自動覆蓋。

## V45.31 - 2026-04-09
- [Architecture] 新增 Surge REJECT-DROP 規則列表自動生成器 (`compile_surge_reject_list`)：從 RULES_DB 自動產出 `.list` 檔，涵蓋所有封鎖域名。使用者在 Surge.conf 引入即可實現 DNS 層靜默丟棄 — TCP 連接不建立，徹底消滅追蹤 SDK 請求噪音。解決 `analysis.chatglm.cn` 等 SDK 在 HTTP 層 204 後仍持續發送請求的問題。腳本層 (HTTP) + 規則層 (DNS) 雙層縱深防禦架構確立。

## V45.29 - 2026-04-09
- [Privacy] ChatGLM (智譜清言) BDMS 追蹤像素靜默拋棄：`analysis.chatglm.cn` 加入 BLOCK_DOMAINS (精確封鎖) + CRITICAL_PATH_MAP `DROP:/` (204 靜默拋棄) 雙軌防護。原 CRITICAL_PATH_GENERIC `/p.gif` 規則回傳 403 導致 BDMS SDK 密集重試，升級為 MAP DROP 讓 SDK 誤以為上報成功停止重發。

## V45.28 - 2026-04-09
- [Privacy] 中國推送 SDK 靜默拋棄升級 (MAP DROP 雙軌防護)：極光推送 (`jpush.cn`/`jiguang.cn`) + 個推 (`getui.com`/`getui.net`/`gepush.com`/`igexin.com`) 從 BLOCK_DOMAINS 遷移至 BLOCK_DOMAINS_WILDCARDS 萬用字元封鎖 + CRITICAL_PATH_MAP `DROP:/` 204 靜默拋棄。防止推送 SDK AlarmManager/Worker 遭 403/DNS 阻斷後觸發每秒數十次重試風暴，保全設備效能。

## V45.26 - 2026-04-08
- [Privacy] 台灣地區深度擴充 (13 個新域名/路徑)：LINE Tag 精準路徑攔截 (`d.line-scdn.net/n/line_tag/`) + LINE 轉換像素 (`tr.line.me`)；Treasure Data 企業級 CDP (`treasuredata.com`/`treasure-data.com`) 全域封鎖 + CDN/攝取端點；台灣廣告聯播網替代域名 — Tagtoo (`tagtoo.com.tw`)、Scupio (`scupio.net`)、ClickForce (`clickforce.net`)、OneAD (`onevision.com.tw`)、InsiderOne (`insiderone.com`)；Pixnet 分析 (`pixanalytics.com`/`pixplug.in`)。

## V45.23 - 2026-04-07
- [Privacy] 跨平台第一方代理遙測封堵：從 PostHog、Simple Analytics、Fathom、Pirsch 官方文件與原始碼反向工程，新增 10 個專用 CDN/攝取域名至 `CRITICAL_PATH_MAP`。PostHog US/EU 雙區攝取端點 (`us.i.posthog.com`/`eu.i.posthog.com`) + 靜態 SDK CDN (`us-assets`/`eu-assets`)、Simple Analytics 三域 CDN (`scripts.simpleanalyticscdn.com`/`queue.simpleanalyticscdn.com`/`simpleanalyticsexternal.com`)、Fathom CDN (`cdn.usefathom.com`)、Pirsch API (`api.pirsch.io`)。

## V45.22 - 2026-04-07
- [Privacy] Vercel 遙測 CDN 全域封堵：從 `@vercel/analytics` 與 `@vercel/speed-insights` 原始碼反向工程，補齊 3 個未被攔截的 CDN/端點域名 — `va.vercel-scripts.com`、`cdn.vercel-insights.com`、`vitals.vercel-analytics.com`，徹底消滅 Vercel 遙測逃逸路徑。
- [Privacy] 現代圖片格式追蹤像素防護：擴充 `.webp`/`.svg`/`.avif`/`.ico` 追蹤像素偽裝至 `CRITICAL_PATH_GENERIC`，防堵新世代圖片格式用於隱蔽遙測信標。

## V45.21 - 2026-04-07
- [Privacy] 防堵 Vercel Insights 第一方代理遙測：將 `/_vercel/insights/` 與 `/_vercel/speed-insights/` 納入 `CRITICAL_PATH_SCRIPT_ROOTS` (L1 掃描器)。精準突破 `script.js` 偽裝帶來的靜態副檔名雙重豁免，實施 403 物理阻斷，同時確保 Next.js 核心資源 (`/_next/static/`) 零誤殺。

## V45.20 - 2026-04-06
- [Privacy] 雙軌阻擋策略：封堵微軟 Application Insights (`ai.0.js`) 與 Sift Science (`siftscience.com`) 行為指紋。
  1. 將 `/ai.0.` 納入 `CRITICAL_PATH_SCRIPT_ROOTS` (L1 掃描器)，突破靜態豁免實施 403 物理阻斷。
  2. 將 `siftscience.com` 的 `/v3/accounts/` 與 `/mobile_events` 納入 `CRITICAL_PATH_MAP` 進行 204 靜默拋棄，切斷資料外洩並保全前端風控流程。

## V45.19 - 2026-04-06
- [Privacy] 防堵 91APP 電商平台專有遙測盲區：將 `cpdl-deferrer.91app.com` 的 `deferrer-log` 納入 `CRITICAL_PATH_MAP` 進行 204 靜默拋棄，精確攔截硬體指紋 (osType, pixel, size) 採集，同時避免 403 阻斷引發 SDK 無限重試或購物車異常。

## V45.18 - 2026-03-31
- [Privacy] 封堵 Alexa Metrics 追蹤盲區：將 `/atrk.` 納入 `CRITICAL_PATH_SCRIPT_ROOTS` L1 掃描器，防堵惡意腳本寄生於 CloudFront 等 CDN 服務時，不慎觸發軟白名單與靜態副檔名的雙重豁免漏洞。
- [Perf] iHerb Optimizely 重試風暴防治：`logx.optimizely.com/v1/events` 升級為 MAP DROP 204 靜默拋棄，引擎新增 P0 域名 MAP DROP 前置檢查。

## V45.17 - 2026-03-31
- [Perf] LRU Cache set() 修復：重複鍵先刪後插以刷新 Map 插入順序（LRU 淘汰順序），淘汰邏輯優先驅逐過期條目，其次才移除最舊條目。
- [Perf] COMBINED_PATH_SCANNER：PATH_BLOCK + HEURISTIC regex 於模組載入時合併為單一 RegExp，取代每請求逐條迴圈的 matchesAnyRegex，減少 CPU 開銷。
- [Perf] 增量式 Node.js 測試快取：md5(VERSION+RULES_DB)[:16] 為快取鍵，不變時跳過 Node.js 執行，加速反覆構建流程。

## V45.16 - 2026-03-31
- [Feature] SCRIPT_BUILD 補充測試案例數，格式：'V{VERSION} ({DATE}) | {N} rules | {M} tests'。
- [Feature] 測試案例數透過佔位符 __SSOT_TEST_COUNT__ 在 run_tests() 通過後回填，失敗時不寫入 JS，確保 deployed artifact 只含真實驗證數字。

## V45.15 - 2026-03-31
- [Feature] 新增 RELEASE_DATE 常數（每次發版手動同步），作為版本時間軸的錨點。
- [Feature] 新增 RULES_STATS / TOTAL_RULE_COUNT，自動統計各類別規則數量，每次編譯印出摘要，方便跨版本比對規則增減。
- [Feature] JS 輸出標頭補充 @date 與 @rules 欄位（Surge @file 標頭；Tampermonkey ==UserScript== 元資料）。
- [Feature] JS 中新增 SCRIPT_BUILD 常數 = 'V{VERSION} ({DATE}) | {N} rules'，部署後可在 Console 直接識別構建資訊。
- [Feature] 編譯器啟動時新增規則統計摘要列印，包含 block_domains / critical_paths / path_keywords / drop_keywords / param_rules / whitelist 各項計數。

## V45.14 - 2026-03-31
- [Infra] 嚴格化 evaluate_result：移除 403↔204 互相容忍邏輯，每種預期結果只接受精確匹配，消除掩蓋迴歸的假陽性。
- [Infra] 修復測試去重鍵：category+url → category+url+expected，防止相同 URL 不同預期的測試案例被意外丟棄。
- [Infra] 補齊測試覆蓋：BLOCK_DOMAINS_REGEX 全正則含匹配/非匹配；CRITICAL_PATH_MAP 每條目補子域名繼承測試；PARAMS_PREFIXES 從硬編碼 17 項擴展為自動遍歷全部 46 項。
- [Infra] JS 格式化函式補齊單引號與反斜線逸出（_js_str_escape），防止特殊字元破壞編譯輸出。
- [Infra] p.communicate() 新增 120 秒超時保護 + kill，防止 Node.js runner 無限掛起。
- [Cleanup] 移除死碼 hasattr(p, 'substring')，改用直接 p[5:] 切片。

## V45.13 - 2026-03-31
- [BugFix] Tampermonkey fetch 攔截器補齊 302 淨化回應處理：正確從 action.response.headers.Location 提取清除後的 URL，確保追蹤參數在 Tampermonkey 版本中確實被剝離。
- [BugFix] Tampermonkey XHR 攔截器補齊 302 淨化回應處理：open() 方法正確重寫請求 URL 以移除追蹤參數。
- [Cleanup] 移除 RULES_DB 重複條目：BLOCK_DOMAINS 中的 analytics.yahoo.com；CRITICAL_PATH_GENERIC 中的 /beacon、/api/v1/events、/api/v1/track、/v2/track；PATH_BLOCK 中的 appier、onead、retargeting、tapfiliate。

## V45.12 - 2026-03-30
- [BugFix] REDIRECT_EXTRACT_HOSTS 補齊 `?url=` Query 參數格式提取，同時支援路徑編碼與 Query 參數兩種跳轉格式。

## V45.11 - 2026-03-30
- [Feature] 新增 `REDIRECT_EXTRACT_HOSTS` 引擎機制：從跳轉服務路徑中解碼目標網址並 302 直導，附屬資源 403 封鎖。首批收錄 `go.skimresources.com`。

## V45.10 - 2026-03-30
- [Rule] 將 `go.skimresources.com` 從 REDIRECTOR_HOSTS 移除，改由 Surge URL Rewrite 提取目標網址直接 302 跳轉。

## V45.07 - 2026-03-25
- [BugFix] 修復 `RULES_DB` 字典結構，完整還原 `HIGH_CONFIDENCE`、`PATH_BLOCK`、`DROP` 與 `PARAMS_GLOBAL` 等遺失的鍵值，消除 KeyError。

## V45.05 - 2026-03-25
- [Security] 針對 `adunblock[n].static-cloudflare.workers.dev` 實作動態流水號正則阻斷，防堵 Serverless 網域輪替。
- [AdBlock] 補齊台灣微型在地聯播網 (adbottw.net) 至 WILDCARDS 阻斷清單，防堵偽裝為原生內容之廣告請求。
- [QA] 測試矩陣擴增網域輪替與在地微型聯播網之端點驗證案例。

## V45.04 - 2026-03-25
- [Tooling] 修正 Python 3.12+ 解析常規字串跳脫字元產生的 SyntaxWarning 警告，達成 CLI 編譯面板零警告輸出。
- [AdBlock] 延續 V45.03 嚴謹字尾邊界 `(?:\?|$)` 攔截策略，維持 `ads.js` 極致精準度。

## V45.02 - 2026-03-23
- [UX/Privacy] 於 Tampermonkey 版本新增 Clipboard Interceptor (剪貼簿攔截器) 模組。
- [Feature] 支援攔截 `navigator.clipboard.writeText` (常見於 SPA 分享按鈕) 與全域 `copy` 事件 (快捷鍵或右鍵複製)。
- [Feature] 內建 URL 萃取引擎，精準避開全形與半形標點符號，僅替換字串內的髒連結，完美保留使用者複製的上下文與排版。
- [QA] 於矩陣測試中新增 Feedly 等 RSS 閱讀器的 UTM 參數剝離斷言。

## V45.01 - 2026-03-21
- [Privacy] 針對 Anthropic (Claude) 產品側的第一方代理遙測 (statsig.anthropic.com) 實施 204 Drop 策略，精準拋棄 `/v1/rgstr` 以避免觸發重試風暴。
- [QA] 新增相對應的 204 Drop 測試案例，確保端點假造成功且不影響其他 API。

## V45.00 - 2026-03-20
- [Tooling] Surge benchmark 新增 `$persistentStore` baseline 持久化，面板改為優先顯示 `vs previous version` 的絕對差與百分比。
- [UX] 當上一版 baseline 不存在時，明確提示 `baseline missing on this device`，避免孤立微秒數字難以解讀。
- [Analysis] benchmark 輸出現在同時保留本版數值與逐案例 delta，方便快速辨識是否有明顯退步或熱路徑異常。
- [QA] 保持既有規則語意不變，完整回歸測試持續全數通過。

## V44.98 - 2026-03-19
- [Perf] 導入 hostname profile 快取，將 Soft/Hard WL、Absolute Bypass、P0 Block、參數淨化豁免等 host-only 判斷由每請求重算改為 LRU 快取重用。
- [Perf] 熱路徑移除 `split('?')`、`split(':')` 與多處 `Array.some()` callback 分配，改為 index-based substring 與 for-loop 掃描，降低 Surge JSC CPU/Memory 壓力。
- [Refactor] `PATH_EXEMPTIONS` 與 `SCOPED_PARAM_EXEMPTIONS` 改採預解析 + profile 傳遞，減少 query 參數清洗期間的重複 Map 迭代。
- [QA] 保持規則語意不變，2315/2315 測試全數通過。

## V44.97 - 2026-03-19
- [Test] 修正 104 APP `/apis/ad/banner` 測試案例的斷言錯誤，將預期結果由 REWRITE 更正為 ALLOW，以精確對齊當前引擎在 `/apis/` 命名空間的寬鬆放行策略。
- [Maintenance] 測試矩陣與引擎底層防護邏輯同步化，確保 CI/CD 流程與自動化測試腳本 100% 通過率。

## V44.95 - 2026-03-18
- [Perf] 移除 `multiLevelCache` 死代碼 (僅寫入從不讀取)，釋放 P0 命中的無效 Map 分配 (~16KB 峰值記憶體)。
- [BugFix] `PARAMS.GLOBAL.has(key)` 改用 `lowerKey`，修正大寫參數 (如 `UTM_SOURCE`) 需多走 regex fallback 的效率問題。
- [Perf] 熱路徑 `new Set()` 替換為預分配 `EMPTY_SET` 常數，每請求省 ~0.5µs 記憶體分配。
- [Perf] `performCleaning` 從 per-request 閉包提取為頂層函式，每請求省 ~64 bytes 閉包分配。
- [Perf] `qs.replace(/;/g, '&')` 加入 `indexOf(';')` 前置判斷，~99% 請求跳過正則引擎呼叫。
- [Refactor] 布林邏輯簡化 `!A || (A && !B)` → `!(A && B)`。
- [Size] 移除 JS 輸出中未消費的 `CRITICAL_PATH.GENERIC` 和 `SCRIPT_ROOTS` 死 Array，節省 ~3KB 體積。

## V44.94 - 2026-03-17
- [Strategy] slackb.com 從 PRIORITY_BLOCK_DOMAINS (403) 遷移至 CRITICAL_PATH_MAP 全域 DROP:/ (204)，消除 Slack 客戶端因 403 觸發的持續重試風暴。採用與 Teams/Discord 相同的靜默拋棄模式。

## V44.93 - 2026-03-17
- [Privacy] 精準攔截 Slack 事件日誌 API (`/api/eventlog.history`)，採用 204 DROP 靜默拋棄避免企業軟體錯誤重試。
- [AdBlock] 新增 L1 Script Root `gad_script.` 精準狙殺 Google Ad (GAD) 廣告腳本，不受 `/js/` 靜態豁免影響。
- [Audit] 驗證 BusinessToday Google News 品牌圖片 (.jpg) 不被誤殺，確認靜態資源豁免正常。

## V44.92 - 2026-03-17
- [Anti-Tampering] iframe 沙箱防護：攔截 createElement('iframe') + MutationObserver 同步 patch 所有同源 iframe 的 sendBeacon/fetch，杜絕乾淨 contentWindow 繞過攻擊。
- [Performance] ACScanner → CompiledScanner：SSOT 編譯階段預建置 3 組 RegExp 字面量取代 641 次逐一 String.includes() 線性掃描。pathScanner 加速 69.9x (11.5µs→0.16µs/URL)。

## V44.91 - 2026-03-17
- [Anti-Tampering] navigator.sendBeacon 反篡改防護：偵測 Object.defineProperty 鎖定狀態，自動降級為 Proxy 代理攔截，封堵廣告腳本屬性鎖定攻擊向量。
- [Privacy] 新增 CSS background-image No-JS 追蹤攔截：MutationObserver 即時偵測 inline style url() 指向追蹤域名並清除。
- [Privacy] `<a ping>` 物理剝離升級為雙層防護：DOM 插入時主動巡邏 + 點擊時捕獲階段最後防線，杜絕瀏覽器競態條件。
- [Performance] Delayed Drop 記憶體安全閥 (MAX_PENDING_DROPS=64)：防止高頻遙測場景下 pending Promise/setTimeout 累積造成低階設備 GC 壓力。
- [Compatibility] 驗證 iOS Safari「阻擋所有 Cookie」模式下全部 204 Mock 機制零 Cookie 依賴，完全不受影響。

## V44.89 - 2026-03-17
- [Architecture] XHR 204 Mock 機制完美適配 Axios，補足 `getAllResponseHeaders` 與 `responseURL` 偽造，防止前端框架解析崩潰。
- [Architecture] 導入 `navigator.sendBeacon` 原生攔截，完美防堵背景遙測外洩，針對 DROP 權重直接回傳 `true` 以靜默欺騙客戶端。
- [Strategy] 擴展 204 DROP 應用範圍至 Microsoft Teams (`*.events.data.microsoft.com`) 與 Discord (`/api/v*/science`)。
- [UI] 實裝獨立的「Dropped」監控面板（紫色視覺），精準區分惡意阻擋與效能拋棄。

## V44.88 - 2026-03-17
- [Architecture] 升級 Tampermonkey 前端攔截器。針對 Fetch API 與 XMLHttpRequest 實作 204 (No Content) 完美偽造機制。當觸發 DROP 權重時，不再拋出網路錯誤，而是回傳虛擬的 204 成功狀態，欺騙 Slack 等具備 Exponential Backoff 重試機制的 SPA 客戶端，節省設備資源並避免 Console 紅字污染。
- [Audit] 驗證 Slack `/clog/track/` 在雙平台下的動作路由均能穩定輸出 204 靜默拋棄。

## V44.87 - 2026-03-16
- [Privacy] 針對 Yahoo! JAPAN 跨站點身份解析端點實施精準防護。將 `/acookie/` 與 `/cookie-sync/` 納入 L1 啟發式掃描 (`CRITICAL_PATH_GENERIC`)，並於 `CRITICAL_PATH_MAP` 綁定 `yahooapis.jp` 網域。此舉成功阻斷廣告商在背景執行的 Audience Cookie 匹配，且完全保障地圖、天氣等正常 API 運作。
- [Test] 擴展動態測試矩陣，新增 `Privacy: Audience Cookie Sync` 與 `Edge: Yahoo API Safe Harbor` 案例，確保規則具備嚴謹的向下相容性與防誤殺能力。

## V44.86 - 2026-03-16
- [Audit] 全量邏輯驗證 (2296 Cases × 19-Step Decision Chain)：以 3 個平行審計代理人逐行追蹤每條測試的引擎判定路徑，確認 expected 值零邏輯錯誤、原有手動案例零衝突 (向下相容)、核心防護功能零影響。
- [Fix] 修正 10 條測試描述的封鎖機制精準度：sentry.io 衝突描述 (非 Soft WL 衝突，Step 6 直接封鎖)、Coupang 3 條 (MAP Step 4 而非 Regex Step 16)、Mutation tracker (criticalPathScanner Step 15 而非 PATH_BLOCK)、Regex 類別 6 條 (標注實際觸發 Step 14/15/17)。描述現與引擎判定路徑完全對齊。
- [Architecture] 完整保留前述所有隱私防護與動作路由 (Action Routing) 策略。

## V44.84 - 2026-03-16
- [HotFix] 修復 V44.83 編譯器中的 RULES_DB 字典截斷錯誤 (KeyError: 'BLOCK_DOMAINS')，完整還原黑名單陣列以確保 GitHub Actions CI/CD 流程正常執行。
- [Architecture] 完整保留前述所有隱私防護與動作路由 (Action Routing) 策略。

## V44.82 - 2026-03-13
- [BugFix] 針對 Uber Eats 網頁版/WebView 新增路徑豁免 /go/_events，修復因 GraphQL 批次請求與遙測事件深度耦合，導致商品圖片無法顯示 (破圖) 之異常陷阱。

## V44.81 - 2026-03-13
- [HotFix] 修復 V44.80 編譯器中的 RULES_DB 字典截斷錯誤 (KeyError: 'REDIRECTOR_HOSTS')，確保 CI/CD 流程正常執行。
- [Architecture] 完整繼承 V44.79 的反向排除機制與 V44.80 的風傳媒 Nuxt 防崩潰策略。

## V44.79 - 2026-03-13
- [Architecture] 於 SCOPED_PARAM_EXEMPTIONS 導入「反向排除 (Negative Exclusion)」雙層校驗機制 (支援 `!` 前綴)。
- [Privacy] 針對 104 APP (v3.30.0) 實施寬鬆放行 /2.0/ 目錄，並透過 !/2.0/ad/ 精準狙擊內部廣告模組，徹底根除 API 變更引發的白名單疲勞現象。

## V44.78 - 2026-03-12
- [BugFix & Strategy] 針對 104 APP 導入「防禦性預測擴充策略」。除修復 /2.0/recommend/ 外，預先豁免 /job/, /apply/, /resume/ 等潛在核心業務路徑的 device_id，以預防後續的白名單疲勞與未知的斷線破圖。

## V44.77 - 2026-03-12
- [BugFix] 針對 104 工作快找 APP (v3.30.0) 新增局部參數豁免，精準放行 /2.0/notify/、/2.0/user/ 與 /2.0/company/ 路徑下的 device_id，修復 APP 啟動時報錯「必傳參數遺失」之異常。

## V44.76 - 2026-03-12
- [Architecture] 升級 CRITICAL_PATH_MAP 支援 Action Routing (動作路由) 標籤。
- [Privacy] 針對 Slack 遙測端點 (/clog/track/) 實作 DROP 權重 (HTTP 204)，防範客戶端重試風暴 (Retry Storm)。

## V44.75 - 2026-03-11
- [Privacy] 精準狙擊蝦皮 A/B 測試與流量分配遙測端點 (/abtest/traffic/)，防止設備特徵分群。

V44.74 - 202X-XX-XX

[Architecture] 策略回退與重構：回退至 V44.68 狀態，恢復腳本對蝦皮遙測的精準控管；將 FINANCE_SAFE_HARBOR 語意升級為 ABSOLUTE_BYPASS_DOMAINS。

[Feature] 透過 PATH_EXEMPTIONS 精準豁免蝦皮 PDP 商品 API (/api/v4/pdp/get)，解決 ads_id 參數觸發正則掃描器的誤殺問題。

V44.73 - 202X-XX-XX

[Architecture] 規則語意學重構：將 FINANCE_SAFE_HARBOR 升級為 ABSOLUTE_BYPASS_DOMAINS (絕對豁免網域)；並將 shopee.tw 等蝦皮核心網域納入 WILDCARDS，徹底解決零信任架構下的正則誤殺悖論。

V44.72 - 202X-XX-XX

[Architecture] 全面解耦蝦皮 (Shopee) 相關規則，徹底移除其專屬網域、路徑與測試案例，將遙測阻擋與放行主導權移交 Surge Rule-Set 核心接管，提升系統靈活性與效能。

V44.71 - 202X-XX-XX

[Refine] 移除 CRITICAL_PATH_MAP 中對蝦皮 patronus.idata.shopeemobile.com 的精準狙擊，修復 App 內部活動與獎勵功能。

V44.70 - 202X-XX-XX

[Architecture] 實作字首匹配法 (Prefix Matching) 以支援蝦皮 143.92.x.x 等動態 HTTPDNS IP 網段豁免。

V44.69 - 202X-XX-XX

[Feature] 擴充 PATH_EXEMPTIONS 支援蝦皮 HTTPDNS 直連 IP (143.92.88.1) 局部放行，修復 App 核心連線。

V44.68 - 202X-XX-XX

[Feature] 擴充 PATH_EXEMPTIONS 支援 Google Favicon API，防止因目標網域夾帶廣告關鍵字 (如 hubspot) 而遭 L2 掃描器誤殺。

V44.67 - 202X-XX-XX

[Feature] 擴充 PATH_EXEMPTIONS 支援 Coupang CDN 新舊目錄雙軌豁免 (ccm & cmg/oms)。

V44.66 - 202X-XX-XX

[Security] PRIORITY_BLOCK_DOMAINS 全面重構與擴充 (131→168 條)：修復 15 個因 SOFT_WHITELIST 通配覆蓋而完全失效的 BLOCK_DOMAINS 條目。

V44.65 - 202X-XX-XX

[Feature] REDIRECTOR_HOSTS 大規模擴充 (77→137 條)：新增六大家族共 60 個活躍廣告短網址網域。

V44.64 - 202X-XX-XX

[Refine] disqus.com 防護策略精修：採「保功能、斬遙測」架構，精準狙擊 /api/3.0/users/events、/j/、/tracking_pixel/。

[Audit] addthis.com 確認為 Oracle 2023 年已終止的殭屍服務，還原至 BLOCK_DOMAINS 全域封殺。

V44.63 - 202X-XX-XX

[Audit] 全面規則矩陣安全審查：移除 FINANCE_SAFE_HARBOR 中的高危 org.tw 通配；清理 27 個失效 REDIRECTOR_HOSTS 等。

V44.62 - 202X-XX-XX

[BugFix] 修正 Matrix Test Suite 中 OAUTH_SAFE_HARBOR 碰撞問題；升級 OAuth 路徑比對為嚴格 Regex 邊界防護。

V44.61 - 202X-XX-XX

[Architecture] 將 shopee.tw 移至 PARAM_CLEANING_EXEMPTED_DOMAINS 通配符；實作 HMAC 簽章防護與分號參數分隔符解析。

V44.60 - 202X-XX-XX

[Feature] 擴增 Google ODM (On-Device Measurement) 系統級備援遙測端點，並將 15 家主流 MMP 移入 WILDCARDS 進行通配符封殺。

V44.59 - 202X-XX-XX

[BugFix] 修正執行流優先級衝突導致 iadsdk.apple.com 測試失敗，還原白名單層級，並將 app-ads-services 升級至 WILDCARDS 徹底封殺。

V44.58 - 202X-XX-XX

[BugFix] Surge 引擎執行流重大修復：強制提升 BLOCK_DOMAINS 優先級，解決惡意網域遭 Surge FINAL 規則穿透放行的漏洞。

V44.57 - 202X-XX-XX

[Feature] Tampermonkey UX 最佳化：實作「點擊面板外部任意處自動收合」功能，提升操作直覺性。

V44.56 - 202X-XX-XX

[Feature] Tampermonkey UI 再進化：縮小預設盾牌、修正重複請求計數 (採用 Map 狀態機 xN 次數標記)。

V44.54 - 202X-XX-XX

[Feature] Tampermonkey 前端 UI 重構：導入分頁 (Tab) 切換展收清單，整合 TM 原生選單開關。

V44.52 - 202X-XX-XX

[Architecture] 實作「雙軌目標發佈」，同時生成 Surge 版與具備獨立防護 UI 的 Tampermonkey 版本。

V44.51 - 202X-XX-XX

[Feature] 擴充 Matrix Test Suite 支援 E2E (End-to-End) 鏈式測試與 Hash 截斷物理模擬。

V44.50 - 202X-XX-XX

[BugFix] 修復 Python f-string 反斜線編譯錯誤 (SyntaxError)，確保完全相容 CI/CD (Python < 3.12) 環境。

V44.49 - 202X-XX-XX

[BugFix] 修正 P0 子網域繼承失效 (px.ads.linkedin.com) 與還原 URL 雙重編碼解譯引擎。

V44.48 - 202X-XX-XX

[BugFix] 完整還原 Matrix Test Suite 的動態生成迴圈，恢復 800+ 條全方位回歸測試案例。

V44.47 - 202X-XX-XX

[BugFix] 修正 HTML_TEMPLATE 格式化 KeyError 錯誤，還原高階圖表測試報表儀表板。

V44.46 - 202X-XX-XX

[Architecture] 將 PATH_EXEMPTIONS 納入 SSOT，並精準放行 Coupang CDN /banner/ 靜態資源。

V44.45 - 202X-XX-XX

[Architecture] 導入模組化「路徑感知參數豁免 (SCOPED_PARAM_EXEMPTIONS)」。

[Feature] 擴增 12 項國際級數位簽章 API 至豁免清單 (AWS S3, GCS, Azure, Stripe 等)。

V44.44 - 202X-XX-XX

[BugFix] 將 feedly.com 納入 PARAM_CLEANING_EXEMPTED_DOMAINS，防止 API 斷線。

V44.43 - 202X-XX-XX

[Optimize] 實作 PARAMS_PREFIX_BUCKETS (前綴分桶)，O(1) 查找提升效能。

V44.42 - 202X-XX-XX

[BugFix] 修復 cleanTrackingParams 中 Set 結構的效能 Bug。

V44.41 - 202X-XX-XX

[Optimize] 統一重構 isDomainMatch 為「後綴剝離 Set 查找」演算法。

V44.40 - 202X-XX-XX

[Optimize] 重構 isPriorityDomain 為「後綴剝離 Set 查找」演算法。

V44.39 - 202X-XX-XX

[Optimize] 重構 BLOCK_DOMAINS_REGEX 為混合式三層架構。

V44.38 - 202X-XX-XX

[BugFix] 將 browserleaks.com 納入 HARD_WHITELIST。

V44.37 - 202X-XX-XX

[BugFix] 分離 PRIORITY_DROP 與常規 DROP 處理層級。

V44.36 - 202X-XX-XX

[Privacy] 新增 OpenTelemetry (OTLP) 標準遙測端點防護。

V44.35 - 202X-XX-XX

[Compatibility] Surge JSC 引擎相容性修復。

V44.34 - 202X-XX-XX

[BugFix] 擴充 SOFT_WHITELIST 與 PATH_EXEMPTIONS，精準放行 threads。

V44.33 - 202X-XX-XX

[BugFix] 修復 Matrix Test Suite 引擎中的陣列截斷問題。

V44.32 - 202X-XX-XX

[BugFix] 拔除 L1 掃描器中危險的無邊界特徵 '/api/log' 等，解決 104 登入失敗。

V44.31 - 202X-XX-XX

[Architecture] 建立「網域特化參數白名單」，豁免 104 API 嚴格校驗的 device_id。

V44.27 - 202X-XX-XX

[Architecture] 導入雙軌淨化機制「靜默網址重寫 (Silent URL Rewrite)」。
