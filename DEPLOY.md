# Deploy AI Day with Microsoft — step by step

You'll do this once. Allow about 30 minutes.

| Part | What you set up | Time |
|---|---|---|
| A | Upload the site and turn on GitHub Pages | 10 min |
| B | Turn on automatic slot sync from your calendar | 10 min |
| C | Connect the Admin portal (site + private notes) | 10 min |
| D | Set up White Glove booking for EAs | 5 min |

---

## Part A — Put the site live

**A1 · Upload the files**
1. Unzip `AI-DAY-JPMC-site.zip`.
2. Open github.com → **dannydiaspro/AI-DAY-JPMC**.
3. **Add file → Upload files**. Drag in everything from the unzipped folder, including `assets` and `scripts`. Click **Commit changes**.

**A2 · Add the sync workflow (hidden folder)**
The `.github` folder is hidden on most computers, so add it by hand:
1. In the repo, **Add file → Create new file**.
2. File name: `.github/workflows/sync-booked.yml` (typing the slashes creates the folders).
3. Open `.github/workflows/sync-booked.yml` from the unzipped folder in a text editor, copy everything, and paste it in. (Mac: press **Cmd + Shift + .** in Finder to show hidden files. Windows: **View → Show → Hidden items**.)
4. Click **Commit changes**.

**A3 · Turn on GitHub Pages**
1. Repo **Settings → Pages**.
2. **Source:** Deploy from a branch · **Branch:** `main` · folder `/ (root)` → **Save**.
3. After 1–2 minutes your site is at `https://dannydiaspro.github.io/AI-DAY-JPMC/`.

---

## Part B — Automatic slot sync (no more blocking slots by hand)

How it works: people book in Microsoft Bookings → the appointment lands on your Outlook calendar → every 15 minutes a GitHub Action reads your calendar's **busy times only** and marks those Clinic slots "Taken" on the site. Cancel a booking and the slot opens again on the next sync.

**B1 · Make sure Bookings puts appointments on your calendar**
In the Clinic Bookings page: **Staff** → you are listed, and the service is assigned to you. Book a test slot yourself and confirm it appears in your Outlook calendar.

**Zoom, not Teams:** Bookings adds a Teams link by default. In the Clinic service, turn **Add online meeting** off, and put your Zoom link in the service's **Location** or **Notes** so it lands in the confirmation email.

**B2 · Publish your calendar (busy times only)**
1. Outlook on the web → **Settings (gear) → Calendar → Shared calendars**.
2. Under **Publish a calendar**: choose **Calendar** and **Can view when I'm busy** → **Publish**.
3. Copy the **ICS** link. Treat it like a password: don't post it anywhere.

If **Publish a calendar** is missing or blocked, Microsoft's policy has turned it off for your account. Stop here and tell me; the fallback is a Power Automate flow.

**B3 · Give the link to GitHub as a secret**
1. Repo **Settings → Secrets and variables → Actions → New repository secret**.
2. Name: `CAL_ICS_URL` · Secret: paste the ICS link → **Add secret**.

**B4 · Let the Action save its changes**
Repo **Settings → Actions → General → Workflow permissions** → **Read and write permissions** → **Save**.

**B5 · Test it**
1. Repo **Actions** tab → **Sync Clinic bookings** → **Run workflow**.
2. Open the run: the log says e.g. `Updated booked.json: 1 taken slot(s): 2026-12-17T15:00`.
3. Refresh the agenda page: that slot shows **Taken**.

Good to know:
- Any meeting on your calendar during Clinic hours closes that slot. That's on purpose: you can't take a booking then.
- Events longer than 90 minutes are ignored, so an all-day "AI Day at JPMC" block doesn't close every slot.
- GitHub runs scheduled jobs about every 15 minutes; it can be a few minutes late at busy times.
- GitHub pauses scheduled jobs in a public repo after 60 days with no activity. Publishing the agenda every visit keeps it active.

---

## Part C — Connect the Admin portal

**C1 · Site token (personal account)**
1. github.com → your photo → **Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**.
2. Name `AI Day site publish` · Expiration 90 days · **Only select repositories** → `AI-DAY-JPMC` · **Contents: Read and write**.
3. **Generate token** and copy it (shown once).

**C2 · Connect the site**
(Paste your Zoom links into the Pulse and Clinic **Zoom link** fields when you edit the agenda.)

1. Open `https://dannydiaspro.github.io/AI-DAY-JPMC/admin.html` → **Connections**.
2. Owner `dannydiaspro` · Repository `AI-DAY-JPMC` · Branch `main` · Agenda file `agenda.json` · paste the token → **Connect site**.
3. **Site & agenda** → set the first session date → **Publish to site**.

**C3 · Private notes repo (Microsoft GitHub account)**
1. Signed in with your **Microsoft** GitHub account: **+ → New repository** → name `ai-day-jpmc-notes` · **Private** · Add a README → **Create**.
2. Create a fine-grained token the same way as C1, but for `ai-day-jpmc-notes` (Contents: Read and write). If it says **pending approval**, your org must approve it.
3. Admin → **Connections → Private notes repository** → owner, `ai-day-jpmc-notes`, branch `main`, folder `sessions` → paste → **Connect notes**.

---

## Part D — White Glove booking (EAs book themselves)

1. Outlook → **Bookings with me** → **New meeting type** → "White Glove · 60 min" → set it to **Private**.
2. Availability: 9:00–12:00 on visit days only. Max lead time: 14 days.
   Turn the Teams online meeting **off** and set the location to your Zoom link (or the room).
3. Add required questions: Executive name · Title · Line of business · What should we solve?
4. Share the private link once with your AI Champion's EA to pass to the MDs' EAs.

---

## If something goes wrong

| What you see | Fix |
|---|---|
| Site shows 404 | Wait 2 minutes; check Settings → Pages is set to `main` / root |
| Action fails "CAL_ICS_URL is not set" | Add the secret (B3) with that exact name |
| Action fails on `git push` | Set Workflow permissions to Read and write (B4) |
| Booked slot not showing Taken | Check the booking is on your Outlook calendar (B1); run the Action manually (B5) |
| Admin: "GitHub rejected the token" | Token expired or wrong: create a new one (C1) |
| Admin: "file changed on GitHub" | Click **Reload from site**, redo, publish |
