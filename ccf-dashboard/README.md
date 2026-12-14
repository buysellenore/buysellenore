# Compliance Certification Command Centre (standalone)

Sample work by Ellenorè Buys. Larkspur Data and every customer, finding and date in the dashboard are fictional.

This copy runs on any static web host, such as GitHub Pages. Nobody needs a Claude account or a login.

## What's in this folder

| File | What it is |
| --- | --- |
| `index.html` | The whole dashboard: one file, no build step |
| `config.js` | Optional team storage settings. Leave it as it is for browser-only mode |
| `watch.json`, `watch-sources.json`, `watch/` | Standards watch: results, the sources it checks, and the checking script |
| `standards-watch.yml` | The weekly GitHub Action (goes in `.github/workflows/`) |
| `SETUP.md` | How a company switches on shared, live team storage for standards and evidence (Supabase) |

## Put it on your GitHub Pages site

1. Open the repository behind your site (`buysellenore/buysellenore` on github.com).
2. Choose **Add file → Create new file** and type `ccf-dashboard/README.md` as the name, then commit. This creates the folder.
3. Open the new `ccf-dashboard` folder, choose **Add file → Upload files**, drag in `index.html` and `config.js`, then commit.
4. After a minute or two the dashboard is live at
   **https://buysellenore.github.io/buysellenore/ccf-dashboard/**
5. Optional: link to it from your portfolio page.

## The common control framework

The Common controls page holds the whole CCF: every control with its audit statement, tests, evidence, frequency and owner, every requirement of each framework, and coverage.

- **Download Excel** builds a workbook of the CCF as it stands, including any approved added standards.
- **Upload updated CCF** reads an edited copy of that workbook, shows what changed, and applies it as a new version. With team storage, everyone sees the new version; without it, it stays in your browser. Earlier versions stay in **Version history**, from which you can go back, including to the published version.
- Columns of licensed official text (such as one added by `fill_official_text.py`) are left out on upload, so they're never shared.

## Evidence

The Evidence page works like a small audit tool. Evidence is filed against CCF controls, not against audits, so one accepted item can answer requests from every audit that tests that control.

- **Add evidence:** upload files (up to 20 MB each) or link to where they're stored, and say which controls they cover.
- **Review:** someone other than the submitter accepts it or returns it with a reason. Self-reviews are allowed only when ticked, and are recorded.
- **Freshness:** each control's frequency in the CCF sets how often evidence must be refreshed, so stale or missing evidence shows up before an auditor finds it.
- **Requests:** ask a control owner for specific evidence by a date, often to close a POA&M finding.
- **Auditor requests (PBC):** each audit's request list. Only accepted evidence can be sent, and the counts feed the Audit tracker.
- **Download Excel:** the evidence register, freshness by control, requests and every PBC list.

Without team storage, files stay in the visitor's own browser. With team storage, they go to a private bucket in the company's Supabase project, accepted evidence can't be changed or deleted, and files open through links that expire after 5 minutes.

## Standards watch

The Standards watch page shows where each standard stands (SOC 2, ISO 27001, ISO 22301, PCI DSS, NIST CSF, ENS and the ISM) and lists alerts when a publisher releases or proposes something new. While any alert is waiting for a decision, a flag appears at the top of every page. Your team records **Plan action** or **No action needed** on each one.

A GitHub Action checks the publishers every Monday:

- It saves what it finds to `ccf-dashboard/watch.json`, which the dashboard reads.
- It opens a GitHub issue only when something changes. GitHub emails issues to everyone watching the repository, so to get the emails, choose **Watch → Custom → Issues** on the repository page.
- Weeks with no change send nothing. Each source is tuned to versions, drafts and stage changes rather than general news, though a news headline can occasionally slip through.
- If it can't read a source for three weeks, the Standards watch page says so (no email). The page has probably moved: check it by hand and update `watch-sources.json`.

To switch it on:

1. Upload `watch.json`, `watch-sources.json` and the `watch` folder into `ccf-dashboard`, next to `index.html`.
2. On github.com, choose **Add file → Create new file** in the repository's top folder and name it `.github/workflows/standards-watch.yml`. Paste in the contents of `standards-watch.yml` from this zip and commit.
3. Open **Actions → Standards watch → Run workflow** once. The first run records each source's current state; later runs alert on changes.

GitHub pauses scheduled workflows in public repositories after 60 days without activity. If that happens, re-enable it from the Actions tab.

## How "Add a standard" works here

There is no built-in AI in this copy. Visitors choose one of two ways to map a standard:

1. **Copy and paste (the default).** This works with any AI tool (Copilot, ChatGPT, Gemini…) and needs no key:
   - Copy the ready-made prompt. It holds all 83 controls and the answer format.
   - Run it in the AI tool with the standard attached.
   - Paste the answer back.
2. **Connect an AI API.** Pick OpenAI, Azure OpenAI, Anthropic, Google Gemini or another OpenAI-compatible API, then enter the model and an API key. Upload the document and the page extracts and maps it automatically.
   - The key stays in the page's memory only. It is sent only to the chosen provider and is forgotten on reload.
   - Some company networks and Azure resources block calls made from web pages. In that case, use copy and paste.

Either way, the visitor then reviews, accepts and approves the mappings, and can export them as a CSV.

### Where standards are saved

- **By default:** in the visitor's own browser. Nothing is sent to a server, apart from the document going to the chosen AI provider when an API is used. To share work, use **Export all standards** and a colleague chooses **Import standards file**.
- **With team storage:** a company can switch on its own Supabase project so that everyone who signs in with a work email sees the same standards, live. See SETUP.md. Each company's data stays in its own project.

## Licences of the text in the workbook

- **NIST CSF 2.0:** subcategory text from NIST CSWP 29, a US government work.
- **ENS:** measure text from the BOE consolidated text of Real Decreto 311/2022. The English translation is the Spanish Government's, licensed CC BY-NC-SA 4.0, so it's fine for a non-commercial portfolio.
- **ISM:** control text from ASD's Information Security Manual (September 2026), Commonwealth of Australia, licensed CC BY 4.0.
- **SOC 2, ISO 27001 and PCI DSS:** the requirement summaries are the author's own words, not the standards' text.
