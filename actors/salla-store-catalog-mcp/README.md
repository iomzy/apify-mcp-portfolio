# Salla Saudi Store Catalog & Price Monitor (MCP Ready)

Extract complete product catalogs, live SAR prices, regular vs. sale discounts, SKUs, GTINs, ratings, and stock availability from any Saudi **Salla** e-commerce storefront via `api.salla.dev/store/v1/products`.

Runs on **128 MB RAM with zero browsers**—ideal for GCC price monitoring, brand MAP enforcement, and AI e-commerce agents via **`mcp.apify.com`**.

## Key Features
- **Auto Store-Identifier Resolution:** Pass any Salla storefront URL (or direct `Store-Identifier`) and the Actor resolves and paginates the full catalog via cursor pagination.
- **Rich Commercial Fields:** Extracts SKU, GTIN, MPN, price, regularPrice, salePrice, discount end date, stock availability, and quantity.
- **Transparent PPE Pricing:** `$1.50 / 1,000 products` (platform usage included).
