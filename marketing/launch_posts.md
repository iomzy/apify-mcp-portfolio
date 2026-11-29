# Zero-Ad Distribution & Launch Posts (`iOmz` Apify & MCP Portfolio)

Ready-to-paste, high-signal, non-spammy community posts engineered to bring your first **15–50 real B2B/developer users** without spending \$1 on ads.

---

## 1. Reddit `r/apify` — Technical Show & Tell (Greenhouse + Ashby/Lever ATS)

**Title:** `Built lightweight 128 MB HTTP/JSON Actors for Greenhouse, Ashby & Lever ATS boards (MCP-ready, $0.90/1k)`

**Body:**
> I kept running into bloated browser scrapers or broken Actors (60% success rates) just to monitor competitor hiring velocity across Greenhouse, Ashby, and Lever boards.
>
> Since all three ATS platforms expose clean public JSON posting APIs (`boards-api.greenhouse.io`, `api.ashbyhq.com`, `api.lever.co`), I built two lean Python Actors running on **128 MB RAM with zero proxies required**:
>
> - **Greenhouse Jobs & Hiring Signals (MCP Ready):** https://apify.com/iomz/greenhouse-jobs-mcp-scraper
> - **Ashby & Lever Tech Jobs (MCP Ready):** https://apify.com/iomz/ashby-lever-jobs-mcp
>
> **What makes them clean for automation & MCP (`mcp.apify.com`):**
> - Accepts bare slugs (`anthropic`, `figma`, `linear`, `palantir`) OR full board URLs
> - Enriches departments via `/departments` even when `includeContent: false` (so you don't download megabytes of HTML just to filter by `Engineering` or `Sales`)
> - Sorts newest-first with a `postedWithinDays` filter (1, 7, 30 days) for daily hiring-signal alerts
> - Gracefully logs 404 board tokens instead of crashing your batch run
> - Bundled PPE pricing (`$0.90 / 1,000 jobs`, platform usage included, `minMaxCharge: $0.05`)
>
> Happy to add extra filters or ATS providers if anyone has feedback!

---

## 2. Reddit `r/n8n` — Free Workflow Template Drop (Competitor Hiring Radar)

**Title:** `Free n8n workflow: Daily competitor hiring-signal tracker (Greenhouse + Ashby + Lever -> Slack / Google Sheets)`

**Body:**
> Built a lightweight daily workflow in n8n that watches competitor career pages (Greenhouse, Ashby, Lever) and pings Slack whenever a target company opens a new role in Engineering, AI, or Sales posted in the last 24 hours.
>
> Instead of running Playwright or paying for expensive enrichment seats, it calls two 128 MB JSON-only Apify Actors (`iomz/greenhouse-jobs-mcp-scraper` and `iomz/ashby-lever-jobs-mcp`, ~$0.0009/job with compute included) on a daily Schedule Trigger and deduplicates by `jobId`.
>
> **How it works (4 nodes):**
> 1. **Schedule Trigger** (Daily 08:00 UTC)
> 2. **HTTP Request (Apify Run Sync)** → calls `iomz~greenhouse-jobs-mcp-scraper` with `postedWithinDays: 1`
> 3. **IF Node** → only continue when new jobs > 0
> 4. **Slack / Google Sheets** → posts company, title, department, location, remote flag, and apply link
>
> *(Attach `marketing/n8n/competitor_hiring_radar.json` as a GitHub Gist or paste the JSON block in the comments!)*

---

## 3. LinkedIn Post — B2B Supply Chain & Procurement Intelligence (ImportYeti + SAM.gov + TED Europa)

**Text:**
> Most AI agents fail at B2B research for one boring reason: they try to browse JS-heavy portals instead of calling structured data tools.
>
> Over the last week, I shipped a small suite of 128–256 MB, MCP-ready data tools on Apify (`mcp.apify.com`) covering **public procurement, B2B hiring signals, and US supply-chain customs data** — zero browsers, clean JSON schemas:
>
> 1. **ImportYeti Importers & Suppliers (`$4.99/1k`):** Extracts sea-shipment history, top overseas suppliers, HS codes, and recent Bills of Lading directly from server-rendered RSC payloads.
> 2. **TED Europa EU Tenders (`$1.50/1k`):** Queries TED's official v3 Search API directly (bypassing the web UI's AWS WAF CAPTCHA) by CPV code and EU country.
> 3. **SAM.gov US Federal Contracts (`$1.50/1k`):** Direct HAL+JSON extractor for active solicitations, deadlines, agency hierarchies, and awards.
> 4. **Greenhouse + Ashby/Lever ATS (`$0.90/1k`):** 24-hour hiring-signal feeds for GTM and recruiting teams.
>
> If you're wiring Claude, Cursor, or n8n to live B2B market data, you can plug any of these straight into `mcp.apify.com`:
> https://apify.com/iomz
>
> Which B2B dataset is still painful for your AI workflows to pull reliably?

---

## 4. Arabic / GCC LinkedIn Post — Etimad & Salla KSA Intelligence

**Text:**
> للشركات والموردين في السوق السعودي (B2B & E-Commerce):
>
> أطلقت أداتين سريعتين لاستخراج البيانات التجارية العامة مباشرة بصيغة JSON منظمة (ومناسبة للربط مع n8n و Claude/ChatGPT عبر MCP):
>
> 1️⃣ **منافسات اعتماد (Etimad Saudi Tenders):** استخراج المنافسات الحكومية العامة، الجهات الحكومية، الأنشطة، قيمة الكراسة، ومواعيد التقديم المتبقية تلقائياً يومياً.
> https://apify.com/iomz/etimad-saudi-tenders-mcp
>
> 2️⃣ **متاجر سلة (Salla Catalog & Price Monitor):** متابعة أسعار المنتجات، العروض، الـ SKU، وتوفر المخزون لمتاجر سلة بالريال السعودي بدون متصفحات ثقيلة.
> https://apify.com/iomz/salla-store-catalog-mcp
>
> *(ملاحظة: الأدوات تستخرج السجلات التجارية العامة فقط بدون أي بيانات شخصية للأفراد.)*
>
> لو شغال في أتمتة المبيعات أو المشتريات في الخليج وجربتها، شاركني إيه الفلاتر الإضافية اللي تحتاجها!
