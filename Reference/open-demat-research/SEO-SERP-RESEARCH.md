# Open Demat Account page: SEO and SERP research

**Date:** 14 Dec 2026
**Purpose:** decide the structure, content, keywords, FAQs and schema for the Indiabulls Securities **Open Demat Account** landing page (`/open-demat-account`) so it can compete with the pages that rank today. Content and SEO only: we learn which topics and sections the ranking pages cover. We do not copy their text, data or visuals.

## Method and limits

- **Searches:** 15 queries plus 1 cross-check, such as "open demat account", "free demat account", "how to open demat account", "demat account charges" and "demat account for nri".
- **Reference set:** Groww (main benchmark), the top 4 broker results for "open demat account", and the 4 pages the owner chose. See §1.2.
- **Pages:** the live HTML of 8 reference pages was downloaded on 14 Dec 2026, plus 10 supporting pages (ranking guide URLs and Groww's NRI, HUF, minor, pricing and learn pages). Title, meta, headings, JSON-LD, FAQs, forms and sections were extracted with a Python parser. Raw HTML is in `serp-pages/`. The parser output is in `extract.txt`.
- **Word counts:** "main" means the text from the H1 to the start of the footer, including FAQ answers. "HTML" means all visible text, including menus and footers. Both are approximate.
- **Not verified:**
  - The search tool is US-based, not Google India. Treat the ranking order as a guide, not exact.
  - SERP features (People Also Ask, sitelinks, ads, video packs) and search volumes could not be seen. All volumes are **unknown**.
  - SBI Securities builds its page in the browser. Its server HTML has no headings or content. Its sections and FAQs come from the owner's screenshot, not from HTML. One or two of its FAQ questions may be missing from the count.
  - HDFC Bank's server HTML has no `<title>` tag. Its title comes from `og:title` and the owner's screenshot.
  - Competitor charges and offers were seen but not checked against their tariff sheets. They are not used in this doc.
  - Whether Google accepts JSON-LD with raw line breaks inside strings (ICICI Direct, Angel One, Bajaj Broking) was not tested.

## 1. Who ranks

### 1.1 Domains per query

| Query | Domains seen (rough order) |
|---|---|
| open demat account | Kotak Neo (2 URLs), Zerodha support article (2), a docs.google.com PDF, ICICI Direct (2), Angel One guide, Bajaj Finserv (2), Wikipedia, Kotak Securities guide, HDFC Securities, Axis Bank blog, Policybazaar, Anand Rathi, Geojit, Motilal Oswal guide, Sharekhan, Upstox, HDFC SKY, IIFL, m.Stock |
| open demat account India (cross-check, deeper search) | HDFC MF blog, SBI Securities, Anand Rathi guide, Wikipedia, HDFC Bank, Bajaj Broking, Bajaj Finserv, Integrated, Dhan, Choice |
| open demat account online | Kotak Neo (4 URLs), HDFC Bank, Bajaj Finserv (many URLs and languages), ICICI Direct iLearn, BankBazaar, Angel One, 5paisa, Kotak Securities |
| free demat account | Zerodha /open-account (many referral URLs), Bajaj Finserv, m.Stock, ICICI Direct iLearn, 5paisa, Chittorgarh, Sharekhan, Upstox learning, Jainam, HDFC SKY |
| demat account opening | Kotak Neo, docs.google.com PDF, Zerodha support, Wikipedia, Bajaj Finserv, HSBC PDF, HDFC Bank learning, CDSL PDF, Angel One guide, Kotak Securities, Axis blog, Policybazaar, HDFC Securities, 5paisa, SEBI investor PDF |
| open demat account online free | Bajaj Finserv (7 URLs, 4 languages), Zerodha /open-account (8 referral URLs) |
| how to open demat account | docs.google.com PDF, Angel One guide, Bajaj Finserv guide, Kotak Neo, HDFC Bank learning, Kotak Securities, ICICI Direct, BankBazaar, Axis blog, Motilal Oswal, Anand Rathi |
| demat account documents required | Kotak Bank, Kotak Neo guide, ICICI Direct iLearn, Kotak Securities, HDFC Bank learning, Upstox learning, 5paisa, Angel One guide, HDFC Bank eligibility page, Yahoo, Sharekhan |
| demat account charges | docs.google.com PDF, HDFC Bank fees page, HDFC Bank learning, Wikipedia, ICICI Direct iLearn, Central Bank, 5paisa, Kotak Neo guide, Angel One guide, Bajaj Finserv, Sharekhan, m.Stock, IIFL, Chittorgarh, Motilal, Dhan, Upstox learning |
| best demat account in india | softwaretestinghelp, ICICI Direct iLearn, Daily Pioneer, OneIndia, BusinessWorld, Tribune, Rupeezy, TradeBrains, Angel One, IIFL, m.Stock (mostly paid lists) |
| demat account for nri | ICICI Direct iLearn, Bajaj Finserv, SBI (bank NRI page), Wise blogs, HDFC Bank NRI, Chittorgarh, ICICI Bank, Axis blog, Angel One guide |
| demat account for minor | Dhan blog, Kotak Neo guide, ICICI Direct, Bajaj Finserv, Angel One guide, Kotak Securities, Motilal, 5paisa, HDFC MF, Policybazaar, Chittorgarh, IIFL |
| what is demat account | Zerodha support, Wikipedia, Bajaj Finserv, GeeksforGeeks, Angel One guide, Kotak Neo, HDFC Bank blog, **Groww /p/what-is-demat-account**, Kotak Neo support |
| demat and trading account | NISM (3 URLs), Zerodha support, ICICI Bank, Bajaj Finserv, ICICI Direct iLearn, Business Standard, ClearTax, Kotak Securities, Kotak Neo, Angel One guide |
| instant demat account | IDFC First Bank, Federal Bank, Kotak Neo, Chittorgarh, **Groww /open-demat-account**, Motilal, Sharekhan, Upstox, Religare, Bajaj Finserv, HDFC Bank, Geojit |

**Takeaways:**
- The head term "open demat account" shows a mix of landing pages and guides. Zerodha ranks with a support article, Angel One with a knowledge-centre guide. Google seems to reward pages that explain the topic, not only sign-up pages.
- Informational queries (documents, charges, NRI, minor, what is, demat vs trading) are won by guide pages: Kotak Neo investing guide, ICICI Direct iLearn, Angel One knowledge centre, Bajaj Finserv insights, Upstox learning. The landing page should answer each one briefly, then link to a full guide.
- Bajaj Finserv and Kotak Neo hold many URLs on one SERP (language versions and duplicate paths). Zerodha ranks with referral-code URLs. These are signs of weak canonical control, not strengths.
- "best demat account in india" is a list query held by paid list articles. A landing page will not win it. Skip it as a target.
- A Google Docs PDF ranks for 4 queries. Competition on some informational queries is weaker than it looks.

### 1.2 Reference set

**Main query:** "open demat account". Searched 14 Dec 2026.

| Overall rank | Result | Broker? | Used |
|---|---|---|---|
| 1–2 | kotakneo.com/demat-account (redirects to /open-demat-account/) | ✓ | **Kotak Neo** (top-4 #1) |
| 3, 5 | support.zerodha.com …/what-is-a-demat-account | ✓ | **Zerodha** (top-4 #2, also owner's choice). Landing page zerodha.com/open-account analysed. Ranking article also analysed. |
| 4 | docs.google.com PDF | – | |
| 6, 10 | icicidirect.com/services/open-demat-account (now 404, live page is /open-a-demat-account) | ✓ | **ICICI Direct** (top-4 #3) |
| 7 | angelone.in/knowledge-center/demat-account/how-to-open-demat-account | ✓ | **Angel One** (top-4 #4). Landing page /open-demat-account analysed. Ranking guide also analysed. |
| 8–9 | bajajfinserv.in/open-demat-account | ✓ | Bajaj group; owner chose **Bajaj Broking** (bajajbroking.in/open-demat-account). Both analysed. |
| 11 | Wikipedia | – | |
| – | groww.in/open-demat-account | ✓ | **Groww** (main benchmark, as asked) |
| – | diy.sbisecurities.in/open-demat-account/ | ✓ | **SBI Securities** (owner's choice) |
| – | hdfc.bank.in/open-demat-account | ✓ | **HDFC Bank** (owner's choice). HDFC SKY's page also ranks and was analysed as support. |

**Final set (8):** Groww, Kotak Neo, Zerodha, ICICI Direct, Angel One, SBI Securities, Bajaj Broking, HDFC Bank.

## 2. How the top pages are built

| Site | Title | URL | Words (main / HTML) | Schema |
|---|---|---|---|---|
| Groww | Open Demat Account - Free Demat Account Opening Online | /open-demat-account | ~830 / 3,257 | WebPage, BreadcrumbList, FAQPage (10), Organization (as publisher) |
| Kotak Neo | Open Free Demat Account in 5 Minutes \| Kotak Neo | /open-demat-account/ | ~1,960 / 1,995 | WebPage, BreadcrumbList, FAQPage (14), HowTo, VideoObject, **Product + AggregateRating + Review (risky)** |
| Zerodha | Open a free demat and trading account online at Zerodha | /open-account | ~640 / 1,320 | FAQPage (7), Organization, VideoObject. No breadcrumb. |
| ICICI Direct | Open Demat Account Online - ICICI Direct | /open-a-demat-account | ~1,970 / 3,078 | WebPage, BreadcrumbList, HowTo, Organization. FAQPage (6) is invalid JSON. |
| Angel One | Open Demat Account - Free Demat & Trading Account Online \| Angel One | /open-demat-account | ~1,490 / 2,314 | WebPage, FAQPage (15), HowTo, VideoObject, Organization. **Product + AggregateRating (risky, invalid JSON)** |
| SBI Securities | Open Demat Account - Demat & Trading Account Online for Free \| SBI Securities | diy.sbisecurities.in/open-demat-account/ | ~400 rendered / 14 in server HTML | None in server HTML. Canonical is misspelt (`/open-demat-accout/`). |
| Bajaj Broking | Open Demat Account Online for Free \| Bajaj Broking | bajajbroking.in/open-demat-account | ~1,390 / 2,398 | Organization, VideoObject. **Product + AggregateRating (risky)** and WebPage are invalid JSON. No FAQPage. |
| HDFC Bank | (no `<title>` in HTML) og:title: Open Demat Account Online - Free & Paperless \| HDFC Bank | hdfc.bank.in/open-demat-account | ~1,270 / 6,744 | WebPage, BreadcrumbList, FAQPage (13), FinancialProduct, BankAccount, LoanOrCredit (site-wide) |

**Supporting pages (ranking guides):** Angel One how-to guide ~2,800 words (Article, FAQPage, VideoObject; covers DDPI vs POA, CDSL vs NSDL number formats, BSDA, nomination). Zerodha "what is a demat account" ~980 words (Article, VideoObject). Bajaj Finserv /open-demat-account ~2,520 words (BreadcrumbList, FAQPage 14, the only charges table with real numbers). HDFC SKY ~4,340 words (FAQPage 28, HowTo, FinancialProduct, Offer).

### Sections and how many of the 8 pages have them

| Section | Pages |
|---|---|
| Steps to open (3–6 steps) | 8 |
| Documents list | 8 (Zerodha only inside a FAQ) |
| FAQs | 8 |
| Trust figures (customers, years, branches, SEBI) | 8 |
| Why open with us (broker benefits) | 8 |
| Products you can invest in | 7 |
| Video | 7 (not Groww; SBI's videos showed broken thumbnails in the screenshot) |
| Mobile number field in the hero | 5 (Kotak Neo, Zerodha, Angel One, SBI, Bajaj Broking) |
| Hero offer facts with ₹ figures | 5 |
| Testimonials | 5 |
| Research or advice pitch | 5 |
| Benefits of a demat account (general) | 4 |
| "What is a demat account" as a body section | 3 (4 more answer it only in a FAQ) |
| NRI: own card or link | 4 (none explains the NRI process on the page) |
| Brokerage plan cards with real prices | 2 (Kotak Neo, Bajaj Broking) |
| Account types by holder (individual, HUF, NRI, minor, company) | 2 (Groww, Zerodha) |
| Eligibility as its own section | 1 (HDFC Bank) |
| Calculator link in the body | 2 (Groww in a FAQ, ICICI Direct) |
| After opening: account number, move shares in, status | 1 partial (Groww FAQ on DP ID; Zerodha offers to pay transfer costs) |
| Demat vs trading vs bank comparison table | **0** (5 answer it in a FAQ) |
| Full demat charges table (AMC, DP, pledge, off-market, remat) | **0** (only Bajaj Finserv and Groww /pricing have one, on other URLs) |
| Glossary of terms | **0** |
| Comparison with other brokers | **0** |

**Hero patterns:** 5 of 8 put a mobile number + OTP form in the hero. SBI also asks for full name. Groww and HDFC Bank show only a button. CTA wording: "Open Free Demat Account" (Groww, Angel One), "Get OTP" (Kotak Neo, Zerodha), "Get Started" (SBI), "Open Demat Account" (Bajaj Broking), "Open DEMAT" (HDFC Bank). Zerodha adds an NRI link and a "move your holdings" offer under the form.

**Trust signals:** customer counts (all), years of legacy (Kotak Neo, ICICI Direct, Angel One, SBI), branch counts (Kotak Neo, SBI), app rating (Kotak Neo, Bajaj Broking), SEBI registration numbers in the footer (all). Several pages contradict themselves: Bajaj shows "3M+", "3 lakh+" and "1 M+" across its two pages; Groww shows three different customer counts (see §3).

### FAQ themes, ranked by how many of the 8 pages ask them

| Theme | Pages |
|---|---|
| Charges: is it free, AMC | 6 |
| What is a demat account, why do I need one | 6 |
| Documents required | 5 |
| Who can open (eligibility) | 5 |
| Demat vs trading account; demat without trading | 5 |
| Types of demat account | 5 |
| How long it takes to open | 4 |
| NRI demat account | 4 |
| Joint account | 4 |
| Nomination | 4 |
| Transfer shares or move the account | 4 |
| Needed for IPO | 3 |
| Needed for SIP or mutual funds | 3 |
| Multiple demat accounts | 2 |
| Without a bank account | 2 |
| Open through the mobile app | 2 |
| 3-in-1 account | 2 |
| Minimum balance, withdrawing money | 2 |
| What can be held in a demat account | 2 |
| Minor account | 1 |
| BSDA | 1 |
| Aadhaar not linked to mobile | 1 |
| PAN mandatory | 1 |
| Is it safe online | 1 |
| eSign | 1 |
| When shares are credited (settlement) | 1 (Groww, and it says T+2) |
| Where to find DP ID / account number | 1 |
| CDSL to NSDL transfer | 1 |

### Keyword, title and meta patterns

- **Titles:** 7 of 8 start with "Open Demat Account" or "Open (a) Free Demat Account". "Free" appears in 7. "Online" in 6. "Trading account" in 3. Brand goes last in 6. One uses a time claim ("in 5 Minutes").
- **Meta descriptions:** all say opening is free or ₹0. 6 quote a brokerage figure. 4 quote a customer count or legacy. 5 say "paperless".
- **H1:** 5 of 8 are close to "Open (a Free) Demat Account". HDFC Bank uses "Start with a Demat Account". SBI's visible hero line has no keyword and its HTML has no H1.
- **URL:** 6 of 8 use `/open-demat-account`.
- **Keywords (volumes unknown):**
  - **Primary:** open demat account, open demat account online, free demat account, demat account opening, open free demat account.
  - **Secondary:** how to open demat account, demat account documents required, demat account charges, demat account opening charges, demat AMC, demat and trading account, instant demat account, paperless demat account, open demat and trading account.
  - **Long-tail:** demat account for NRI, minor demat account, HUF demat account, joint demat account, BSDA, demat account without Aadhaar-linked mobile, demat account number / DP ID / BO ID, transfer shares to another demat account, how long to open a demat account, who can open a demat account, demat account for IPO, is demat account free.

### Groww benchmark (main reference)

All headings below are Groww's own, copied for reference only. Do not reuse their wording.

**Page facts**

| Item | Groww |
|---|---|
| URL | groww.in/open-demat-account (canonical, `robots: index`) |
| Title | Open Demat Account - Free Demat Account Opening Online (54 chars, no brand) |
| Meta | Open Demat Account with Groww - trusted by 1 crore active customers. Complete Paperless Online Demat Account Opening for Free at Groww with Zero Brokerage & Start Trading at Rs.20 or 0.05% Per Executed Order on Equity. (about 218 chars, so Google cuts it; contains a stray line break) |
| H1 | Open a Free Demat Account (renders "FreeDemat" in plain text because of a span) |
| Words | ~830 main including FAQ answers. 3,257 in the HTML. About three-quarters of the page text is the footer link block. |
| Schema | WebPage (with publisher Organization), BreadcrumbList, FAQPage (10). No HowTo, no `dateModified`. |
| Rendering | Server-rendered (Next.js). Content is in the HTML. |
| Images | Hero illustration, badge images and 4 document images. The hero and badge images (3) have empty `alt`. |
| Video | None on the page (one YouTube link in the footer). |
| Tables | None. |

**Outline (verbatim headings, for reference)**

1. H1 Open a Free Demat Account
2. H2 Start investing in Stocks, Mutual Funds, ETFs & more. 100% paperless, instant account opening. (used as a subtitle)
3. Hero: one "Open Free Demat Account" button, three ticks (zero opening fee, paperless KYC, instant activation), then a stat strip: customers, ₹0 opening fee, ₹0 AMC, activation time, SEBI registered.
4. Badge: "India's #1 Investing Platform", "Trusted by 2 Cr+ active investors"
5. H2 Why open a Demat account on Groww? (4 cards: free account on BSE & NSE, transparent brokerage, instant onboarding, SEBI regulated)
6. H2 How to open your Demat account? (4 steps: details, Aadhaar OTP, link bank, start investing)
7. Product tiles: Stocks & ETFs, Mutual Funds, F&O
8. H2 One account. Many ways to invest. (IPO, Commodities & Bonds)
9. H2 Need a Demat account for a HUF, Trust or Company? (cards: Individual, HUF, NRI, Company, each a link)
10. H2 Only 4 documents required for Demat setup (PAN, Aadhaar, bank details, e-signature)
11. H2 FAQs (10, as H3)
12. H2 Start your investment journey today (closing CTA)
13. Breadcrumb, footer mega-links, H3 About Groww, regulatory text

**FAQ questions (all 10):** What is a demat account? · Why is demat account necessary? · What are the documents required on Groww? · Does Groww charge for opening a demat account? · How much time does it take to open a demat account on Groww? · Am I eligible to open a demat account on Groww? · Is a demat account necessary for applying for an IPO? · Do I need a demat account for SIP? · When will the stocks be delivered to my demat account? · Where can I see my DP ID, demat details, and other such details?

**Hero and sign-up flow:** no form on the page. The button leads to Groww's login/sign-up. No mobile field, no QR code, no app badges in the hero. App download links sit in the footer only.

**Internal links:** a product mega-menu (stocks, F&O, MF, IPO, MTF, commodities). Body links to /stocks, /mutual-funds, /futures-and-options, /ipo, /commodities, /open-huf-demat-account, /open-nri-demat-account, a corporate demat blog post, and /pricing (from one FAQ). The footer links /open-minor-demat-account and about 400 other pages (stocks, indices, F&O, funds, calculators).

**Calculators and tools:** brokerage, margin, SIP and SWP calculators in the menu. The body mentions the brokerage calculator inside one FAQ, without a working link.

**Charges:** no table. ₹0 opening and ₹0 AMC in the stat strip. Brokerage is given in a card and a FAQ. The full tariff lives on /pricing (a separate page).

**Topic cluster:** Groww has separate pages for NRI, HUF and minor demat accounts. Each has its own FAQPage (7, 11 and 9 questions) and ~2,800–3,100 words of HTML. It also has a learn page (/p/what-is-demat-account) and a blog guide (/blog/how-to-open-demat-account-online).

**How Groww ranks in our searches:** the landing page appeared only for "instant demat account" (around position 8) and for a branded check. The learn page appeared for "what is demat account" (near the bottom). Groww was not seen in the results for the other 13 queries, including the head term. Groww may rank higher in Google India. This could not be verified.

**Where Groww is strong**
- One clear intent, short page, fast and server-rendered.
- Simple 4-step flow and a 4-item document list that are easy to scan.
- Separate NRI, HUF and minor pages, each with its own FAQs.
- Valid FAQPage and BreadcrumbList. Clean URL.

**Where Groww is weak**
- **Thin:** about 830 words in the main content. There is no body section on what a demat account is, how it works, demat vs trading, types of account, eligibility or charges.
- **Numbers disagree on one page:** customers are "1 crore" (meta), "1.4 Cr+" (stat strip) and "2 Cr+" (badge). Equity brokerage is "0.05%" (meta, FAQ) and "0.1%, minimum ₹5" (card). Activation is "5 min" (stat) and "less than 24 hours" (FAQ).
- **Out of date:** the settlement FAQ says T+2. Indian equities settle on T+1.
- **Weak answers:** most FAQ answers are one line. The eligibility answer only gives the age. The documents FAQ lists PAN plus one of four IDs, which does not match the "4 documents" section. "E-Signature" is listed as a document.
- **No sign-up form in the hero,** unlike 5 of the 8 pages.
- **No video, no testimonials, no charges table, no calculator link in the body.**
- **Schema gaps:** no HowTo, no `dateModified`, some empty image `alt` text. Meta is too long. Title has no brand.
- **Typo:** "manadatory" in a FAQ answer.

## 3. Recommendations for our page

### Title, meta, H1, URL

| Element | Recommendation |
|---|---|
| URL | `/open-demat-account` |
| Title (59 chars) | `Open Demat Account Online: Free, Paperless KYC \| Indiabulls` |
| Meta (154 chars) | `Open a free demat and trading account online with Indiabulls Securities. Paperless KYC with PAN and Aadhaar, flat ₹11 per executed order. See all charges.` |
| H1 | `Open Your Free Demat Account Online` (with a real space; the draft renders "FreeDemat") |
| Subtitle | One line on what you can invest in and that KYC is paperless. Our own words. |

"Free" and "₹11" come from the owner's draft. Confirm both against the current tariff before launch. Do not add an AMC figure until the tariff sheet confirms it.

### Ordered sections (H2 wording targets the queries)

1. **Hero** (no H2): H1, subtitle, mobile number + OTP form, 3 facts that the tariff sheet backs, SEBI and DP registration numbers, link for NRI and HUF applicants.
2. **Why open a demat account with Indiabulls Securities** – our real differences: ₹11 flat brokerage, Relationship Manager support, platforms, MTF terms.
3. **How to open a demat account online in {N} steps** – each step with what you need and roughly how long it takes; e-sign, selfie/IPV, activation time, how to track your application. Mark up as HowTo.
4. **Documents required to open a demat account** – the core list, F&O income proof, and extra papers for NRI, minor, HUF, joint and company accounts. Say what to do if Aadhaar is not linked to your mobile.
5. **Who can open a demat account (eligibility)** – resident individual, joint (up to 3), minor through a guardian, NRI (repatriable / non-repatriable), HUF, company. Link to the NRI, minor and HUF guides.
6. **Demat account charges and AMC** – a full table with real numbers and an "as of" date: opening fee, AMC by account type (including BSDA), DP charge per debit, pledge, off-market transfer, demat/remat, physical statement, GST. Then a brokerage summary and a link to the brokerage calculator and the pricing page.
7. **What is a demat account and how does it work?** – NSDL/CDSL, DP, BO ID, T+1 credit, link to bank and trading account. Short.
8. **Demat account vs trading account vs bank account** – a comparison table (no ranking page has one).
9. **Types of demat account** – regular, BSDA, repatriable, non-repatriable: who it is for, which bank account, charge differences.
10. **What you can invest in with one account** – stocks, F&O, IPO, mutual funds, ETFs, bonds, commodities, each linking to its product page.
11. **Before you open: nominee, DDPI and security** – nomination (add or opt out), DDPI is optional (TPIN/eDIS works without it), alerts from the depository, SEBI registration checks.
12. **After you open: account number, moving shares and status** – where to find the BO ID / DP ID, how to move shares in from another broker, how to check holdings and the CAS.
13. **Demat account videos** – only real, published videos, each with a transcript.
14. **Demat account FAQs**
15. **Closing CTA** (no H2 needed) and the regulatory text.

Keep it to about 1,500–2,500 words of plain answers. Each informational section links to its full guide.

### Our draft vs what ranks

**Draft H2s today (22):** Why Open a Demat Account with Indiabulls Securities · What is a Demat Account? · How Does a Demat Account Work? · How to Open a Demat Account with Indiabulls Securities · Documents Required to Open a Demat Account · Eligibility Criteria to Open a Demat Account · One Demat Account for All Segments · Different Types of Demat Account in India · Demat Account vs Trading Account vs Bank Account · Benefits of Having a Demat Account · Uses of a Demat Account · Types of Charges for a Demat Account · Factors to Consider Before Opening a Demat Account · Important Terms Related to a Demat Account · What People Say About Us · Was this page helpful? · Explainer Videos · 60-second Market Bites · Related Reads from Our Blog · FAQs on Demat Account · Ready to start investing? · Popular Pages

**Keep:** steps, documents, eligibility, types, demat vs trading vs bank table (our advantage), FAQs.

**Add:**
- A real charges table with numbers and an "as of" date. The draft only describes the kinds of charges, as most competitors do.
- An "after you open" section (BO ID, moving shares in, status).
- Nominee and DDPI.
- NRI, minor and HUF document details.
- Activation time.
- T+1 credit timing in the "how it works" section.

**Cut or fix before launch:**
- **"Was this page helpful?" with "4.7 / 5 based on 1,284 reader ratings",** plus the matching `FinancialProduct` + `AggregateRating` JSON-LD. These numbers have no source. Self-serving rating markup also risks a manual action. Remove both.
- **"What People Say About Us":** the two names and quotes match Angel One's live testimonials (Neetu Dubey, Paresh A Sharma) in reworded form. Remove them. Use only real Indiabulls client reviews, with consent.
- **"Explainer Videos" and "60-second Market Bites":** the view counts (38K, 54K and so on) and the 2:40 video have no source, and the `VideoObject` points to a file that may not exist. Show only published videos. The visible note "Same reels play natively on Instagram & YouTube Shorts — one production, three surfaces." is an internal note. Remove it.
- **Footer line** "This page is a design recommendation prototype." Remove.
- **Hero ticks** ("Zero Account Opening Fees / Paperless KYC / Instant Activation") are word-for-word Groww's. The H1 is also near-identical to Groww's. Reword.
- **FAQs are built by JavaScript,** so the questions, the answers and the FAQPage schema are not in the server HTML. Render them on the server.
- **`<title>` is only "Open Demat Account".** There is no canonical tag. Fix both.
- **Merge** "Uses of a Demat Account" into "One Demat Account for All Segments" (they repeat each other). Merge "How Does a Demat Account Work?" into "What is a Demat Account?".
- **Shorten** "Important Terms" to 6–8 terms, or move them into FAQs and guides. No ranking landing page has a glossary.
- **"Popular Pages"** should be a link block, not an H2.

**Reorder:** every ranking page puts steps and documents in the first three sections. Move steps, documents, eligibility and charges above the explainer sections. The draft now has "What is" and "How it works" before the steps.

### FAQ list (our wording, 20)

1. Is it free to open a demat account with Indiabulls Securities?
2. What are the annual maintenance charges (AMC) after the account is opened?
3. Which documents do I need to open a demat account online?
4. How long does it take for my demat account to become active?
5. Can I open a demat account if my Aadhaar is not linked to my mobile number?
6. Do I need a trading account along with my demat account?
7. Can I open a demat account without a bank account?
8. Who is eligible to open a demat account?
9. Can an NRI open a demat account, and which bank account must be linked?
10. Can I open a demat account for my child?
11. Can a demat account be held jointly, and by how many people?
12. Is it mandatory to add a nominee?
13. What is a Basic Services Demat Account (BSDA), and who can get one?
14. Do I need a demat account to apply for an IPO or start a mutual fund SIP?
15. Can I have more than one demat account?
16. How do I move shares from my existing demat account to Indiabulls Securities?
17. Where do I find my demat account number (BO ID) and DP ID?
18. When do shares reach my demat account after I buy them?
19. Do I have to sign a DDPI to sell shares?
20. How can I check the status of my account opening application?

### Schema plan

- **Use:**
  - WebPage (`name`, `description`, `url`, `inLanguage: en-IN`, `dateModified`, `isPartOf` WebSite, `publisher` Organization)
  - BreadcrumbList (Home › Open Demat Account)
  - Organization (legal name, logo, `sameAs` official profiles, `contactPoint`; SEBI and DP registration numbers as `identifier`)
  - FAQPage, rendered on the server, with text that matches the visible FAQs exactly. Google now shows FAQ rich results mainly for government and health sites, but the markup is harmless and helps machines read the page.
  - HowTo (optional). Google no longer shows HowTo rich results, so it is for clarity only.
  - VideoObject only for real, published videos with a real `uploadDate` and a transcript.
- **Avoid:**
  - Product or FinancialProduct with AggregateRating or Review. Self-serving review markup is not eligible for stars and risks a manual action. Kotak Neo, Angel One and Bajaj Broking all do this. Our draft does too.
  - Offer with a price, unless it matches the live tariff.
  - Invalid JSON-LD. Raw line breaks inside strings break the blocks on 3 competitor pages. Validate every block in the build.

### How we beat them (Groww does X → we do X better by Y)

1. **Charges.** Groww shows ₹0/₹0 in a strip and puts brokerage in a FAQ with numbers that disagree. The full tariff sits on another URL. → We show the full demat charges table on this page, with real numbers, an "as of" date and a calculator link. None of the 8 pages does this.
2. **Consistent, current facts.** Groww gives three customer counts, two brokerage rates, two activation times and a T+2 settlement answer. → Every number on our page comes from one data source, shows the same value everywhere (hero, body, FAQ, meta, schema) and carries `dateModified`. Settlement says T+1.
3. **Sign-up in the hero.** Groww has only a button. → We put a mobile + OTP form in the hero (as 5 of 8 do), plus a "keep these ready" list and the real activation time.
4. **Full intent coverage on the hub.** Groww's page is ~830 words with no what-is, comparison, types, eligibility or charges sections. Its NRI, HUF and minor pages are separate. → We answer every intent briefly on one page (1,500–2,500 words): demat vs trading table, types, eligibility per holder type, documents per holder type, after-opening help. We then link to our own NRI, minor and HUF guides, as Groww does.
5. **Clean, honest, valid markup.** Groww has FAQPage and BreadcrumbList but no `dateModified`, some empty image alt text and an over-long meta. Rivals ship fake-risk ratings (3 pages), invalid JSON-LD (3), an empty client-rendered page with a misspelt canonical (SBI) and no `<title>` (HDFC Bank). → We ship server-rendered HTML, a 59-character title, a 154-character meta, alt text on every image, and valid WebPage + Breadcrumb + FAQPage + Organization markup, with no self-serving ratings.

**Also:**
- Real videos with transcripts (Groww has none).
- Real, consented testimonials only.
- One canonical URL with no referral-code duplicates.
- Later, Hindi and regional versions with hreflang. Bajaj Finserv ranks with Hindi, Tamil, Telugu and Malayalam versions.
