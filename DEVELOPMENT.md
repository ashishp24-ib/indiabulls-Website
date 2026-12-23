# Development guide

For developers joining the project. Read this first, then `PROCESS.md` (the rules) and `DIRECTION.md` (what the design should feel like).

## What this is
A design system (CSS and one vanilla script) and the website built from it: 80 static pages (stock, indices, 44 calculators and the hub, gold and silver rates, pricing, open demat account). Pages are written by Python scripts in `src/`. There is no Node, no npm and no framework: you need Python 3.9 or newer and, for the browser checks, Google Chrome.

## Branches
| Branch | Use |
|---|---|
| `main` | The approved base. Do not commit to it directly. |
| `develop` | Where development happens. Branch from it, open pull requests into it. |
| `all-files` | Everything, including `Reference/` (research and competitor screenshots). Read-only knowledge. |

## Get it running
```
git clone git@github.com:ashishp24-ib/indiabulls-Website.git   # or the https URL
cd indiabulls-Website
git checkout develop
python3 build.py --no-audit      # the gates and the pages, no browser; fast
python3 build.py                 # everything, with the browser checks (30 to 60 minutes)
```
Chrome is expected at `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`; set `CHROME=/path/to/chrome` for another place. Without Chrome the browser checks skip themselves.

Open a page straight from disk, for example `pages/calculators/sip-calculator/index.html`, or the documentation site at `docs/index.html`. Links are relative, so no server is needed.

## Folders
| Folder | What lives there |
|---|---|
| `foundations/` | Tokens (`tokens.css`), icons, fonts, base styles and `ds.js`, the only script. |
| `components/<name>/` | One folder for each component: CSS, a spec (`.md`) and a demo (`.html`). |
| `patterns/` | Header, footer, hero, price block, section bar, bottom bar. |
| `src/` | The page generators, one for each page family, plus `shell.py` (the shared page chrome), `calc_engine.py` and `calc_content*.py` (the calculators). |
| `tools/` | The gates: tokens and contrast, CSS lint, markup check, accessibility, smoke tests, calculator check. |
| `pages/`, `dist/`, `docs/*.html` | **Generated.** Never edit by hand; the build rewrites them. |

## Where to change what
| To change | Edit | Then |
|---|---|---|
| A colour, size, space or font | `foundations/tokens.css` | `python3 build.py --no-audit` |
| A component's look | `components/<name>/<name>.css`, its `.md` spec and its `.html` demo together | build |
| A page's text or layout | the generator in `src/` | `python3 src/<name>.py`, or build |
| A calculator's maths | `src/calc_engine.py` **and** `initCalculator` in `foundations/ds.js` (the same formulas twice) | `python3 tools/calcverify.py` must show 0 differences |
| A calculator's words | `src/calc_content*.py` | build |

## Rules the build enforces
- Colours only as tokens; raw colour values live in `foundations/tokens.css` and nowhere else.
- Lengths are 0, 1px, 2px or multiples of 4px. No `!important`. No raw `z-index` (use `--z-*`).
- No inline `style` except custom properties (`--x:`).
- Pages use only `ds-` classes plus `is-` and `has-` state classes. A page needing something new gets a component first.
- No dead CSS: every class is used by a page, a demo, a script or the docs. Every `data-ds-*` hook is in a demo and named in a spec under "Script hooks".
- Gzipped CSS stays under 35 KB (`BUDGET_KB` in `build.py`).
- Content: never write the words sample, placeholder or demo in pages, data or code names. Do not copy competitor data or visuals. No invented figures for real securities.
- Pages win over the design system: when a page and a demo differ, change the demo and spec to match the page.

## Stock and indices pages need the previous project
Their data comes from the old project, expected beside this folder as `../Website`. If it is not there, the build says so and keeps the stock and indices pages already in `pages/`. Everything else (calculators, gold, silver, pricing, open demat) rebuilds without it.

## Preview on Vercel
`python3 tools/make_site.py` writes `site/` (the pages at the root and `dist/` as `/dist`, plus a landing page) and checks that every page finds its CSS, script, fonts and images. `vercel.json` runs it as the build command, serves `site/` with every page folder at its slash address (`/calculators/sip-calculator/`; the pages' tab links are relative files such as `calculator.html`, which need that base) and sends `X-Robots-Tag: noindex, nofollow` on every response.
- In Vercel: Add New Project, import this repository, framework preset Other; leave the build settings as they are (they come from `vercel.json`). Each branch and pull request then gets its own preview address.
- **The preview's home page** (`/`) is a dashboard in two parts: three figures counted from the built site, and one table of every page (name, area, address, an Open button) that sorts by name, area or address and filters by area. It lists the 80 built pages and the 7 design-system documentation pages (copied to `/docs`, with their links rewritten to the preview's addresses). `tools/preview_page.py` prints it from design-system components only; `preview.json` holds the title, the curated pages and the areas.
- **What it lists:** every built page is found automatically (the calculators from the built hub page, the rest by folder), so a new page appears without editing anything. `preview.json` holds the wording: the groups and their notes, the design-system links, the "before launch" items and the repository address. The build fails if a link in it points at a page that is not built.
- The script copies the pages as committed: run `python3 build.py --no-audit` and commit the result first when a source changed.
- Remove the `noindex` header from `vercel.json` only when the pages go live on the real domain. Every page's canonical link already names `https://www.indiabullssecurities.com/...`.
- Links to other parts of the live site (`/blog`, `/mf`, `/stocks`) do not exist in a preview. The gold and silver pages are built for a sample of places, so a few city pages (Pune) link to tabs that were not built; the script lists them as a warning.

