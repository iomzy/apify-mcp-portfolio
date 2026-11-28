# Apify Store & MCP Portfolio Shortlist (Top 15 + Rejected Graveyard)

**Date:** November 27, 2026 | **Strategy Split:** 80% Global B2B & MCP Gaps (12/15) / 20% High-Budget KSA & UAE (3/15) | **Compliance:** Public commercial records only (Egypt PDPL compliant)

## 1. Sweep & Audit Scope
- **Apify Store API (`/v2/store` + `/v2/acts`):** 94 keywords across Lanes A–D, 1,856 unique Actors discovered, 528 detail-enriched via `/v2/acts/<username>~<slug>` (`data/apify_api_sweep.json`).
- **GitHub Stale Scraper Sweep:** 41 stale/MENA scraper repos analyzed with open issue checks (`data/github_stale.json`).
- **Lane D Community & Paid Demand:** `apify.com/ideas` (20 commercial/MCP Open-to-Develop requests), `upwork.com` (15 recent commercial scraping jobs), and Reddit `r/apify` & `r/webscraping` (15 demand/broken-Actor threads).
- **Surgical Competitor Audit:** 20 candidates (16 Global B2B/MCP + 4 KSA/UAE) audited across Apify Store pages, Issues tabs, Pricing schedules, and README compute footprints (`data/supply_audit.json`).
- **Deterministic Scoring:** All totals and kill-filters computed via `py scripts/score.py` (`data/scored_results.json`).

## 2. Top 15 Ranked Apify & MCP Targets

