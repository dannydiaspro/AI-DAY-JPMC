# AI Days with Microsoft — Deployment Manual

Everything you need to take the site live and run it, in order. Do each part once, then use **Part 9** every visit.

## What you're setting up

| # | Piece | Lives in | What it does |
|---|---|---|---|
| 1 | Public website | Personal GitHub: `dannydiaspro/AI-DAY-JPMC` (GitHub Pages) | Main page, agenda (Pulse + Clinic tabs), library, Admin portal |
| 2 | Calendar sync | Same repo, GitHub Actions | Every 15 min, marks booked Clinic slots as "Taken" |
| 3 | Bookings | Microsoft Bookings (your Microsoft account) | Pulse seats and Clinic slots, with Zoom links |
| 4 | White Glove booking | Bookings with me (private type) | EAs book MDs directly |
| 5 | Private notes repo | Microsoft GitHub account: `ai-day-jpmc-notes` | Session notes + "Ask Danny" requests |
| 6 | Form relay | Azure Function (your Azure subscription) | Turns "Ask Danny" messages into issues in the private repo |
| 7 | Email alerts | GitHub notifications | Emails you each new request, message included |
| 8 | Admin portal | `admin.html` on the site | Dates, agenda, rooms, Zoom links, form address, notes, requests |

**Allow about 90 minutes** the first time. You need: a laptop, your personal GitHub login, your Microsoft GitHub login, Azure portal access, and VS Code (for Part 6).

**Before you start, confirm two things with the right people:**
- Brand: the JPMorgan logo on a public page, and the animated frame around the Microsoft logo.
- Data: storing JPMC employees' questions and your session notes in a Microsoft-owned private GitHub repo.

---

## Part 1 · Put the website live (15 min)

**1.1 Upload the files**
1. Unzip `AI-DAY-JPMC-site.zip` on your laptop.
2. github.com (personal account) → **dannydiaspro/AI-DAY-JPMC** → **Add file → Upload files**.
3. Drag in everything from the unzipped folder **except** the `relay` folder (that goes to Azure in Part 6). Include `assets` and `scripts`.
4. **Commit changes**.

**1.2 Add the hidden workflow file**
The `.github` folder is hidden on most computers, so create it by hand:
1. **Add file → Create new file**. Name: `.github/workflows/sync-booked.yml`
2. Open that file from the unzipped folder in a text editor (Mac: **Cmd + Shift + .** in Finder shows hidden files; Windows: **View → Show → Hidden items**), copy everything, paste, **Commit changes**.

**1.3 Turn on GitHub Pages**
1. Repo **Settings → Pages** → Source **Deploy from a branch** → Branch `main`, folder `/ (root)` → **Save**.
2. In 1–2 minutes the site is live at `https://dannydiaspro.github.io/AI-DAY-JPMC/`.

✅ **Check:** the main page loads and says **To be confirmed** for the date. That's expected until Part 8.

---

## Part 2 · Microsoft Bookings for Pulse and Clinic (20 min)

Your booking link is `aka.ms/Copilot-Clinics-JPMC`. Both buttons on the site use it.

**2.1 Booking page settings**
1. Open Bookings → your Clinic booking page → **Booking page**.
2. Turn **off** "Require a Microsoft 365 account from my organization", so JPMC employees can book.
3. Scheduling policy: **Maximum lead time 14 days** (one visit ahead).

**2.2 Copilot Clinic service**
1. **Services → Add a service**: "Copilot Clinic", **20 minutes**, **maximum attendees 1**.
2. Staff: **you**. Under your staff settings, keep "Events on Office 365 calendar affect availability" **on**.
3. Availability: **3:00–5:00 PM** on visit days.
4. **Add online meeting: OFF** (that would create a Teams link). Put your **Zoom link** in **Location** or **Notes**, so it lands in the confirmation email.
5. Custom questions: Line of business (required) · What do you want to work on? (required).

**2.3 Copilot Pulse service**
1. **Add a service**: "Copilot Pulse", **90 minutes**, **maximum attendees** about 40.
2. Availability: **1:00–2:30 PM** on visit days. **Add online meeting: OFF**, Zoom link in Location/Notes.

**2.4 Every-other-week visits**
Bookings repeats weekly. Block the Thursdays you're **not** visiting with an all-day "Busy" event on your calendar. Bookings won't offer those days, and the site's sync ignores all-day events.

✅ **Check:** book a test Clinic slot from a personal email. The confirmation shows the Zoom link, and the appointment appears on your Outlook calendar.

---

## Part 3 · Automatic "Taken" slots from your calendar (10 min)

How it works: a booking lands on your Outlook calendar → every 15 minutes GitHub reads your calendar's **busy times only** (no titles, no names) → that Clinic slot shows **Taken**. Cancelled bookings free up again on the next run.