## Pull requests
1. Branch from `develop`: `git checkout -b feature/<short-name>`.
2. Make the change in the source (never in a generated file), add a line to `CHANGELOG.md` and bump the version in the component's spec if a component changed.
3. Run `python3 build.py --no-audit` (and the full build if you touched CSS, `ds.js` or a calculator).
4. Open a pull request into `develop`.

## Not built yet, and content that needs a human check
- Bank rates (`src/bank_rates.py`) are a dated copy of what each bank publishes: refresh them (and the `AS_ON` and checked dates) whenever a bank revises, and the Post Office and PPF rates every quarter (the next review is due around 31 Dec 2026). A stale rate on a page is a compliance risk: someone should own this. Banks with no table there (Canara, Union Bank, Bank of India, Indian Bank, IDBI, Yes, UCO, IOB, Central Bank, Bank of Maharashtra, IDFC First, IndusInd, RBL, Equitas, and ICICI FD, Axis RD, PNB RD, Bank of Baroda RD) ask the visitor for the rate.
- Before the pages go live: remove the `X-Robots-Tag: noindex, nofollow` header in `vercel.json` and `robots.txt` (written by `tools/make_site.py`), serve `sitemap.xml` at the site root and submit it in Search Console.
- Currency Converter and APY calculators: they need an exchange-rate source and the official APY contribution chart.
- Live data (quotes, charts, indices, order and account flows) is not connected; pages show the data built into them.
- Tax slabs, rebates, capital gains rates, scheme interest rates and similar figures in the calculators were written from memory of the rules. A finance or compliance reviewer should confirm them before launch.

## IPO page feed
`/ipo` (src/ipo.py) shows what is in `src/ipo_data.py`. The 34 issues there were compiled on 21 Dec 2026 from public IPO pages (screenshots saved in Reference/IPO) and cross-checked with the live page at indiabullssecurities.com/ipo: a value is kept only where sources agree; issue sizes and the overall subscription of open issues are a snapshot of that day, and "expected" issues without dates are left out. Status (live, upcoming, closed) and "listed" are worked out from the dates at `AS_OF`, so the snapshot goes stale at once. **Before the page is promoted or indexed, check every row against NSE/BSE and the offer documents and replace the file with the IPO API feed.** The file lists each field (`min_lots` is the SME minimum bid in lots; `issue_price` alone means a fixed-price issue). After editing run `python3 src/ipo.py` (or the full build). The pages are `/ipo` (the hub) and `/ipo/current-ipos`, `/ipo/upcoming-ipos`, `/ipo/closed-ipos`, `/ipo/listed-ipos`; the IPO detail page is built once per stage as a development reference, as the stock page is built once for Reliance: `/ipo/atomberg-technologies-ltd` (listed, the real data, built first) and `/ipo/atomberg-technologies-ltd-closed`, `-current`, `-upcoming` (`STAGES` and `stage_issue()` in src/ipo.py: the same issue with its dates moved 4, 8 and 12 days so it is in that stage on `AS_OF`, the listing price and day close left out before listing, the subscription left out when upcoming). Those three carry moved dates, so they are noindex and say so in an HTML comment; never publish them as Atomberg's. `detail_page()` is the template: laid out like the stock page (head with the headline figure, section bar, account card at the side), with the same sections in the same order at every stage. The table rows on the hub and list pages still link to each issue's own address, as the stock page's peer rows do: the API build renders `detail_page()` for every issue. Only eleven slugs, in `SLUGS`, are checked against the live site (eight from its IPO page, three from the issue-page screenshots in Reference/IPO, named as their titles read); the other 23 follow its pattern (lower-case name, hyphens, `-ltd`) and must be checked, because the table names link to them. For those eight the live site also gave the lot, issue size, allotment, refund and Demat-credit dates, and a one-line `about`; Four issues (Neptune, APPL Containers, Svatantra Microfin, Oravel Stays) also have the sections of the live issue pages: category, price limits, exchange, schedule, subscription by category and a three-year revenue or profit chart (`revenue`, `profit`, years in `FIN_YEARS`). The other pages say the business is in the offer document, and a registrar, lead managers and objects of the issue are not shown because no source in hand has them. The live issue pages' Strengths and Risks box is left out: it carries text about another company. Anjali LabTech and Atomberg Technologies also carry offer-document facts read from two third-party issue pages in Reference/IPO (anchor date, fresh issue and offer for sale, face value, offer split, revenue and profit, Atomberg's final subscription and day close); check them against the RHPs. Their GMP, risk ratings and valuations are not used and must not be: the IPO pages publish no GMP and no verdicts. Atomberg's `statements` (the All financials tables) mix offer-document lines with dummy lines the owner asked for on 22 Dec 2026 (`fin_fill`: share capital, reserves, net block, investments, total current assets, total assets, investing and financing cash flow, net change in cash, cash at end of year). Replace them from the RHP before launch; the page names them in the note under the financials. The two category subscription sets (Eco Fuel, Neptune) are read from the live site's label order. `LIST_YEAR` is the year in the titles (2027); `APPLY_URL` is the live site's trading login. SME, Mainboard and calendar pages are not built (to discuss). The owner should confirm: `APPLY_URL`, the SME minimum wording (usually two lots, above ₹2 lakh) and the lock-in and NRI answers in the FAQs.
