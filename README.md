# Gig Starter

**Find marketing roles you can actually take from the Netherlands.**

Bring your work, your portfolio and a list of job titles. Claude Code turns them into a profile you can check, searches for openings, and shows which projects can support each application.

**[Start here →](START_HERE.md)** · [How the search works](docs/search.md) · [Data and commands](docs/reference.md)

This repository is public. **Download the starter and add personal files on your own computer.** Keep CVs, work samples and job details out of GitHub uploads, issues and pull requests.

### First five minutes

1. Choose **Code → Download ZIP** on GitHub, extract it, and open the extracted folder in [Claude Code](https://code.claude.com/docs/en/quickstart). Keep the hidden `.claude` folder.
2. Run `/setup-job-hunt` in Claude Code. It prepares a private folder called `my-profile` and explains where to put your files.
3. Drop in your CV and project examples. Paste your website and desired titles into the two text files, or give them to Claude in chat. Ask Claude to continue.
4. Review the results. Once you've confirmed your profile, try `/scout`.

You need Python 3.9 or later and Claude Code with access to this folder. No Python packages, GitHub sign-in, API keys for job boards or browser extensions are required. Live searches need Claude's web tools. You can also give Claude a vacancy link and its text.

### Two ways to find a role

| Search | What counts |
| --- | --- |
| Local | On-site or hybrid in Amsterdam and Amstelveen first, then the wider Randstad. |
| Remote | Any employer worldwide that can hire someone working from the Netherlands. |

Both searches assume you need sponsorship. Each result separates evidence of fit, the employer's offer of sponsorship and open questions about work permission. A high match score never cancels a restriction.

### What you'll get

- A reviewed evidence bank with the source of each claim and links to work you're allowed to share.
- A shortlist with current employer links, relevant projects, gaps and sponsorship evidence.
- A tailored, single-column CV you can print to PDF, an optional letter and an interview brief.
- A local application history that distinguishes drafts from submitted applications.

### Privacy and limits

Keep your working copy private. The template ignores personal folders in Git. Claude Code processes the material you let it read under your Claude account settings. Remove confidential client details, private dashboards and identity documents before adding files. Only make public links available for web retrieval.

This project has no scheduled tasks, automatic submissions, employer messaging, embedded accounts or background synchronisation. The helper has no network client. Claude does the research, interpretation and drafting. Always review the original job post and check individual permit requirements with the [IND](https://ind.nl/en/residence-permits/work) or a qualified adviser.

### For maintainers

Run `python3 -m unittest discover -s tests -v` in the starter folder. The tests use fictional records in temporary folders. Distribute only a clean starter archive. Never re-share someone's working folder.
