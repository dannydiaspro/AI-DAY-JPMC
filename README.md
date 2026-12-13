# AI Days with Microsoft

| File | What it is | Who sees it |
|---|---|---|
| `index.html` | Main page: the three sessions, booking, map, host | Everyone |
| `agenda.html` | This week's Copilot Pulse agenda + Copilot Clinic 20-minute slots | Everyone |
| `library.html` | Past Pulse sessions, how-tos, resources | Everyone |
| `agenda.json` | Agenda content: date, times, rooms, Zoom links, recorded on/off | Edited in `admin.html` → Site & agenda |
| `relay/` | Azure Function for the Ask Danny form (deploy to Azure, not GitHub) | See DEPLOY.md Part 6 |
| `booked.json` | Taken Clinic slots (times only) | Written every 15 min by the sync Action |
| `library.json` | Library content | Edited via `library.html?edit` |
| `admin.html` | Your private session-notes portal | Only you (needs your token; notes live in a private repo) |
| `assets/` | Logos, icons, map, photo, fonts | — |

## Publish (GitHub Pages)
Upload everything to the repo root (keep `assets/`), commit. Settings -> Pages -> Deploy from branch `main`, folder `/ (root)`.

## Update dates, agenda and rooms (Admin portal)
1. Open `admin.html` → **Site & agenda** (connect the site repo once, see `DEPLOY.md`).
2. Set the first session and repeat, move or cancel single visits, edit Pulse topics, rooms, Zoom and booking links, and Clinic times.
3. Click **Publish to site**. GitHub Pages updates the live site in about a minute.

What attendees see automatically:
- Booking buttons and Clinic slots gray out at their real start time (Central Time) on visit day.
- After a visit ends, the site moves to the next date. Until you publish topics for it, the site shows "Updated information for the upcoming session is coming soon."

Taken Clinic slots sync **automatically**: a GitHub Action (`.github/workflows/sync-booked.yml`) reads your published Outlook calendar every 15 minutes and writes `booked.json`. A slot shows "Taken" when you're busy in it, and frees up again if the booking is cancelled. `booked.json` holds times only, never names, because the site is public. Setup is in `DEPLOY.md`.

No token? The old `agenda.html?edit` page still works: edit, **Download agenda.json**, and upload it to the repo by hand.

## Private notes portal (admin.html)
Notes are saved to a **separate private repository**, never to this public site repo.

One-time setup:
1. GitHub -> New repository -> name it `ai-day-jpmc-notes` -> select **Private** -> check "Add a README" -> Create.
2. GitHub -> Settings -> Developer settings -> Personal access tokens -> **Fine-grained tokens** -> Generate new token.
   - Repository access: **Only select repositories** -> `ai-day-jpmc-notes`
   - Permissions -> Repository -> **Contents: Read and write** (nothing else)
   - Set an expiration (e.g. 90 days). Copy the token.
3. Open `admin.html`, enter owner `dannydiaspro`, repo `ai-day-jpmc-notes`, paste the token, Connect.
   The portal refuses to save if the repo is public.

Each note is saved as `sessions/YYYY-MM-DD/HHMMSS-<session>-<title>.md`, with Notes, Ideas, Use cases,
Pain points and Follow-ups. Use **All notes** to browse by date, filter, edit or delete.
Click **Lock** when you're done on a shared computer.


## Full setup
See **DEPLOY.md** for the step-by-step manual: website, Bookings, calendar sync, White Glove, private notes repo, Azure form relay, email alerts and the Admin portal.
