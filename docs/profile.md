# Onboarding and updates

1. Run `python3 gig.py init`. Explain that setup is local and nothing will be sent. If no material has been supplied yet, explain the folders from [Start here](../START_HERE.md) and wait. Accept pasted notes or job titles in chat and save them in the appropriate private files. If given filenames, use the actual supplied files.
2. Run `python3 gig.py intake`. Read each listed source with the appropriate Claude Code tool. Use extracted text for DOCX. Open PDFs by page range if needed. Read screenshots directly. On updates, compare prior sources and wording. A file being inventoried does not mean you understood it.
3. Fetch each intended public portfolio URL with WebFetch if available. Inspect linked case studies the candidate identifies. Track title, link, date checked, what is visible and the author's stated role. For client-only, dynamic or inaccessible pages, request a redacted screenshot or text. Record unreadable files and skipped URLs in `evidence-bank/source-notes.md`. Never infer authorship from a brand's website.
4. Build `evidence-bank/candidate.json` and `search-preferences/search.json` using the existing shapes and `python3 gig.py schema`. Preserve stable C-prefixed IDs when updating. Keep original files intact. Keep unresolved conflicts pending. Do not silently drop old evidence or replace an approved result with a more impressive version.
5. Give one short summary of the proposed profile, sources reviewed, unanswered questions and search settings. Collect missing facts in small groups. Show the final exact text for use in applications, contact line, public links and a share/private choice for each claim. After explicit confirmation, mark just those claims approved and shareable as authorised. Run `python3 gig.py check` then `python3 gig.py approve --confirmed`. If the person only confirms part, keep other claims pending. Never use the flag in anticipation. Profile changes require a fresh review.
6. Explain what is ready and suggest a first command. Setup does not start a search. On updates, explain that the affected matches need review before reuse.

## What to ask

- Which roles should come first? Read `my-profile/target-roles.md` or their own uploaded list. Accept arbitrary titles. Offer nearby terms in a separate group for approval before adding them. Ask about level, working languages, industries, minimum salary, types of employment and deal-breakers. Confirm whether an employer of record or contract work is even of interest. Do not inherit exclusions from other candidates.
- What is the preferred contact line and public portfolio URL? Both may wait until CV preparation. What did they own, what was collaborative and what can be shown? For figures, ask for timeframe, comparison, metric definition and attribution. Do not push for confidential numbers.
- Confirm they will work in the Netherlands and need sponsorship. Ask if they know the route. If unknown, preserve that uncertainty and still look for explicit offers. Ask for the minimum information to check applicable income criteria when needed. Never collect identity documents, national identifiers or immigration files.

## Marketing examples for suggestions only

| If the candidate targets | Possible related searches | Useful project evidence |
| --- | --- | --- |
| Performance marketing | Paid search, SEA, paid social, acquisition | Spend responsibility, return on ad spend, conversion measurement |
| Growth marketing | Growth, lifecycle, conversion optimisation | Funnel stage, experiment design, activation, retention |
| CRM | Email, automation, retention | Segmentation, journeys, deliverability and repeat purchase |
| Organic marketing | SEO, content, social media | Attribution, qualified traffic, content ownership |
| E-commerce | Digital trading, marketplace, merchandising | Product feeds, revenue contribution and margin |
| Marketing analytics | Campaign insights, marketing measurement | Attribution method, reporting users and decisions |

Record skills and languages as explicit claims only where supported. Use one self-contained sentence per achievement. Keep a project URL on the claim only if it can be shared. For writing samples, note tone in the private source notes without treating stylistic examples as career facts.
