# Apify Store & MCP Portfolio Reconnaissance: Live Go/No-Go Report

**Date:** November 27, 2026 | **Operator Location:** Cairo, Egypt | **Portfolio Target:** 5–8 Verified Actors (80% Global B2B & MCP / 20% High-Budget KSA & UAE)  
**Monetization Model:** Pay-Per-Event (PPE) only (`Profit = 0.80 × Revenue − Platform Compute/Proxy Cost`)  
**Compliance:** Public commercial records only — zero Egyptian resident PII (Egypt PDPL compliant).

---

## 1. Executive Summary Table (Phase 4 Live Technical Inspection)

We live-tested the Top 10 ranked targets from [shortlist.md](file:///c:/Users/omarn/Downloads/apifynichehunter/reports/shortlist.md) plus targeted low-WAF Global/KSA candidates from Phase 1/2 (`Salla KSA`, `Vinted`, `Turo`, `Ashby/Lever ATS`, `ImportYeti`) using both raw Python HTTP/JSON probes ([tech_probe.py](file:///c:/Users/omarn/Downloads/apifynichehunter/scripts/tech_probe.py)) and live Chromium DevTools inspection from Egypt.

| Rank / Source | Platform | Portfolio Split | Score | Endpoint Pattern | Anti-Bot / Proxy Tier | Official MCP Gap | Est. Net Margin | Verdict |
|---:|---|---|---:|---|---|---|---:|---|
| #1 | **Greenhouse ATS Job Boards** | Global B2B | **89** | Direct REST JSON (`boards-api.greenhouse.io/v1/...`) | None · **Datacenter / Direct** (128 MB) | No official Greenhouse job-board MCP | **~78%** | **GO** |
| #4 | **TED Europa EU Tenders** | Global B2G | **84** | Direct REST JSON (`POST api.ted.europa.eu/v3/notices/search`) | None on API (UI is 405 AWS WAF) · **Datacenter / Direct** | No official TED Europa MCP | **~79%** | **GO** |
| #5 | **SAM.gov US Federal Contracts** | Global B2G | **84** | Direct HAL+JSON (`sam.gov/api/prod/sgs/v1/search/`) | None on API · **Datacenter / Direct** | No official SAM.gov MCP | **~79%** | **GO** |
| #9 | **Etimad Saudi Tenders** | KSA B2G | **80** | Direct JSON XHR (`AllSupplierTendersForVisitorAsync`) | None on direct async endpoint · **Datacenter / Direct** | No official Etimad MCP | **~77%** | **GO** |
| #11 | **Salla KSA D2C Storefronts** | KSA E-Com | **78** | Direct Store JSON (`api.salla.dev/store/v1/products`) | None on `api.salla.dev` · **Datacenter / Direct** | No official Salla catalog MCP | **~77%** | **GO** |
| Backup (Lane C) | **Ashby & Lever Startup ATS** | Global B2B | — | Direct REST JSON (`api.ashbyhq.com` & `api.lever.co`) | None on public board APIs · **Datacenter / Direct** | No official Ashby/Lever MCP | **~78%** | **GO** |
| #3 | **Clutch.co B2B Agencies** | Global B2B | **85** | Chromium SSR HTML (139,578 agencies) | Cloudflare (403 raw HTTP; 200 Chromium) · **TLS/Browser + DC/Res** | No official Clutch MCP | **~68%** | **CONDITIONAL GO** |
| Backup (Lane C) | **ImportYeti Supply Chain** | Global B2B | — | Next.js RSC SSR HTML + `/api/ep` | Cloudflare JSD (200 in Chromium & Python) · **TLS/Playwright hybrid** | No official ImportYeti MCP | **~71%** | **CONDITIONAL GO** |
| #6 | **PropertyFinder UAE/KSA** | KSA/UAE | **83** | HTML SSR (no JSON listing XHR) | AWS WAF JS SDK + reCAPTCHA · **Residential ($8/GB)** | No official PropertyFinder MCP | ~58% | **CONDITIONAL GO (Deferred)** |
| #2 | **G2 Software & Reviews** | Global B2B | **88** | Blocked before render | 403 Cloudflare + DataDome Device Check · **Residential ($8/GB)** | — | — | **NO-GO** |
| #7 | **Albert Heijn (Dutch Groceries)** | Global | **83** | Blocked before render | 403 Akamai Access Denied (Egypt IP & API) · **NL Residential ($8/GB)** | — | — | **NO-GO** |
| #8 | **Capterra SaaS Reviews** | Global B2B | **82** | Blocked before render | 403 Cloudflare Turnstile Managed Challenge · **Residential ($8/GB)** | — | — | **NO-GO** |
| #10 | **ProductHunt Launches** | Global B2B | **79** | Blocked before render | 403 Cloudflare Managed Challenge · **Residential ($8/GB)** | — | — | **NO-GO** |
| #12 | **Vinted Resale** | Global | **76** | Session-gated API | Cloudflare + first-party DataDome (`dd.vinted.lt`) · **Residential ($8/GB)** | — | — | **NO-GO** |
| #14 | **Turo Car Rentals** | Global | **74** | Browser-gated quote API | Cloudflare + interactive bot challenge on search · **Residential ($8/GB)** | — | — | **NO-GO** |

---

## 2. Live Technical Inspection Log (Verified From Cairo, Egypt)

1. **Greenhouse ATS (`#1`, Score 89) — `GO`**
   - **Probed:** `GET https://boards-api.greenhouse.io/v1/boards/anthropic/jobs` -> **HTTP 200 JSON** (634 jobs in a single payload; keys: `jobs`, `meta`, `absolute_url`, `internal_job_id`, `location`, `metadata`, `id`, `updated_at`, `requisition_id`, `title`, `company_name`, `first_published`, `language`, `application_deadline`). Note: `job-boards.greenhouse.io/stripe` redirected to `stripe.com/careers/search` (Next.js SSR), so the Actor should accept Greenhouse board tokens AND auto-resolve custom career URLs.
   - **Proxy / Margin:** Zero anti-bot on `boards-api.greenhouse.io`. Runs on **128 MB RAM** with **Datacenter/No Proxy** (`~$0.02/1,000` jobs). Incumbent `bytepulselabs/greenhouse-job-scraper` (1,448 users) is failing at **62.20% 30-day success rate** with an unanswered bug issue.
2. **TED Europa (`#4`, Score 84) — `GO`**
   - **Probed:** Web UI `https://ted.europa.eu/en/search/result` returned **HTTP 405 AWS WAF CAPTCHA** (`x-amzn-waf-action: captcha`). However, `POST https://api.ted.europa.eu/v3/notices/search` with JSON body `{"query": "classification-cpv = 72000000", "fields": ["ND", "PD", "TI"], "limit": 3, "page": 1}` returned **HTTP 200 pure JSON** (`notices`, `totalNoticeCount`, `iterationNextToken`, `timedOut`) with zero anti-bot!
   - **Proxy / Margin:** Direct HTTP/JSON on **128 MB RAM**, zero residential proxy needed. Beats `dltik/ted-europa-scraper` (55 users, 3.00 rating, **$5.00/1k**).
3. **SAM.gov (`#5`, Score 84) — `GO`**
   - **Probed:** Both browser and Python `GET https://sam.gov/api/prod/sgs/v1/search/?index=opp&page=0&size=25&mode=search&responseType=json&is_active=true` returned **HTTP 200 `application/hal+json`** from Cairo CloudFront PoP (`_embedded.results[]`, `title`, `solicitationNumber`, `publishDate`, `modifiedDate`, `responseDate`, `type`, `award.awardee.ueiSAM`, `organizationHierarchy`).
   - **Proxy / Margin:** Direct HTTP/JSON on **128 MB RAM**, zero residential proxy. Beats `jungle_synthesizer/samgov-scraper` (180 users, **1.00 rating**).
4. **Etimad Saudi Tenders (`#9`, Score 80) — `GO`**
   - **Probed:** Browser click pagination triggered F5 BIG-IP Shape Security (`/TSPD/`), **but** direct `GET https://tenders.etimad.sa/Tender/AllSupplierTendersForVisitorAsync?PageSize=6&PublishDateId=5&pageNumber=1` from Python in Egypt returned **HTTP 200 pure JSON** (`data`, `totalCount`, `pageSize`, `currentPage`, plus 43 commercial tender fields including `tenderId`, `referenceNumber`, `tenderName`, `branchName`, `agencyName`, `tenderStatusName`, `condetionalBookletPrice`, `lastOfferPresentationDate`, `offersOpeningDate`, `tenderActivityName`, `remainingDays`).
   - **Proxy / Margin:** Direct HTTP/JSON on **128 MB RAM** (with polite concurrency `<=3` and Datacenter proxy rotation if throttled). Massively undercuts `dottti/etimad-awards` (65.74% 30d success, **$30.00/1k** awards!).
5. **Salla Saudi D2C Storefronts (`#11`, Score 78) — `GO`**
   - **Probed:** Live storefront `https://sa.aldakheeloud.com/ar` loaded HTTP 200 from Egypt (`1517141131` store identifier embedded in HTML/meta tags) and called `GET https://api.salla.dev/store/v1/products?source=categories&source_value[]=1378565741`. Testing `api.salla.dev/store/v1/products` directly in Python with `Store-Identifier: 1517141131` returned **HTTP 200 pure JSON** (`status`, `success`, `data`, `cursor`, plus 66 fields per SKU: `id`, `sku`, `name`, `price`, `regular_price`, `sale_price`, `currency`, `is_available`, `is_out_of_stock`, `quantity`, `brand`, `category`, `rating`, `gtin`).
   - **Proxy / Margin:** Direct HTTP/JSON on **128–256 MB RAM**, zero browser needed. Beats thin 14–29 user incumbents (`$2.00–$2.50/1k`).
6. **Ashby & Lever Startup ATS (Lane C Backup) — `GO`**
   - **Probed:** `GET https://api.ashbyhq.com/posting-api/job-board/linear` (HTTP 200 JSON, 30 jobs, keys: `id`, `title`, `department`, `team`, `employmentType`, `location`, `isRemote`, `publishedAt`, `jobUrl`, `applyUrl`) and `GET https://api.lever.co/v0/postings/palantir?mode=json` (HTTP 200 JSON, 305 jobs, keys: `id`, `text`, `categories`, `createdAt`, `country`, `workplaceType`, `hostedUrl`, `applyUrl`). Zero anti-bot, **128 MB RAM**, Datacenter/Direct.
7. **Clutch.co (`#3`, Score 85) — `CONDITIONAL GO`**
   - **Probed:** Raw urllib returned 403 (`cf-mitigated: challenge`), while headless Chromium from Egypt loaded `https://clutch.co/agencies/digital-marketing` at **HTTP 200** cleanly without Turnstile, rendering full SSR HTML cards (139,578 agencies, company name, website redirect, rating, review count, min project size, hourly rate, employee count, location).
   - **Proxy / Margin:** Requires headless browser (`Playwright` / TLS-impersonating client) + Datacenter/ISP proxy fallback (`~$0.40–$0.90/1k` compute+proxy). Pricing at **$4.50/1k** clears ~68%+ net margin while beating `piotrv1001/clutch-listings-scraper` (1,320 users, **60.91% 30d success, 1.00 rating**, `$3.00/1k`).
8. **ImportYeti Supply Chain (Lane C Backup) — `CONDITIONAL GO`**
   - **Probed:** Both Python urllib and Chromium loaded `https://www.importyeti.com/company/apple` at **HTTP 200** (276–300 KB SSR HTML containing total sea shipments, est. spend, full supplier tables, annual frequency, and Top 10 HTS codes), though Cloudflare JSD telemetry runs in the background.
   - **Proxy / Margin:** Use TLS-impersonating HTTP (`curl_cffi`/Playwright fallback) + Datacenter/Residential hybrid. Because `zen-studio/importyeti-scraper` (695 users) charges **$6.99/1k**, pricing at **$4.99/1k** clears **~71% net margin** even with occasional proxy rotation.
9. **PropertyFinder UAE/KSA (`#6`, Score 83) — `CONDITIONAL GO (Deferred behind Etimad & Salla)`**
   - **Probed:** Loads HTTP 200 SSR HTML in Chromium from Egypt (202 on raw urllib), with active AWS WAF JS SDK telemetry + Google reCAPTCHA aframe and no public JSON search XHR. Reliable scale scraping forces residential proxies ($8/GB) + headless browser, compressing net margin below 60–65% unless priced >=$4.50–$6.00/1k. Kept on reserve behind Etimad & Salla.
10. **Hard `NO-GO` Targets (WAF / Residential Traps):**
    - **G2 (`#2`):** 403 Cloudflare + DataDome Device Check (`geo.captcha-delivery.com`).
    - **Albert Heijn (`#7`):** 403 Akamai Access Denied from Egypt IP on both `ah.nl` and `api.ah.nl`.
    - **Capterra (`#8`):** 403 Cloudflare Managed Challenge / Turnstile.
    - **ProductHunt (`#10`):** 403 Cloudflare Managed Challenge.
    - **Vinted (`#12`):** Cloudflare + first-party DataDome (`dd.vinted.lt/js`).
    - **Turo (`#14`):** Cloudflare + interactive bot verification on search pagination.

---

## 3. Prioritized Portfolio Build Queue (8 Actors: 6 Global B2B/MCP + 2 KSA/B2G = 75% / 25% Split)

Ordered **#1 (fastest/highest-confidence quick win) → #8**:

### Build #1 — Greenhouse ATS Jobs & Hiring Signals MCP (`GO`)
- **SEO Actor Title & Slug:** `Greenhouse Jobs & Hiring Signals Scraper (MCP Ready)` — `greenhouse-jobs-mcp-scraper`
- **Target URLs & Endpoint:** `GET https://boards-api.greenhouse.io/v1/boards/{company_slug}/jobs?content=true` (plus optional HTML fallback if a company redirects `job-boards.greenhouse.io/{slug}`)
- **PDPL-Safe Output Schema:** `job_id`, `internal_job_id`, `company_slug`, `company_name`, `title`, `department`, `location_name`, `is_remote`, `first_published`, `updated_at`, `requisition_id`, `absolute_url`, `description_html` (optional toggle)
- **MCP Tool Description (`mcp.apify.com`):** *"Fetch structured open job postings, departments, office locations, and hiring velocity from any company's public Greenhouse board for GTM sales triggers, recruiting, and labor-market analysis."* Input: `{ "companySlugs": ["anthropic", "figma"], "includeContent": false, "departmentFilter": "", "maxJobsPerCompany": 200 }`
- **PPE Pricing:** `apify-actor-start` enabled (5s free compute) + **`$0.90 / 1,000 jobs`** (platform usage bundled) + `minimalMaxTotalChargeUsd: 0.05`. Beats `bytepulselabs/greenhouse-job-scraper` (1,448u, **62.20% sr**, $2.00/1k) and `fantastic-jobs/greenhouse-jobs-api` ($2.00/1k).
- **Compute / Margin Math:** 128 MB RAM, HTTP/JSON, Direct/Datacenter proxy (~$0.02/1k cost). `0.80 × $0.90 − $0.02 = $0.70/1k` (**~78% net margin**).
- **Est. Build Time & Rationale:** **2 days.** Cleanest single JSON endpoint in the entire sweep + highest incumbent failure pain (1,448 users at 62.2% sr).

### Build #2 — TED Europa EU Public Procurement Tenders MCP (`GO`)
- **SEO Actor Title & Slug:** `TED Europa EU Tenders & Procurement API Scraper (MCP Ready)` — `ted-europa-tenders-mcp`
- **Target URLs & Endpoint:** `POST https://api.ted.europa.eu/v3/notices/search` (bypasses the 405 AWS WAF CAPTCHA on the web UI)
- **PDPL-Safe Output Schema:** `notice_id` (`ND`), `publication_date` (`PD`), `title_multilingual` (`TI`), `cpv_codes`, `buyer_name`, `buyer_country`, `contract_nature`, `estimated_value_eur`, `submission_deadline`, `notice_url`
- **MCP Tool Description (`mcp.apify.com`):** *"Query official European Union public procurement notices, CPV categories, contract values, and bid deadlines directly from TED Europa's v3 search API."* Input: `{ "cpvCodes": ["72000000"], "country": "DEU", "query": "", "publishedAfter": "2026-11-01", "maxResults": 100 }`
- **PPE Pricing:** `apify-actor-start` enabled + **`$1.50 / 1,000 notices`** (bundled) + `minimalMaxTotalChargeUsd: 0.05`. Undercuts `dltik/ted-europa-scraper` (55u, 3.00 rating, **$5.00/1k**) by 70%.
- **Compute / Margin Math:** 128 MB RAM, Direct REST JSON, no proxy needed (~$0.02/1k cost). `0.80 × $1.50 − $0.02 = $1.18/1k` (**~79% net margin**).
- **Est. Build Time & Rationale:** **2 days.** Pure unauthenticated POST JSON API; solves AWS WAF UI blocks automatically.

### Build #3 — SAM.gov US Federal Contracts & Awards MCP (`GO`)
- **SEO Actor Title & Slug:** `SAM.gov Federal Contracts, RFPs & Awards Scraper (MCP Ready)` — `sam-gov-contracts-mcp`
- **Target URLs & Endpoint:** `GET https://sam.gov/api/prod/sgs/v1/search/?index=opp&page={page}&size=25&mode=search&responseType=json&is_active=true`
- **PDPL-Safe Output Schema:** `notice_id`, `solicitation_number`, `title`, `notice_type`, `is_active`, `publish_date`, `modified_date`, `response_deadline`, `naics_code`, `set_aside_code`, `agency_hierarchy`, `awardee_name`, `awardee_uei`, `description_text`, `sam_url`
- **MCP Tool Description (`mcp.apify.com`):** *"Search active US federal contract opportunities, RFPs, set-asides, and contract awardees on SAM.gov for GovCon pipeline monitoring."* Input: `{ "keyword": "software", "activeOnly": true, "noticeTypes": ["o", "k", "p"], "naics": "", "maxResults": 100 }`
- **PPE Pricing:** `apify-actor-start` enabled + **`$1.50 / 1,000 notices`** (bundled) + `minimalMaxTotalChargeUsd: 0.05`. Beats `jungle_synthesizer/samgov-scraper` (180u, **1.00 rating**) and `scrapesage/sam-gov-scraper` ($2.50/1k).
- **Compute / Margin Math:** 128 MB RAM, Direct HAL+JSON, no proxy needed (~$0.02/1k cost). `0.80 × $1.50 − $0.02 = $1.18/1k` (**~79% net margin**).
- **Est. Build Time & Rationale:** **2–3 days.** Live-verified unauthenticated HAL+JSON endpoint from Cairo CloudFront PoP.

### Build #4 — Etimad Saudi Government Tenders & Awards MCP (`GO` — KSA)
- **SEO Actor Title & Slug:** `Etimad Saudi Tenders & Gov Awards Scraper (MCP Ready)` — `etimad-saudi-tenders-mcp`
- **Target URLs & Endpoint:** `GET https://tenders.etimad.sa/Tender/AllSupplierTendersForVisitorAsync?PageSize=24&PublishDateId=5&pageNumber={page}`
- **PDPL-Safe Output Schema:** `tender_id`, `reference_number`, `tender_number`, `tender_name`, `tender_type`, `tender_status`, `agency_name`, `branch_name`, `primary_activity`, `booklet_price_sar`, `financial_fees_sar`, `publish_date`, `inquiry_deadline`, `submission_deadline`, `offers_opening_date`, `remaining_days`, `inside_ksa`, `detail_url`
- **MCP Tool Description (`mcp.apify.com`):** *"Extract live Saudi government procurement tenders, RFP deadlines, issuing agencies, and booklet fees from Etimad for KSA B2B contractors and bid-intelligence agents."* Input: `{ "publishDateWindow": 5, "activityFilter": "", "maxTenders": 120 }`
- **PPE Pricing:** `apify-actor-start` enabled + **`$3.00 / 1,000 tenders`** (bundled) + `minimalMaxTotalChargeUsd: 0.10`. Massively undercuts `dottti/etimad-awards` (65.74% sr, **$30.00/1k** awards!) and captures high-value KSA B2G budgets.
- **Compute / Margin Math:** 128 MB RAM, HTTP/JSON, Direct/Datacenter proxy with polite concurrency (`<=3` req/s, ~$0.08/1k cost). `0.80 × $3.00 − $0.08 = $2.32/1k` (**~77% net margin**).
- **Est. Build Time & Rationale:** **2–3 days.** Direct public JSON endpoint works cleanly from Egypt without browser overhead.

### Build #5 — Ashby & Lever Startup ATS Jobs MCP (`GO`)
- **SEO Actor Title & Slug:** `Ashby & Lever Tech Jobs Scraper (MCP Ready)` — `ashby-lever-jobs-mcp`
- **Target URLs & Endpoints:** `GET https://api.ashbyhq.com/posting-api/job-board/{slug}` and `GET https://api.lever.co/v0/postings/{slug}?mode=json`
- **PDPL-Safe Output Schema:** `ats_provider` (`ashby`/`lever`), `company_slug`, `job_id`, `title`, `department`, `team`, `employment_type`, `location`, `is_remote`, `workplace_type`, `published_at`, `job_url`, `apply_url`
- **MCP Tool Description (`mcp.apify.com`):** *"Retrieve structured engineering, GTM, and AI startup job openings from Ashby and Lever public job boards in a unified JSON schema."* Input: `{ "ashbySlugs": ["linear"], "leverSlugs": ["palantir"], "remoteOnly": false, "maxJobsPerBoard": 200 }`
- **PPE Pricing:** `apify-actor-start` enabled + **`$0.90 / 1,000 jobs`** (bundled) + `minimalMaxTotalChargeUsd: 0.05`. Undercuts `bovi/greenhouse-lever-ashby-job-scraper` ($1.50/1k), `fantastic-jobs/ashby-jobs-api` ($2.00/1k), and `memo23/career-site-ats-jobs-api` ($4.00/1k).
- **Compute / Margin Math:** 128 MB RAM, Direct REST JSON, no proxy needed (~$0.02/1k cost). `0.80 × $0.90 − $0.02 = $0.70/1k` (**~78% net margin**).
- **Est. Build Time & Rationale:** **2 days.** Reuses 70% of Build #1's schema/pagination architecture for instant portfolio velocity.

### Build #6 — Salla Saudi D2C Storefront Catalog & Price Monitor MCP (`GO` — KSA)
- **SEO Actor Title & Slug:** `Salla Saudi Store Catalog & Price Monitor (MCP Ready)` — `salla-store-catalog-mcp`
- **Target URLs & Endpoint:** Auto-extract `Store-Identifier` from merchant HTML (`cdn.files.salla.network/theme/{store_id}/...` or meta tags) -> query `GET https://api.salla.dev/store/v1/products?source=categories&source_value[]={cat_id}` (cursor pagination)
- **PDPL-Safe Output Schema:** `store_domain`, `store_id`, `product_id`, `sku`, `gtin`, `mpn`, `name`, `category`, `brand`, `price`, `regular_price`, `sale_price`, `currency`, `is_on_sale`, `is_available`, `is_out_of_stock`, `quantity`, `rating`, `discount_ends`, `product_url`
- **MCP Tool Description (`mcp.apify.com`):** *"Extract full product catalogs, SAR prices, discounts, SKUs, and live stock availability from any Saudi Salla e-commerce storefront."* Input: `{ "storeUrls": ["https://sa.aldakheeloud.com"], "categoryIds": [], "maxProductsPerStore": 500 }`
- **PPE Pricing:** `apify-actor-start` enabled + **`$1.50 / 1,000 products`** (bundled) + `minimalMaxTotalChargeUsd: 0.05`. Undercuts `abdulwhab95/salla-catalog-scraper` (14u, **$2.50/1k**) and `almoutasem_nabil/salla-zid-store-scraper` ($3.00/1k).
- **Compute / Margin Math:** 128–256 MB RAM, HTTP/JSON with Datacenter proxy for initial Store-Identifier fetch (~$0.04/1k cost). `0.80 × $1.50 − $0.04 = $1.16/1k` (**~77% net margin**).
- **Est. Build Time & Rationale:** **3 days.** Zero browser overhead; `api.salla.dev` returns 66 rich commercial fields per SKU.

### Build #7 — ImportYeti US Importer & Supplier Intelligence MCP (`CONDITIONAL GO`)
- **SEO Actor Title & Slug:** `ImportYeti US Importers & Supplier Intelligence (MCP Ready)` — `importyeti-suppliers-mcp`
- **Target URLs & Endpoint:** `GET https://www.importyeti.com/company/{company_slug}` (Next.js RSC SSR HTML + `/api/ep`)
- **PDPL-Safe Output Schema:** `company_name`, `company_slug`, `hq_address`, `total_sea_shipments`, `est_annual_spend`, `top_suppliers[]` (`supplier_name`, `country`, `shipments_count`, `share_pct`), `top_hts_codes[]`, `source_url`
- **MCP Tool Description (`mcp.apify.com`):** *"Extract public US customs sea-shipment histories, overseas supplier relationships, and HTS product codes for any company on ImportYeti."* Input: `{ "companySlugs": ["apple", "nike"], "includeSupplierTable": true }`
- **PPE Pricing:** `apify-actor-start` enabled + **`$4.99 / 1,000 company/supplier records`** (bundled) + `minimalMaxTotalChargeUsd: 0.15`. Undercuts `zen-studio/importyeti-scraper` (695u, **$6.99/1k**).
- **Compute / Margin Math:** 512 MB RAM, `curl_cffi`/Playwright fallback + Datacenter/Residential hybrid (~$0.45/1k cost). `0.80 × $4.99 − $0.45 = $3.54/1k` (**~71% net margin**).
- **Est. Build Time & Rationale:** **3–4 days.** Condition: validate TLS-impersonated batch throughput (`100` companies) on Apify cloud before scaling marketing; fall back to Playwright if Cloudflare JSD throttles datacenter IPs.

### Build #8 — Clutch.co B2B Agency Directory & Reviews MCP (`CONDITIONAL GO`)
- **SEO Actor Title & Slug:** `Clutch.co B2B Agencies, Rates & Reviews Scraper (MCP Ready)` — `clutch-agencies-mcp-scraper`
- **Target URLs & Endpoint:** `https://clutch.co/{category_path}?page={n}` (Chromium SSR HTML cards)
- **PDPL-Safe Output Schema:** `company_name`, `profile_url`, `website_url`, `location`, `rating`, `review_count`, `verification_tier`, `min_project_size`, `hourly_rate`, `employee_count`, `service_focus[]`, `review_summary`
- **MCP Tool Description (`mcp.apify.com`):** *"Search and extract verified B2B agencies on Clutch.co by service category, location, hourly rate, minimum project budget, and client review score."* Input: `{ "categoryUrls": ["https://clutch.co/agencies/digital-marketing"], "maxAgencies": 200 }`
- **PPE Pricing:** `apify-actor-start` enabled + **`$4.50 / 1,000 agencies`** (bundled). Beats `piotrv1001/clutch-listings-scraper` (1,320u, **60.91% 30d sr, 1.00 rating**, `$3.00/1k`) and `curious_coder/clutch-scraper` (1,000u, 61d stale, `$5.00/1k`) via reliability.
- **Compute / Margin Math:** 1,024 MB Playwright/TLS + ISP/Datacenter proxy (~$0.55/1k cost). `0.80 × $4.50 − $0.55 = $3.05/1k` (**~68% net margin**).
- **Est. Build Time & Rationale:** **4–5 days.** Condition: keep concurrency conservative (`<=3`) and test residential vs ISP proxy cost on 1,000-agency benchmark so residential bandwidth never erodes the 65% margin floor.

---

## 4. Day-1 Publishing & Apify Store Visibility Checklist

Before launching Actor #2, complete this sequence on Actor #1 (`greenhouse-jobs-mcp-scraper`):

1. **Complete Apify Identity Verification First:** Verify your creator identity in Apify Console (`Settings -> Billing / Payouts & Identity`) so Store listings and PPE payouts are enabled without unverified-creator suppression.
2. **Configure 2026 Pay-Per-Event (PPE) Properly:**
   - Enable **`apify-actor-start`** (grants 5s free compute).
   - Bundle all platform compute & proxy costs directly into your primary result event price (`$0.90/1k`) — never pass separate CU/proxy charges to users.
   - Set **`minimalMaxTotalChargeUsd`** (e.g., `$0.05`–`$0.15`) so micro-runs and MCP agent calls are profitable and predictable.
3. **Optimize for `mcp.apify.com` Discovery:**
   - Provide strict JSON Schema types, clear `description` strings, and realistic `prefill`/`example` values in `.actor/input_schema.json`.
   - Define `.actor/output_schema.json` and dataset `views` with strictly PDPL-safe commercial fields.
   - Write a crisp `README.md` with sample JSON output and an explicit MCP prompt example.
4. **Verify Public Store Visibility Before Launching Actor #2:**
   - Confirm Actor #1 appears publicly in Store search via:
     `GET https://api.apify.com/v2/store?username=<your-apify-username>`
     *(IMPORTANT: test WITHOUT `includeUnrunnableActors=true` so you confirm real public Store visibility and runnability for external buyers and MCP agents).*
