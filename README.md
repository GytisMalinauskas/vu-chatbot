# vu-chatbot

## Contributions

- ** Gytis Malinauskas (50 %)** – project planning, site structure analysis, web scraping (`1_scrape.ipynb`), Markdown chunking and freshness update (`2_chunk.ipynb`), README documentation, evaluation (`5_evaluate.ipynb`).
- ** Algirdar Leonardas Poškus (50 %)** – project planning, site structure analysis, *(to be filled in)*, evaluation (`5_evaluate.ipynb`).

## Goal

Build a RAG chatbot that answers questions about Vilnius University Faculty of Mathematics and Informatics ([VU MIF](https://mif.vu.lt/lt3/)) with source links.

## Tasks

1. **Scrape (`1_scrape.ipynb`)**: Crawl the 4 VU MIF sections, clean HTML to Markdown, extract internal links, and save `pages.json`.
2. **Chunk & Freshness (`2_chunk.ipynb`)**: Split pages into Markdown chunks (`chunks.json`). Use SHA-256 content hash + `scrape_date` to re-chunk only new or changed pages (verified manually with a test edit).
3. **Index (`3_index.ipynb`)**: Build and save a hybrid search index (embeddings + BM25).
4. **Chat (`4_chat.ipynb`)**: Retrieve relevant chunks (plain search + linked pages) and generate LLM answers with source URLs.
5. **Evaluate (`5_evaluate.ipynb`)**: Test the chatbot on 50 questions and summarize results.

## Pipeline

1. **Collect pages:** Visit the 4 main VU MIF sections, strip out menus and clutter, keep the main text in Markdown, record internal links between pages, and create a content fingerprint (hash) for each page.
2. **Split and keep fresh:** Break each page into smaller, meaningful text pieces (chunks) for search. When re-running later, compare page fingerprints and only re-process pages that are new or changed.
3. **Build search index:** Turn all text chunks into both semantic vectors (embeddings) and keyword search data (BM25), then save the index so it can be reused.
4. **Answer questions:** When a user asks something, find the most relevant chunks, pull extra context from linked pages if needed, and ask an LLM to write an answer with source links.
5. **Evaluate:** Run a set of 50 test questions through the chatbot to measure how accurate and useful the answers are.

## Project Structure

```text
vu-chatbot/
├── 1_scrape.ipynb     # Crawl 4 VU MIF prefixes -> pages.json
├── 2_chunk.ipynb      # Markdown chunking + SHA-256 freshness update -> chunks.json
├── 3_index.ipynb      # Embeddings + BM25 -> saved index
├── 4_chat.ipynb       # Retrieval (plain + linked pages) + LLM with sources
├── 5_evaluate.ipynb   # Evaluation on 50 test questions
├── pyproject.toml     # Project dependencies
└── README.md
```

## Data Rules

- **Scope:** Lithuanian pages under `/lt3/apie-fakulteta/`, `/lt3/stojantiesiems/`, `/lt3/studijos/`, `/lt3/paslaugos/`.
- **Files (PDF, DOCX, JPG):** Not parsed; their URLs are kept as links in the text.
- **Excluded:** Empty pages, calendars, search pages, login pages.
- **Freshness:** Tracked via SHA-256 `hash` of clean page content and `scrape_date`.

Fields in `chunks.json`:
`chunk_id`, `text`, `url`, `title`, `section`, `subsection`, `scrape_date`, `hash`, `links`.

## Site Structure

- **Main page (crawl entry point):** `https://mif.vu.lt/lt3/` (or `index.php`)
- **4 relevant tab prefixes:**
  - `https://mif.vu.lt/lt3/apie-fakulteta/*`
  - `https://mif.vu.lt/lt3/stojantiesiems/*`
  - `https://mif.vu.lt/lt3/studijos/*`
  - `https://mif.vu.lt/lt3/paslaugos/*`
- **Page example:** `https://mif.vu.lt/lt3/apie-fakulteta/istorija`
- **Nested page example:** `https://mif.vu.lt/lt3/stojantiesiems/bakalauro-studijos/bioinformatika`
- **In-page anchor example:** `https://mif.vu.lt/lt3/apie-fakulteta/istorija#istorija` (`#...` jumps to a heading inside the same page, not a separate page)
- **External schedule link (keep URL + section name only, do not crawl):** `Užsiėmimų tvarkaraščiai` → `https://tvarkarasciai.vu.lt/mif/` (separate subdomain with dynamic timetable / bot protection)

> [!IMPORTANT]
> Tab roots (e.g. `https://mif.vu.lt/lt3/apie-fakulteta`) return `404` and are not pages — crawling starts from the main page menu.





