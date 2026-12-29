# Your first search with Gig

You already have the raw material. Start with one CV, a project you're proud of and the names of the jobs you'd like. A polished portfolio can come later.

## 1 · Open the folder

Unzip the download somewhere private on your computer. Open the folder containing `CLAUDE.md` and `gig.py` in Claude Code. If you use a terminal, open it in that folder, type `claude` and press Enter. Review the project before accepting the folder trust prompt.

**Keep personal files off the public GitHub page.** Add them only in your own extracted copy. Claude will process the materials it reads under your account settings.

Type **`/setup-job-hunt`** into Claude Code. It will prepare the folders and wait while you add your material. You can return to the same conversation or run setup again without losing your files.

## 2 · Add your work

Drag files into these folders in Finder or File Explorer. Everything below lives in `my-profile`.

| Where | What to add |
| --- | --- |
| `experience/` | Your CV, employment history or LinkedIn export. PDF, DOCX and text work well. |
| `portfolio/` | Case studies, screenshots, creative samples and presentations exported as PDF. |
| `projects/` | Campaign notes, research, reporting extracts or a short description of a project. |
| `writing/` | Optional samples in your own voice. |
| `website-links.md` | Paste your website and public project links. Say what you did and which links are safe to share. |
| `target-roles.md` | Paste one job title per line, in order of interest. A plain text list or a list in the chat also works. |

For a project, a few sentences are enough. What was the goal? What did you personally do? What changed, over which period? Which part belonged to the team? Use numbers only when you can support them.

If you have a spreadsheet, export the relevant rows as CSV. Use a PDF or screenshots for visual work. A private website can be supplied as a redacted PDF. Leave out passwords, passport scans, client secrets and raw customer data.

## 3 · Tell Claude you're ready

You can copy this message.

> My files are ready. Read my experience, website and portfolio. Show me what you can support, where you found it, and which details need my confirmation. Ask about my preferred job titles, languages and seniority. I will work from the Netherlands and need sponsorship, including for remote work. Let me review the profile before you search.

Check your job titles, what you personally owned, whether figures are accurate and which projects may be shared. Claude will ask only for missing details. You can leave a work permit route undecided.

## 4 · Run your first search

Try `/scout` or write this in your own words.

> Find current roles for my first two job titles. Start with Amsterdam, then the Randstad. Also look for fully remote positions where I can work from the Netherlands. Separate explicit sponsorship from employers I still need to ask. Show the best piece of my work for each match.

Each saved vacancy gets a reference such as `J0001`. Use the actual reference from your results. If you see “sponsorship offered”, still check which legal entity would employ you, the permit route and salary. If a listing says only “remote in Europe”, Dutch hiring still needs verification.

## 5 · Pick what to do next

| In Claude Code | What happens |
| --- | --- |
| `/setup-job-hunt` | Start or resume your profile. |
| `/update-profile` | Add new projects, correct evidence or change target roles. |
| `/scout` | Search both local and remote roles. |
| `/scout-remote` | Search worldwide for fully remote roles open to workers in the Netherlands. |
| `/scout-sponsors` | Focus on explicit offers and recognised employers across both searches. |
| `/match <vacancy URL>` | Check one posting against your evidence. You can also paste its text. |
| `/tailor-cv J0001` | Select that vacancy and draft a printable CV. |
| `/cover-letter J0001` | Prepare an optional role-specific letter. |
| `/track J0001 applied` | Log an application you already sent. No message is sent. |
| `/interview J0001` | Prepare examples, likely questions and a practice round. |
| `/weekly-review` | Review the last seven days and decide what to change. |

Open the finished CV in a browser. Use Print, choose A4 and Save as PDF. Turn off browser headers and footers. Check page breaks, links, contact information and every claim before using it. Keep files ending in `.sources.json` private.

## If something gets stuck

- **No slash commands** — Confirm you opened the extracted project root, including the hidden `.claude/skills` directory. Restart Claude Code there. You can also say “Read CLAUDE.md and start my job hunt setup.”
- **Python missing** — Install [Python 3](https://www.python.org/downloads/) and reopen Claude Code. On Windows, `py -3` can replace `python3`.
- **No web access** — Paste the full vacancy text and direct link. Claude can assess the evidence provisionally. A blocked page stays unverified until the live vacancy can be checked.
- **A project is missing** — Run `/update-profile` and identify the new file or link. Ask Claude to show what it could read.
- **Starting a new chat** — Open the same folder and tell Claude which role ID to continue. Keep one session writing to the tracker at a time.

Your files and tracker stay in this folder unless you move or sync them. Back them up privately. To give someone else a copy, send the original empty download.
