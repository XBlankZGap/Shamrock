# Shamrock Python Scripts Documentation

This document provides a comprehensive breakdown of the Python scripts (`.py` files) located in the local `Custom` directory. These scripts collectively function as an automated toolbelt for extracting, scraping, and analyzing web data—specifically for search engine optimization (SEO) and digital presence analytics.

For each script, we explain its core function, the quantitative data analysis skills demonstrated, and a direct link to the file on your GitHub repository.

---

### [1] `allurl.py`
**What it does:** Crawls a site's main XML sitemap index (`sitemap_index.xml`), extracts all child sitemaps, and then iteratively pulls every single page URL across the entire domain, saving them to a CSV file.
**Quantitative Data Analysis Skills Gained:**
- **Data Gathering (Extraction & Parsing):** Extracting structured XML data from APIs/Endpoints to build foundational datasets.
- **Data Normalization:** Taking nested, multi-layered data (sitemaps within sitemaps) and formatting it into a flat, tabular `.csv` schema for quantitative downstream checks (predictive modeling, traffic correlations).
**GitHub Link:** [Custom/allurl.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/allurl.py)

---

### [2] `childurls.py`
**What it does:** Takes a curated list of index pages (e.g., blog category pages) and uses BeautifulSoup to parse HTML and regex to scrape exclusively the child links (the blog posts themselves), dropping duplicates and outputting to CSV.
**Quantitative Data Analysis Skills Gained:**
- **Regex & Pattern Matching:** Filtering raw noisy text data using strict Regular Expressions (`re.compile`) to build clean datasets.
- **Series Deduplication:** Using pandas (`df.drop_duplicates()`) to ensure statistical validity counts before analysis.
**GitHub Link:** [Custom/childurls.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/childurls.py)

---

### [3] `comstack.py`
**What it does:** Inspects the raw HTML of competitors' websites to detect which technology stacks they are using (frameworks, CDNs, Analytics tags, CRMs) based on specific string patterns, and exports a categorized Excel report.
**Quantitative Data Analysis Skills Gained:**
- **Categorical Data Engineering:** Grouping string-matched data into defined categorical bins (Frontend, Backend, Tag Managers).
- **Competitor Metric Aggregation:** Generating pivot-ready data matrices to analyze technological correlations with SEO rankings.
**GitHub Link:** [Custom/comstack.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/comstack.py)

---

### [4] `contentposting.py`
**What it does:** Parses the `<lastmod>` timestamps from XML sitemaps to calculate content publishing frequency over time, mapping out exactly how many pages were published or updated on specific dates.
**Quantitative Data Analysis Skills Gained:**
- **Time Series Analysis:** Converting and aggregating date strings chronologically for trend analysis.
- **Frequency Distribution:** Creating frequency tables (`defaultdict(list)`) to observe peaks and troughs in content velocity over time. 
**GitHub Link:** [Custom/contentposting.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/contentposting.py)

---

### [5] `elements.py`
**What it does:** Automates HTTP requests to fetch the raw, full HTML source code of target URLs and saves them locally into distinct text files for localized, deeper crawling without rate-limiting.
**Quantitative Data Analysis Skills Gained:**
- **Data Storage & ETL Pipeline Creation:** Creating local localized data lakes (HTML dumps) for secondary analytical processing, ensuring a consistent state of data.
**GitHub Link:** [Custom/elements.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/elements.py)

---

### [6] `gbp.py`
**What it does:** Scans web pages for embedded `<iframe>` elements to verify the presence of Google Business Profile (GBP) Google Maps embeds.
**Quantitative Data Analysis Skills Gained:**
- **Boolean Flagging / Feature Engineering:** Creating binary logical flags (True/False if an attribute exists in a scrape) that can be used as dependent variables in conversion regressions.
**GitHub Link:** [Custom/gbp.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/gbp.py)

---

### [7] `geoplace.py`
**What it does:** Reads latitude/longitude coordinates from Excel or public Google Sheets, performs reverse-geocoding (converting numbers to human-readable addresses) via the `geopy` library, and appends the new column.
**Quantitative Data Analysis Skills Gained:**
- **Spatial Data Transformation:** Mapping spatial coordinates to geographic dimensions (Geo-coding).
- **Data Enrichment:** Joining external API data (Nominatim) against internal datasets to expand column dimensions.
**GitHub Link:** [Custom/geoplace.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/geoplace.py)

---

### [8] `geotag.py`
**What it does:** Interacts directly with image metadata. It reads existing EXIF GPS data from photos (converting degrees/minutes/seconds) or injects fake localized Geotags into un-tagged JPGs to simulate local authority.
**Quantitative Data Analysis Skills Gained:**
- **Metadata Analytics & Bitwise reading:** Extracting deeply nested metadata out of binary or unstructured file types.
- **Mathematical Conversions:** Performing geometric coordinate math (Degrees/Minutes/Seconds -> Decimal formats) for mapping tools (Tableau, PowerBI).
**GitHub Link:** [Custom/geotag.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/geotag.py)