**3.1 Publish your calendar (busy times only)**
1. Outlook on the web → **Settings → Calendar → Shared calendars → Publish a calendar**.
2. Calendar: **Calendar** · Permission: **Can view when I'm busy** → **Publish**.
3. Copy the **ICS** link. Treat it like a password.

If **Publish a calendar** is missing, Microsoft policy blocks it for your account. Stop and tell me; the fallback is a Power Automate flow.

**3.2 Give GitHub the link**
1. Repo **Settings → Secrets and variables → Actions → New repository secret**.
2. Name `CAL_ICS_URL` · paste the ICS link → **Add secret**.

**3.3 Let the job save its changes**
Repo **Settings → Actions → General → Workflow permissions → Read and write permissions → Save**.

**3.4 Test**
**Actions** tab → **Sync Clinic bookings** → **Run workflow**. The log shows e.g. `Updated booked.json: 1 taken slot(s)`. Refresh the agenda's **Clinic open times** tab: your test slot says **Taken**.

Good to know:
- Any meeting on your calendar during Clinic hours closes that slot, on purpose.
- Events longer than 90 minutes are ignored, so an "AI Day at JPMC" block doesn't close everything.
- GitHub can run the job a few minutes late. Bookings itself always prevents double booking.
- GitHub pauses scheduled jobs in public repos after 60 days with no activity; publishing each visit keeps it active.

---

## Part 4 · White Glove booking for EAs (5 min)

1. Outlook → **Bookings with me → New meeting type**: "White Glove Session", 60 minutes, **Private**.
2. Availability: **9:00 AM–12:00 PM** on visit days. Max lead time 14 days.
3. Online meeting **off**. Location: "In person, JPMorgan Plano" (add your Zoom link only for "virtual on request").
4. Required questions: Executive name · Title · Line of business · What should we solve?
5. Copy the private link and send it **once** to your AI Champion's EA to share with MDs' EAs. It's never shown on the site.

---

## Part 5 · Private notes repo (Microsoft GitHub account) (10 min)

**5.1 Create the repo**
1. Sign in to github.com with your **Microsoft** GitHub account (use a separate browser profile).
2. **+ → New repository** → owner: your Microsoft account (or approved team org) → name `ai-day-jpmc-notes` → **Private** (not Internal) → tick **Add a README** → **Create**.

**5.2 Token for the Admin portal (notes + requests)**
1. **Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**.
2. Name `AI Days admin` · Expiration 90 days · Resource owner: the owner of `ai-day-jpmc-notes` · **Only select repositories** → `ai-day-jpmc-notes`.
3. Permissions: **Contents: Read and write** and **Issues: Read and write**.
4. **Generate** and copy. If it says **pending approval**, your org must approve it first.

**5.3 Token for the form relay (separate, narrower)**
Same steps, name `AI Days relay`, **Issues: Read and write** only. You'll paste it into Azure in Part 6. Using a separate token means the public form can never touch your notes.

---

## Part 6 · "Ask Danny" form relay on Azure (25 min)

How it works: **form on the site** → **Azure Function** (holds the relay token, checks the message came from your site, blocks bots and floods) → **issue in `ai-day-jpmc-notes`**, labeled by topic and line of business → **GitHub emails you** (Part 7).

**6.1 Create the Function App**
1. portal.azure.com → **Create a resource → Function App**.
2. Hosting: **Flex Consumption** (or Consumption). Pay-per-use; at this volume it's typically within the free grant.
3. Name e.g. `aidays-ask` · Runtime **Node.js 22** · OS **Linux** · Region **South Central US** → **Review + create → Create**.

**6.2 Deploy the code (VS Code)**
1. Install the **Azure Functions** extension in VS Code and sign in to Azure.
2. **File → Open Folder** → the `relay` folder from the zip.
3. Command Palette (**Ctrl/Cmd + Shift + P**) → **Azure Functions: Deploy to Function App** → pick `aidays-ask` → confirm.

**6.3 Settings**
Function App → **Settings → Environment variables** → add, then **Apply**:

| Name | Value |
|---|---|
| `GITHUB_TOKEN` | the `AI Days relay` token from 5.3 |
| `GITHUB_OWNER` | your Microsoft GitHub account or org name |
| `GITHUB_REPO` | `ai-day-jpmc-notes` |
| `ALLOWED_ORIGINS` | `https://dannydiaspro.github.io` |

Then **API → CORS** → add `https://dannydiaspro.github.io` → **Save**.

**6.4 Get the form address**
Function App → **Functions → ask → Get function URL**. It looks like `https://aidays-ask-xxxx.azurewebsites.net/api/ask`. Copy it for Part 8.