| Rank | Target | Lane | Split | Total | Demand (25) | Supply (25) | B2B/MCP (20) | Margin (20) | SEO (10) | Top Incumbent (Users / 30d SR / Price) |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | [Greenhouse ATS Job Boards](https://boards.greenhouse.io/) | C | Global | **89** | 22 | 20 | 19 | 19 | 9 | [bytepulselabs/greenhouse-job-scraper](https://apify.com/bytepulselabs/greenhouse-job-scraper) (1448u, 62.2%, $2.0/1k) |
| 2 | [G2 Software Products & Reviews](https://www.g2.com/) | C | Global | **88** | 23 | 24 | 18 | 13 | 10 | [omkar-cloud/g2-product-scraper](https://apify.com/omkar-cloud/g2-product-scraper) (1378u, 49.47%, $0.5/1k) |
| 3 | [Clutch.co B2B Agencies & Reviews](https://clutch.co/) | C | Global | **85** | 21 | 22 | 18 | 15 | 9 | [piotrv1001/clutch-listings-scraper](https://apify.com/piotrv1001/clutch-listings-scraper) (1320u, 60.91%, $3.0/1k) |
| 4 | [TED Europa EU Public Procurement Tenders](https://ted.europa.eu/) | C | Global | **84** | 17 | 21 | 19 | 19 | 8 | [dltik/ted-europa-scraper](https://apify.com/dltik/ted-europa-scraper) (55u, 100.0%, $5.0/1k) |
| 5 | [SAM.gov Federal Procurement Contracts](https://sam.gov/) | C | Global | **84** | 18 | 20 | 19 | 19 | 8 | [jungle_synthesizer/samgov-scraper](https://apify.com/jungle_synthesizer/samgov-scraper) (180u, 100.0%, $1.0/1k) |
| 6 | [PropertyFinder (UAE / KSA / Egypt)](https://www.propertyfinder.ae/) | B | KSA/UAE | **83** | 22 | 23 | 16 | 13 | 9 | [dhrumil/propertyfinder-scraper](https://apify.com/dhrumil/propertyfinder-scraper) (1508u, 66.67%, $4.0/1k) |
| 7 | [Dutch Supermarkets (Albert Heijn / Jumbo)](https://www.ah.nl/) | D | Global | **83** | 20 | 21 | 17 | 17 | 8 | [harvestedge/dutch-supermarkets-all-11](https://apify.com/harvestedge/dutch-supermarkets-all-11) (185u, 94.54%, $5.0/1k) |
| 8 | [Capterra B2B Software & Reviews](https://www.capterra.com/) | C | Global | **82** | 20 | 23 | 17 | 13 | 9 | [epctex/capterra-scraper](https://apify.com/epctex/capterra-scraper) (878u, 0.0%, $3.5/1k) |
| 9 | [Etimad Saudi Government Tenders](https://tenders.etimad.sa/) | B | KSA/UAE | **80** | 18 | 21 | 17 | 16 | 8 | [dottti/etimad-awards](https://apify.com/dottti/etimad-awards) (17u, 65.74%, $30.0/1k) |
| 10 | [ProductHunt Launches & Makers](https://www.producthunt.com/) | C | Global | **79** | 17 | 19 | 17 | 18 | 8 | [memo23/producthunt-scraper](https://apify.com/memo23/producthunt-scraper) (477u, 82.28%, $0.8/1k) |
| 11 | [Salla & Zid Merchant Storefronts](https://salla.sa/) | A | KSA/UAE | **78** | 16 | 19 | 16 | 19 | 8 | [abdulwhab95/salla-catalog-scraper](https://apify.com/abdulwhab95/salla-catalog-scraper) (14u, 100.0%, $2.5/1k) |
| 12 | [Vinted Resale Marketplace](https://www.vinted.com/) | C | Global | **76** | 20 | 20 | 14 | 13 | 9 | [kazkn/vinted-smart-scraper](https://apify.com/kazkn/vinted-smart-scraper) (1162u, 55.4%, $2.5/1k) |
| 13 | [TI.com (Texas Instruments Semiconductor Stock)](https://www.ti.com/) | D | Global | **75** | 18 | 23 | 15 | 13 | 6 | Zero Apify supply |
| 14 | [Turo Car Rental Pricing & Availability](https://turo.com/) | D | Global | **74** | 19 | 18 | 15 | 14 | 8 | [knagymate/apify-turo-scraper](https://apify.com/knagymate/apify-turo-scraper) (228u, 91.63%, $5.0/1k) |
| 15 | [Faire B2B Wholesale Marketplace](https://www.faire.com/) | C | Global | **73** | 15 | 19 | 16 | 15 | 8 | [saswave/faire-brand-scraper](https://apify.com/saswave/faire-brand-scraper) (140u, 100.0%, $13.0/1k) |

## 3. Top 15 Evidence & Receipt Details

### #1 Greenhouse ATS Job Boards — **89/100** (Global | Lane C)
- **Target URL:** https://boards.greenhouse.io/
- **Commercial & MCP Gap:** Structured tech/SaaS job feed across thousands of company Greenhouse boards for recruiting & sales-trigger MCP tools. *No official Greenhouse public job-board MCP; GTM hiring triggers & recruiting feed*
- **Demand Receipt (apify_store_broken_incumbent):** bytepulselabs/greenhouse-job-scraper has 1,448 users at only 62.2% 30d success rate; fantastic-jobs has 1,123 users at 3.00 rating — [https://api.apify.com/v2/store?search=greenhouse&limit=30](https://api.apify.com/v2/store?search=greenhouse&limit=30)
- **Competitor [bytepulselabs/greenhouse-job-scraper](https://apify.com/bytepulselabs/greenhouse-job-scraper):** 1448 total users, 71 MAU, 62.2% 30d success (4571 runs), modified 25d ago, pricing `$1.40-$2.00/1k (platform included)`, compute clues: *Lightweight Crawlee HTTP/Node (256 MB default, Datacenter proxy; no Playwright)*; Issue: [Getting error while running the actor](https://apify.com/bytepulselabs/greenhouse-job-scraper/issues/getting-error-while-Ow1d9P9Rj5V9o0wiN) (8 months ago, answered=False)
- **Competitor [fantastic-jobs/greenhouse-jobs-api](https://apify.com/fantastic-jobs/greenhouse-jobs-api):** 1123 total users, 112 MAU, 99.9% 30d success (1033 runs), modified 31d ago, pricing `$1.20-$2.00/1k (platform included)`, compute clues: *Pre-scraped/LLM-enriched DB lookup (512 MB recommended above 2k jobs)*; Issue: [Add 24-Hour Job Filtration & Improve Result Count for Recent Listings](https://apify.com/fantastic-jobs/greenhouse-jobs-api/issues/add-24hour-job-filtr-6g1huX1LZnda6qv0r) (5 months ago, answered=True)

### #2 G2 Software Products & Reviews — **88/100** (Global | Lane C)
- **Target URL:** https://www.g2.com/
- **Commercial & MCP Gap:** B2B SaaS product intelligence, ratings, buyer sentiment & competitor battlecards via MCP/API. *No official G2 MCP server; AI sales battlecard & SaaS sentiment lookups*
- **Demand Receipt (apify_store_broken_incumbent):** omkar-cloud/g2-product-scraper has 1,378 users at 49.47% 30d success; powerai/g2-product-reviews-scraper has 780 users at 52.14% success (1.68 rating); zen-studio/g2-reviews-scraper has 1,249 users (2.69 rating, $6.49/1k) — [https://api.apify.com/v2/store?search=g2&limit=30](https://api.apify.com/v2/store?search=g2&limit=30)
- **Competitor [omkar-cloud/g2-product-scraper](https://apify.com/omkar-cloud/g2-product-scraper):** 1378 total users, 181 MAU, 49.47% 30d success (1140 runs), modified 3d ago, pricing `$0.35-$0.50/1k reviews, $1.75-$2.50/1k profiles (Under maintenance)`, compute clues: *256 MB memory, page caching 1-30 days; flagged Under maintenance on Store*; Issue: [Uncaught Exception Errors](https://apify.com/omkar-cloud/g2-product-scraper/issues/uncaught-exception-e-1XP46T0ovzFz1lLfa) (3 months ago (last comment 1 mo ago), answered=True)
- **Competitor [powerai/g2-product-reviews-scraper](https://apify.com/powerai/g2-product-reviews-scraper):** 780 total users, 12 MAU, 52.14% 30d success (140 runs), modified 72d ago, pricing `$4.99/1k + $0.09 Actor start`, compute clues: *External secure API wrapper service (10 reviews/page)*; Issue: [It failed with an erro](https://apify.com/powerai/g2-product-reviews-scraper/issues/it-failed-with-an-er-lKMUOPiiuiYx5Z6dl) (5 months ago, answered=False)

### #3 Clutch.co B2B Agencies & Reviews — **85/100** (Global | Lane C)
- **Target URL:** https://clutch.co/
- **Commercial & MCP Gap:** B2B agency/vendor directory, hourly rates, min project size, verified client reviews & service lines. *No official Clutch MCP server; B2B agency vendor sourcing by rate/min-project*
- **Demand Receipt (apify_store_broken_incumbent):** piotrv1001/clutch-listings-scraper has 1,320 users at 60.91% 30d success (1.00 rating); saswave/clutch-company-scraper has 255 users at 72.48% success (52d stale); curious_coder has 1,000 users at $5/1k (61d stale) — [https://api.apify.com/v2/store?search=clutch&limit=30](https://api.apify.com/v2/store?search=clutch&limit=30)
- **Competitor [piotrv1001/clutch-listings-scraper](https://apify.com/piotrv1001/clutch-listings-scraper):** 1320 total users, 9 MAU, 60.91% 30d success (110 runs), modified 13d ago, pricing `$3.00/1k all plans + $0.00005 start`, compute clues: *Paginates Clutch.co directory pages via Next links; no browser mentioned*
- **Competitor [saswave/clutch-company-scraper](https://apify.com/saswave/clutch-company-scraper):** 255 total users, 19 MAU, 72.48% 30d success (258 runs), modified 52d ago, pricing `$0.60-$0.90/1k + $0.00005 start`, compute clues: *README states no proxies required, optimized HTTP runtime*

### #4 TED Europa EU Public Procurement Tenders — **84/100** (Global | Lane C)
- **Target URL:** https://ted.europa.eu/
- **Commercial & MCP Gap:** Official EU public tenders, procurement notices, CPV codes & contract awards for B2G sales teams & AI agents. *No official TED Europa MCP server; EU B2G public procurement intelligence*
- **Demand Receipt (apify_store_thin):** Top TED Europa Actor (dltik/ted-europa-scraper) has only 55 users, 3.00 rating, $5/1k; zero official MCP server — [https://api.apify.com/v2/store?search=ted%20europa&limit=30](https://api.apify.com/v2/store?search=ted%20europa&limit=30)
- **Competitor [dltik/ted-europa-scraper](https://apify.com/dltik/ted-europa-scraper):** 55 total users, None MAU, 100.0% 30d success (177 runs), modified 7d ago, pricing `unverified_rate_limited`, compute clues: *unverified_rate_limited*

### #5 SAM.gov Federal Procurement Contracts — **84/100** (Global | Lane C)
- **Target URL:** https://sam.gov/
- **Commercial & MCP Gap:** US federal RFPs, contract awards, NAICS codes & solicitation deadlines for GovCon teams. *No official SAM.gov MCP server; US federal RFP & contract awards for GovCon agents*
- **Demand Receipt (apify_store_weak_thin):** Top Actor jungle_synthesizer/samgov-scraper has 180 users and 1.00 rating; next has 72 users — [https://api.apify.com/v2/store?search=sam.gov&limit=30](https://api.apify.com/v2/store?search=sam.gov&limit=30)
- **Competitor [jungle_synthesizer/samgov-scraper](https://apify.com/jungle_synthesizer/samgov-scraper):** 180 total users, None MAU, 100.0% 30d success (748 runs), modified 4d ago, pricing `unverified_rate_limited`, compute clues: *unverified_rate_limited*
- **Competitor [scrapesage/sam-gov-scraper](https://apify.com/scrapesage/sam-gov-scraper):** 72 total users, None MAU, 100.0% 30d success (257 runs), modified 29d ago, pricing `unverified_rate_limited`, compute clues: *unverified_rate_limited*

### #6 PropertyFinder (UAE / KSA / Egypt) — **83/100** (KSA/UAE | Lane B)
- **Target URL:** https://www.propertyfinder.ae/
- **Commercial & MCP Gap:** Commercial & residential property price comps, inventory turnover, brokerage analytics & yields. *No official PropertyFinder MCP server; real-estate comps & yields via mcp.apify.com*
- **Demand Receipt (apify_store_broken_giant):** Top scraper dhrumil/propertyfinder-scraper has 1,508 users but only 66.67% 30d success rate (3.74 rating); easyapi has 288 users and 1.00 rating — [https://api.apify.com/v2/store?search=propertyfinder&limit=30](https://api.apify.com/v2/store?search=propertyfinder&limit=30)
- **Competitor [dhrumil/propertyfinder-scraper](https://apify.com/dhrumil/propertyfinder-scraper):** 1508 total users, 3 MAU, 66.67% 30d success (15 runs), modified 4d ago, pricing `$2.00-$4.00/1k + 5x residential multiplier + 2x at 4GB RAM (Under maintenance)`, compute clues: *Multi-threaded 2GB RAM default; residential proxy adds 5x cost multiplier*
- **Competitor [easyapi/propertyfinder-listing-scraper](https://apify.com/easyapi/propertyfinder-listing-scraper):** 288 total users, 3 MAU, 92.86% 30d success (28 runs), modified 206d ago, pricing `$2.99/1k + $0.09 start (7 months stale)`, compute clues: *Stealth browser technology + built-in proxy support*; Issue: [Problem (duplicate)](https://apify.com/easyapi/propertyfinder-listing-scraper/issues/problem-duplicate-LxokVPObIbzftBFXq) (a year ago, answered=False)

### #7 Dutch Supermarkets (Albert Heijn / Jumbo) — **83/100** (Global | Lane D)
- **Target URL:** https://www.ah.nl/
- **Commercial & MCP Gap:** Daily grocery SKU price comparison, promotions & store catalog tracking. *No official Albert Heijn/Jumbo MCP server; daily EU grocery price comparison*
- **Demand Receipt (upwork_paid_job):** $300 Upwork job for daily price comparison across 12 Dutch supermarkets (Albert Heijn, Jumbo, Lidl, etc.) — [https://www.upwork.com/jobs/Grocery-span-class-highlight-price-span-comparison-span-class-highlight-web-span-app-with-daily-span-class-highlight-price-span-data-location-search-and_~022115858278628331479/?referrer_url_path=/nx/search/jobs/](https://www.upwork.com/jobs/Grocery-span-class-highlight-price-span-comparison-span-class-highlight-web-span-app-with-daily-span-class-highlight-price-span-data-location-search-and_~022115858278628331479/?referrer_url_path=/nx/search/jobs/)
- **Demand Receipt (apify_store_stale):** Top multi-supermarket Actor harvestedge/dutch-supermarkets-all-11 (185u) and albert-heijn-api (67u) are both 183 days stale at $5/1k — [https://api.apify.com/v2/store?search=albert%20heijn&limit=30](https://api.apify.com/v2/store?search=albert%20heijn&limit=30)
- **Competitor [harvestedge/dutch-supermarkets-all-11](https://apify.com/harvestedge/dutch-supermarkets-all-11):** 185 total users, 13 MAU, 94.54% 30d success (238 runs), modified 183d ago, pricing `$5.00/1k all plans (platform included)`, compute clues: *Hybrid requests + BeautifulSoup + Playwright; 700ms sequential throttle*; Issue: [More a question then an issue...](https://apify.com/harvestedge/dutch-supermarkets-all-11/issues/more-a-question-then-fhRizeAqaEynriePY) (7 months ago, answered=True)
- **Competitor [harvestedge/albert-heijn-api](https://apify.com/harvestedge/albert-heijn-api):** 67 total users, 6 MAU, 96.0% 30d success (50 runs), modified 183d ago, pricing `$5.00/1k all plans (platform included)`, compute clues: *Lightweight direct API client calling Albert Heijn mobile API; no browser*

### #8 Capterra B2B Software & Reviews — **82/100** (Global | Lane C)
- **Target URL:** https://www.capterra.com/
- **Commercial & MCP Gap:** B2B SaaS pricing tiers, features & customer review extraction for competitive intelligence. *No official Capterra MCP server; SaaS pricing & buyer review analysis*
- **Demand Receipt (apify_store_broken_incumbent):** epctex/capterra-scraper has 878 users with 0.0% 30d success rate (3.39 rating); zen-studio/capterra-reviews-scraper has 816 users at 82.86% success — [https://api.apify.com/v2/store?search=capterra&limit=30](https://api.apify.com/v2/store?search=capterra&limit=30)
- **Competitor [epctex/capterra-scraper](https://apify.com/epctex/capterra-scraper):** 878 total users, 11 MAU, 0.0% 30d success (13 runs), modified 0d ago, pricing `$3.40-$3.50/1k + SEPARATE CU ($0.13-$0.20/CU) and proxy fees`, compute clues: *Requires proxy servers; separate CU & proxy billing*
- **Competitor [zen-studio/capterra-reviews-scraper](https://apify.com/zen-studio/capterra-reviews-scraper):** 816 total users, 232 MAU, 82.86% 30d success (7600 runs), modified 4d ago, pricing `$1.29-$1.99/1k reviews + $0.01/1k results + $0.005 start`, compute clues: *Uses Apify residential proxy automatically on platform*

### #9 Etimad Saudi Government Tenders — **80/100** (KSA/UAE | Lane B)
- **Target URL:** https://tenders.etimad.sa/
- **Commercial & MCP Gap:** Public Saudi government RFP tenders, bid deadlines, categories & award results for B2B contractors. *No official Etimad MCP server; high-value KSA B2G tender & award feed for AI bid agents*
- **Demand Receipt (apify_store_weak_thin):** Tiny supply (8-20 users); dottti/etimad-awards has 65.74% 30d success rate and charges $30/1k — [https://api.apify.com/v2/store?search=etimad&limit=30](https://api.apify.com/v2/store?search=etimad&limit=30)
- **Competitor [dottti/etimad-awards](https://apify.com/dottti/etimad-awards):** 17 total users, 8 MAU, 65.74% 30d success (108 runs), modified 1d ago, pricing `$21-$30/1k awards + $0.21-$0.30/1k tenders checked`, compute clues: *Node.js HTTP lookups across Apify Proxy (~10 lookups/min/IP)*
- **Competitor [jungle_synthesizer/etimad-saudi-government-tenders-scraper](https://apify.com/jungle_synthesizer/etimad-saudi-government-tenders-scraper):** 20 total users, 5 MAU, 91.89% 30d success (37 runs), modified 5d ago, pricing `$0.80-$1.00/1k + $0.10 Actor start`, compute clues: *Direct HTTP walk of Etimad public tender board*

### #10 ProductHunt Launches & Makers — **79/100** (Global | Lane C)
- **Target URL:** https://www.producthunt.com/
- **Commercial & MCP Gap:** Daily SaaS product launches, upvotes, categories & outbound GTM signals. *No official ProductHunt Apify MCP tool with reliable PPE pricing*
- **Demand Receipt (apify_store_weak_incumbent):** memo23/producthunt-scraper has 477 users at 82.28% success; parseforge has 350 users at $31.99/1k (52d stale) — [https://api.apify.com/v2/store?search=producthunt&limit=30](https://api.apify.com/v2/store?search=producthunt&limit=30)
- **Competitor [memo23/producthunt-scraper](https://apify.com/memo23/producthunt-scraper):** 477 total users, None MAU, 82.28% 30d success (1405 runs), modified 4d ago, pricing `unverified_rate_limited`, compute clues: *unverified_rate_limited*
- **Competitor [parseforge/producthunt-scraper](https://apify.com/parseforge/producthunt-scraper):** 350 total users, None MAU, 97.79% 30d success (181 runs), modified 52d ago, pricing `unverified_rate_limited`, compute clues: *unverified_rate_limited*

### #11 Salla & Zid Merchant Storefronts — **78/100** (KSA/UAE | Lane A)
- **Target URL:** https://salla.sa/
- **Commercial & MCP Gap:** D2C storefront product SKUs, prices, stock status, categories & merchant discovery across Saudi SaaS stores. *No official Salla/Zid catalog MCP server; KSA D2C SKU & price intelligence*
- **Demand Receipt (apify_store_thin):** Top Salla/Zid Actors have only 11-29 users at $2-$3/1k — [https://api.apify.com/v2/store?search=salla&limit=30](https://api.apify.com/v2/store?search=salla&limit=30)
- **Competitor [abdulwhab95/salla-catalog-scraper](https://apify.com/abdulwhab95/salla-catalog-scraper):** 14 total users, 4 MAU, 100.0% 30d success (3 runs), modified 14d ago, pricing `$2.50/1k all plans + $0.00005 start`, compute clues: *HTTP only, no browser, no key; resolves Salla Store-Identifier header directly*
- **Competitor [abdulwhab95/salla-zid-app-store-tracker](https://apify.com/abdulwhab95/salla-zid-app-store-tracker):** 29 total users, 7 MAU, 100.0% 30d success (22 runs), modified 25d ago, pricing `$2.00/1k all plans + $0.00005 start`, compute clues: *HTTP only; no browser or proxy*

### #12 Vinted Resale Marketplace — **76/100** (Global | Lane C)
- **Target URL:** https://www.vinted.com/
- **Commercial & MCP Gap:** Second-hand apparel pricing, brand velocity & arbitrage monitoring. *No official Vinted MCP server; resale price/arbitrage intelligence*
- **Demand Receipt (apify_store_broken_incumbent):** kazkn/vinted-smart-scraper has 1,162 users at 55.4% 30d success; kazkn/vinted-turbo-scraper has 341 users at 31.32% success; bebity/vinted-premium-actor has 549 users (2.92 rating) — [https://api.apify.com/v2/store?search=vinted&limit=30](https://api.apify.com/v2/store?search=vinted&limit=30)
- **Competitor [kazkn/vinted-smart-scraper](https://apify.com/kazkn/vinted-smart-scraper):** 1162 total users, 45 MAU, 55.4% 30d success (1769 runs), modified 0d ago, pricing `$1.88-$2.50/1k + workflow fees`, compute clues: *Fast HTTP/API-style scraper (~92s for 100 listings across 5 countries)*
- **Competitor [bebity/vinted-premium-actor](https://apify.com/bebity/vinted-premium-actor):** 549 total users, 7 MAU, 99.96% 30d success (4672 runs), modified 75d ago, pricing `$0.80-$0.90/1k + optional detail/seller fees`, compute clues: *Direct Vinted API / HTTP HEAD cookie bootstrap + proxy (8.3s p99 latency)*; Issue: [Error 401 - invalid_authentication_token](https://apify.com/bebity/vinted-premium-actor/issues/error-401--invalidau-4m6q49jkgv153KSN5) (9 months ago, answered=True)

### #13 TI.com (Texas Instruments Semiconductor Stock) — **75/100** (Global | Lane D)
- **Target URL:** https://www.ti.com/
- **Commercial & MCP Gap:** Semiconductor part stock availability, pricing breaks & lead-time monitoring for BOM procurement. *Zero Apify Actors & zero MCP server; BOM semiconductor stock/lead-time alerts*
- **Demand Receipt (upwork_paid_job):** Ongoing 1-3mo Upwork contract for TI.com product stock, price & availability monitoring — [https://www.upwork.com/jobs/com-Inventory-span-class-highlight-Monitoring-span-amp-Checkout-Automation-Developer_~022115405961459870865/?referrer_url_path=/nx/search/jobs/](https://www.upwork.com/jobs/com-Inventory-span-class-highlight-Monitoring-span-amp-Checkout-Automation-Developer_~022115405961459870865/?referrer_url_path=/nx/search/jobs/)
- **Demand Receipt (apify_store_gap):** 0 TI.com Actors on Apify Store — [https://api.apify.com/v2/store?search=texas%20instruments&limit=30](https://api.apify.com/v2/store?search=texas%20instruments&limit=30)

### #14 Turo Car Rental Pricing & Availability — **74/100** (Global | Lane D)
- **Target URL:** https://turo.com/
- **Commercial & MCP Gap:** Peer-to-peer fleet pricing, availability calendars & host market utilization comps. *No official Turo MCP server; fleet pricing & availability monitoring*
- **Demand Receipt (upwork_paid_job):** $1,000 fixed-price Upwork job (5 days ago) for Turo rental car price & availability monitoring — [https://www.upwork.com/jobs/Experienced-Python-span-class-highlight-Web-span-span-class-highlight-Scraping-span-Developer-Needed-Rental-Car-span-class-highlight-Price-span-span-class-highlight-Monitoring-span_~022124513342683750613/?referrer_url_path=/nx/search/jobs/](https://www.upwork.com/jobs/Experienced-Python-span-class-highlight-Web-span-span-class-highlight-Scraping-span-Developer-Needed-Rental-Car-span-class-highlight-Price-span-span-class-highlight-Monitoring-span_~022124513342683750613/?referrer_url_path=/nx/search/jobs/)
- **Demand Receipt (apify_store_thin):** knagymate/apify-turo-scraper has 228 users ($5/1k); abotapi/turo-scraper is at 0.0% 30d success — [https://api.apify.com/v2/store?search=turo&limit=30](https://api.apify.com/v2/store?search=turo&limit=30)
- **Competitor [knagymate/apify-turo-scraper](https://apify.com/knagymate/apify-turo-scraper):** 228 total users, 24 MAU, 91.63% 30d success (454 runs), modified 1d ago, pricing `$2.50-$5.00/1k + $0.002-$0.02 Actor start`, compute clues: *unverified_rate_limited*
- **Competitor [abotapi/turo-scraper](https://apify.com/abotapi/turo-scraper):** 17 total users, None MAU, 0.0% 30d success (37 runs), modified 27d ago, pricing `unverified_rate_limited`, compute clues: *unverified_rate_limited*

### #15 Faire B2B Wholesale Marketplace — **73/100** (Global | Lane C)
- **Target URL:** https://www.faire.com/
- **Commercial & MCP Gap:** Wholesale retail brand catalogs, MSRP vs wholesale margins & MOQs. *No official Faire MCP server; B2B retail brand & wholesale catalog feed*
- **Demand Receipt (apify_store_stale):** Top Faire scraper saswave/faire-brand-scraper (140u) is 94 days stale and charges $13/1k — [https://api.apify.com/v2/store?search=faire&limit=30](https://api.apify.com/v2/store?search=faire&limit=30)
- **Competitor [saswave/faire-brand-scraper](https://apify.com/saswave/faire-brand-scraper):** 140 total users, None MAU, 100.0% 30d success (5 runs), modified 94d ago, pricing `unverified_rate_limited`, compute clues: *unverified_rate_limited*
- **Competitor [scrapesage/faire-scraper](https://apify.com/scrapesage/faire-scraper):** 75 total users, None MAU, None% 30d success (None runs), modified Noned ago, pricing `unverified_rate_limited`, compute clues: *unverified_rate_limited*

## 4. Rejected Graveyard (Kill-Filters & Steering Drops)

| Target | Lane | Kill-Filter Triggered | Verified Reason & Receipt URL |
|---|---|---|---|
| Instagram Public Scraper | C | `healthy_entrenched_giant` | apify/instagram-scraper has 506,503 users, 99%+ reliability, updated daily ([receipt](https://apify.com/apify/instagram-scraper)) |
| Vezeeta Doctor/Clinic Directory | B | `egypt_pdpl_violation` | Egypt healthcare/doctor PII risk under Egypt PDPL + Egypt-only steering drop (max 5 users) ([receipt](https://api.apify.com/v2/store?search=vezeeta&limit=30)) |
| Zalo / Whitepages Personal Lookup | D | `egypt_pdpl_violation` | Personal phone/messaging PII lookup; violates strict commercial-only / PDPL policy ([receipt](https://apify.com/ideas)) |
| Hatla2ee Egypt Used Cars | A | `zero_demand_proof` | Dropped per 80/20 steering: Egypt-only portal with weak USD demand (max 3 Apify users) ([receipt](https://api.apify.com/v2/store?search=hatla2ee&limit=30)) |
| Nawy Egypt Real Estate | B | `zero_demand_proof` | Dropped per 80/20 steering: Egypt-only portal with weak USD demand (max 2 Apify users) ([receipt](https://api.apify.com/v2/store?search=nawy&limit=30)) |
| Aqarmap Egypt Real Estate | B | `zero_demand_proof` | Dropped per 80/20 steering: Egypt-only consumer portal with weak USD demand (max 67 users) ([receipt](https://api.apify.com/v2/store?search=aqarmap&limit=30)) |
| Wuzzuf Egypt Jobs | B | `zero_demand_proof` | Dropped per 80/20 steering: Egypt-only job board with healthy incumbents (112u at 97.75% sr) ([receipt](https://api.apify.com/v2/store?search=wuzzuf&limit=30)) |
| Jahez Food Delivery (KSA) | A | `zero_demand_proof` | 0 Apify Store supply and 0 external paid/Upwork/Ideas demand receipts found in sweep ([receipt](https://api.apify.com/v2/store?search=jahez&limit=30)) |
| Tanqeeb MENA Jobs | B | `zero_demand_proof` | Only 7 Apify users and zero external paid/Ideas/GitHub demand signals ([receipt](https://api.apify.com/v2/store?search=tanqeeb&limit=30)) |
| KingsCrowd Startup Deals | D | `one_off_consumer_curiosity` | Only 1 upvote on apify.com/ideas, 0 Store users, narrow niche curiosity ([receipt](https://apify.com/ideas/kingscrowd-scraper)) |
| Inter Cars Auto Parts | D | `zero_demand_proof` | 0 upvotes on apify.com/ideas and 0 Store users ([receipt](https://apify.com/ideas/inter-cars-scraper)) |