---

### [9] `getcoordinates.py`
**What it does:** Reverses the behavior of `geoplace.py`: passes raw string text addresses to a geocoder to acquire exact Latitude/Longitude coordinates for plotting.
**Quantitative Data Analysis Skills Gained:**
- **Exception Handling in Data:** Building resilient polling loops that handle `GeocoderTimedOut` errors, which is critical in robust big-data pipelines to prevent data loss.
**GitHub Link:** [Custom/getcoordinates.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/getcoordinates.py)

---

### [10] `googletop6.py` & `lighthouse.py`
**What it does:** Uses Google Custom Search JSON APIs and PageSpeed Insights APIs to extract rankings and performance metrics (LCP, CLS, FCP) into tabular Excel formats.
**Quantitative Data Analysis Skills Gained:**
- **API Data Pipeline Engine & Pagination:** Handling JSON object traversing, API-key authentication, and tokenized API pagination.
- **Statistical Counting & Quantifying:** Utilizing counters to find mode domains and quantifying qualitative user experience elements into standardized quantitative matrices.
**GitHub Links:** *(These scripts were untracked/hidden for security purposes as they contained API keys, but their historic paths were `Custom/googletop6.py` and `Custom/lighthouse.py`)*

---

### [11] `issues.py`
**What it does:** Ingests local Lighthouse audit `.html` or `.json` dumps to parse performance metrics, categorizing optimization issues, scoring them on a 0-100 scale, and building a frequency counter of common issues.
**Quantitative Data Analysis Skills Gained:**
- **JSON Flattening:** Deep parsing of nested, complex dictionary objects to extract statistical insights.
- **Groupby Aggregations:** Using pandas `.groupby()` to find counts, averages, and the highest ROI metric fixes across environments.
**GitHub Link:** [Custom/issues.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/issues.py)

---

### [12] `locations.py`
**What it does:** A lightweight script that tests specific geographic service URLs to perform status-code validation (200 OK, 301 Redirect, 404 Not Found).
**Quantitative Data Analysis Skills Gained:**
- **Data Quality Auditing:** Running data validation scripts to ensure datasets (URL arrays) are "clean" before passing them through heavier processing.
**GitHub Link:** [Custom/locations.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/locations.py)

---

### [13] `napfinder.py` & `napp.py`
**What it does:** Scrapes Name, Address, Phone Number (NAP) details from `application/ld+json` Structured Data Blocks across numerous localized URLs, saving them into Excel format. `napp.py` does the same using Headless Selenium.
**Quantitative Data Analysis Skills Gained:**
- **Type Checking and Iteration:** Iterating securely across diverse and unpredictable data structures (testing for dictionaries versus arrays recursively).
- **Dynamic Web Scraping:** Navigating DOM structures to scrape data that requires rendering an environment first.
**GitHub Link:** [Custom/napfinder.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/napfinder.py) | [Custom/napp.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/napp.py)

---

### [14] `schema_audit_checker.py` & `schemafetch.py` & `shamrock_jsonld_combined.py`
**What it does:** Ingests large CSVs of sitemap URLs and crawls them in bulk. Flattens raw Schema using recursive loops, verifies binary features (Is Image present? Is Local present?), and creates Key-Value matrices. 
**Quantitative Data Analysis Skills Gained:**
- **Non-blocking execution and progress tracking:** Parsing extremely large datasets while maintaining performance monitoring (using `tqdm`).
- **Data Unnesting (Flattening):** Using algorithmic recursion to turn arbitrary-depth JSON arrays into rigid 2D Excel sheet rows.
- **Metric Summarization:** Calculating totals (lengths of loops, sets) mapped against URL dimensions.
**GitHub Link:** [Custom/schema_audit_checker.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/schema_audit_checker.py) | [Custom/shamrock_jsonld_combined.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/shamrock_jsonld_combined.py)

---

### [15] `simulatetraffic.py`
**What it does:** Dispatches artificial/simulated traffic hits directly to a Google Analytics 4 endpoint using the Measurement Protocol, bypassing front-end script reliance.
**Quantitative Data Analysis Skills Gained:**
- **Analytics Engineering:** Writing raw data directly into a Big Data pipeline (GA4) using structured HTTP Post bodies to test tracking data integrity.
**GitHub Link:** [Custom/simulatetraffic.py](https://github.com/XBlankZGap/Shamrock/blob/master/Custom/simulatetraffic.py)

---

*(Other scripts like `sitemap.py`, `smutf.py`, `techstack.py` generally mirror these similar concepts—combining Beautifulsoup/Requests with Pandas to scrape string/html data, transforming it into measurable arrays, and exporting to CSV).*