Optional, more secure: store `GITHUB_TOKEN` in **Azure Key Vault** and reference it from the setting.

---

## Part 7 · Email alerts for new requests (3 min)

1. In `ai-day-jpmc-notes`, click **Watch → All Activity**.
2. github.com → **Settings → Notifications** → make sure **Email** is on for watching.
3. Turn on **Include your own updates**. The relay creates issues with your token, so without this GitHub treats them as your own activity and may not email you.

✅ **Check (after Part 8):** send a test from the site's **Ask Danny** button. Within a minute an issue appears in the repo and the email includes the full message. If no email arrives, tell me; the fallback is sending email from the Function.

---

## Part 8 · Connect the Admin portal (10 min)

**8.1 Site token (personal account)**
github.com (personal) → **Settings → Developer settings → Fine-grained tokens → Generate**: name `AI Days site publish` · repo `AI-DAY-JPMC` only · **Contents: Read and write**.

**8.2 Connect**
1. Open `https://dannydiaspro.github.io/AI-DAY-JPMC/admin.html` → **Connections**.
2. **Site repository:** owner `dannydiaspro` · repo `AI-DAY-JPMC` · branch `main` · file `agenda.json` · paste the site token → **Connect site**.
3. **Private notes repository:** owner (Microsoft account/org) · `ai-day-jpmc-notes` · `main` · folder `sessions` · paste the `AI Days admin` token → **Connect notes**.
4. Tick **Remember on this device** only on your own laptop. Click **Lock** on shared computers.

**8.3 First publish**
**Site & agenda** tab:
1. **Visit dates:** first session, repeat **Every 2 weeks**. Leave empty to show "To be confirmed".
2. **Copilot Pulse:** room, Zoom link, booking link, topics with product tags.
3. **Copilot Clinic:** room, Zoom link, booking link, slot length 20.
4. **Settings:** paste the form address from 6.4.
5. **Topics are for:** the next visit → **Publish to site**. Live in about a minute.

✅ **Final check:** main page shows the date and countdown; agenda tabs work; a test Clinic booking shows **Taken** within 15 minutes; a test **Ask Danny** message shows up in **Admin → Requests** and in your email.

---

## Part 9 · Every visit (10 min)

| When | Where | What |
|---|---|---|
| Week before | Admin → Site & agenda | Confirm the date, set Pulse topics, rooms and Zoom links → **Publish** |
| Week before | Outlook | Make sure non-visit Thursdays are blocked |
| Visit day | Site | Buttons and slots gray out on their own as times pass |
| After each session | Admin → Session notes | Notes, ideas, use cases, pain points, follow-ups |
| Weekly | Admin → Requests | Review, hand off to the account team, **Mark done** |
| After a Pulse | `library.html?edit` | Add the recording → **Download library.json** → upload it to the repo |

**Change of plans:** Admin → Visit dates → **move** or **cancel** one visit → Publish. Every page, slot and countdown follows.

---

## Troubleshooting

| What you see | Fix |
|---|---|
| Site shows 404 | Wait 2 min; check Settings → Pages is `main` / root |
| Date still "To be confirmed" | Admin → set first session → Publish; refresh after a minute |
| Clinic slot not "Taken" | Is the booking on your Outlook calendar? Run the sync job by hand (Part 3.4) |
| Sync job: "CAL_ICS_URL is not set" | Add the secret with that exact name (3.2) |
| Sync job fails on `git push` | Workflow permissions → Read and write (3.3) |
| Form: "isn't connected yet" | Admin → Settings → paste the form address → Publish |
| Form: "Something went wrong" | Azure: check the 4 environment variables and CORS (6.3); confirm the relay token has Issues: Read and write |
| No email for a request | Watch → All Activity, and "Include your own updates" (Part 7) |
| Admin: "GitHub rejected the token" | Token expired: create a new one with the same permissions |
| Admin: "file changed on GitHub" | **Reload from site**, redo the change, Publish |
| Requests tab: token error | The `AI Days admin` token needs **Issues: Read and write** |

## Tokens at a glance

| Token | Account | Repo | Permissions | Used by |
|---|---|---|---|---|
| AI Days site publish | Personal | `AI-DAY-JPMC` | Contents RW | Admin portal (publish) |
| AI Days admin | Microsoft | `ai-day-jpmc-notes` | Contents RW + Issues RW | Admin portal (notes, requests) |
| AI Days relay | Microsoft | `ai-day-jpmc-notes` | Issues RW | Azure Function only |
| `CAL_ICS_URL` | — | `AI-DAY-JPMC` secret | Busy times only | Calendar sync job |

Tokens expire (90 days). GitHub emails you a week before; create a new one and paste it in the same place.
