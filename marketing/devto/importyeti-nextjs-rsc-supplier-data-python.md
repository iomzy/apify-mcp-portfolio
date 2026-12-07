---
title: How to Extract ImportYeti US Importer Supplier Tables & HS Codes from Next.js RSC Payloads in Python
published: false
description: ImportYeti publishes rich US CBP ocean freight supplier tables, HS codes, and Bills of Lading inside Next.js React Server Component (RSC) payloads. Here is how to parse self.__next_f.push cleanly in Python without launching a headless browser.
tags: python, nextjs, webscraping, supplychain
---

If you work in e-commerce product sourcing, freight tech, or supply-chain competitive intelligence, **ImportYeti** is one of the highest-signal public datasets on the web: it turns raw US Customs & Border Protection (CBP) sea-shipment Bills of Lading into clean importer-to-factory relationship graphs.

When developers try to extract ImportYeti company profiles (`https://www.importyeti.com/company/{slug}`), they usually reach straight for Playwright because the UI is built with **Next.js App Router**.

You don't need a browser. The entire structured company JSON — including `vendor_table`, `company_hs_codes`, `total_shipments`, `shipments_12m`, estimated shipping spend, and `minimal_bol` — is already embedded inside the initial HTML response as **Next.js React Server Component (RSC) `self.__next_f.push` chunks**.

Here is how to extract and parse it cleanly in Python on 256 MB RAM.

---

## Step 1: Fetch the HTML with Browser-Grade TLS (`impit`)

Use `impit` (Rust TLS fingerprinting) instead of a headless browser so you get the full Next.js SSR HTML document in one HTTP round-trip:

```python
from impit import AsyncClient

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

async def fetch_company_html(slug: str, proxy_url: str | None = None) -> str:
    url = f"https://www.importyeti.com/company/{slug}"
    kwargs = {"browser": "chrome", "timeout": 30.0, "follow_redirects": True}
    if proxy_url:
        kwargs["proxy"] = proxy_url
    async with AsyncClient(**kwargs) as client:
        resp = await client.get(url, headers=HEADERS)
        resp.raise_for_status()
        return resp.text
```

---

## Step 2: Reassemble & Decode the Next.js RSC `self.__next_f.push` Stream

Next.js App Router splits server-serialized props across multiple `<script>self.__next_f.push([1,"..."])</script>` tags as JSON-escaped string chunks.

The clean trick is:
1. Extract every `[1,"..."]` payload chunk with a non-greedy regex.
2. Unescape each string chunk via `json.loads(f'"{chunk}"')` and concatenate them back into one stream.
3. Anchor on a distinctive key (`"total_shipments"`), scan backwards for opening `{` object boundaries, and let `json.JSONDecoder().raw_decode()` cleanly parse the exact balanced JSON object without brittle bracket counting!

```python
import json
import re
from typing import Any

RSC_CHUNK_RE = re.compile(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', re.DOTALL)

def extract_company_object(html_text: str) -> dict[str, Any] | None:
    chunks = RSC_CHUNK_RE.findall(html_text)
    if not chunks:
        return None

    parts: list[str] = []
    for chunk in chunks:
        try:
            parts.append(json.loads(f'"{chunk}"'))
        except Exception:
            parts.append(chunk)

    unescaped = "".join(parts)
    idx = unescaped.find('"total_shipments"')
    if idx == -1:
        return None

    decoder = json.JSONDecoder()
    window_start = max(0, idx - 8000)
    for match in re.finditer(r'\{(?="[^"]+":)', unescaped[window_start:idx]):
        pos = window_start + match.start()
        try:
            obj, _ = decoder.raw_decode(unescaped, pos)
            if isinstance(obj, dict) and "total_shipments" in obj:
                return obj
        except Exception:
            continue
    return None
```

This `raw_decode` pattern is dramatically more resilient than trying to regex-match JSON blobs in Next.js RSC streams, because it handles arbitrary nesting, escaped quotes, and Unicode addresses natively.

---

## Step 3: Normalize Suppliers, HS Codes, and Bills of Lading

Once you have `obj`, the high-value supply-chain fields are right at the top level:

- `obj["vendor_table"]` → Overseas factories (`vendor_name`, `vendor_address_country`, `shipments_12m`, `total_shipments`, `shipments_perc`)
- `obj["company_hs_codes"]` → Product taxonomy (`hs_code`, `description`, `shipments`, `weight`, `teu`)
- `obj["minimal_bol"]` → Recent sea-shipment Bills of Lading (`date`, `bol`, `masterBol`, `organization.title`, `organization.addressCountry`)

```python
def summarize_supply_chain(obj: dict[str, Any]) -> dict[str, Any]:
    suppliers = [
        {
            "name": v.get("vendor_name"),
            "country": v.get("vendor_address_country"),
            "shipments12m": v.get("shipments_12m"),
            "totalShipments": v.get("total_shipments") or v.get("shipments"),
            "shipmentPct": v.get("shipments_perc") or v.get("percent"),
        }
        for v in (obj.get("vendor_table") or [])[:25]
        if isinstance(v, dict)
    ]
    hs_codes = [
        {
            "hsCode": h.get("hs_code"),
            "description": h.get("description"),
            "shipments": h.get("shipments"),
            "teu": h.get("teu"),
        }
        for h in (obj.get("company_hs_codes") or [])[:10]
        if isinstance(h, dict)
    ]
    return {
        "companyName": obj.get("company_name"),
        "totalShipments": obj.get("total_shipments"),
        "shipments12m": obj.get("shipments_12m"),
        "estTotalShippingCostUsd": obj.get("total_shipping_cost"),
        "suppliers": suppliers,
        "topHsCodes": hs_codes,
    }
```

From here, computing country concentration risk (e.g., % of shipments sourced from China vs. Vietnam vs. Mexico) or finding overlapping factories shared between two competing US brands takes only a few lines of code.

---

## Hosted API + Ready-to-Use MCP Tool (`mcp.apify.com`)

If you want batch US importer enrichment in Python, n8n, or directly inside **Claude / Cursor / OpenAI Agents** without maintaining RSC parsers or proxy rotation, I published this exact 256 MB extractor on Apify Store:

- **Apify Store:** [ImportYeti Importers & Suppliers Scraper (MCP Ready)](https://apify.com/iomz/importyeti-suppliers-mcp)
- **Returns:** Up to 50 overseas suppliers, 25 HS/HTS codes, and 50 recent Bills of Lading per company profile.
- **Open Portfolio & n8n Templates:** [github.com/iomzy/apify-mcp-portfolio](https://github.com/iomzy/apify-mcp-portfolio)

### Quick Python Call
```python
from apify_client import ApifyClient

client = ApifyClient("YOUR_APIFY_TOKEN")
run = client.actor("iomz/importyeti-suppliers-mcp").call(run_input={
    "companySlugs": ["patagonia", "allbirds"],
    "maxSuppliersPerCompany": 25,
    "maxRecentBols": 10,
    "maxHsCodes": 10,
})
for profile in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(profile["companyName"], profile["totalShipments"], profile["topSupplierName"])
```

### Use in Claude / Cursor via MCP
Connect `iomz/importyeti-suppliers-mcp` via `mcp.apify.com` and ask:
> *"Look up `patagonia` and `allbirds` on ImportYeti, compare their country concentration by shipment share, highlight any shared overseas manufacturers, and list their top HS product codes."*
