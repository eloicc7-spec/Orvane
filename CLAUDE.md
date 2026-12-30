# CLAUDE.md — ORVANE (independent brand; keep < 120 lines)

ORVANE = aspirational luxury short-form brand (cars, money, watches, yachts, mansions, travel, experiences, lifestyle).
**Language: Spanish (test phase).** Provisional name; no social accounts yet. Owner: decides budget, accounts, publication.

## Hard rules
- **Independent from ViceCrypta:** no shared code, accounts, credentials, budgets, ledgers or schedules.
- **Never** read, print, store or commit a key. Keys come from this environment only (env vars / proxy network secrets).
- **Footage:**
  - Commercially licensed only (Pixabay, Mixkit "Free", Storyblocks with an active subscription).
  - Storyblocks: `get_download_url` LICENSES and records a download → call it only when the owner explicitly asks.
  - **Never use EDITORIAL clips** (most Bugatti and many street or hotel supercars): run `python3 tools/sb_rights.py <ids>` before choosing.
  - Without a subscription, use only watermarked previews, for private tests.
- **Music:**
  - No code-generated music (owner decision P02-012).
  - The owner's songs only through authorised routes: added inside each app at publishing time; TikTok CML via API; Meta licensed audio (Facebook Login); a licence bought by the owner. Never baked into a master without a licence.
- **Honesty:**
  - Never name a place the footage does not show.
  - Brands are background only, never an implied endorsement.
- **Spending:** 0 USD until the owner approves (see BUDGET.md). No subscriptions or services without the owner's written OK.
- **Publishing:** nothing is published or scheduled until the owner approves ORVANE accounts and the publishing procedure.

## Start of a session
1. Read `STATE.md`, `NEXT.md`, the last 10 rows of `decisions.md` and `learning.md` (evidence-classed).
2. Fresh container: `bash tools/setup_p02.sh` (deps, fonts, CC0 samples, footage keepers; media in /home/user/p02data, never in git).
3. Work on the default branch with small commits; update STATE/NEXT before stopping.

## Production method (learned P02-001…015)
- **Frame 1 = "the moment"** (action / reveal / POV), never an empty landscape or a logo.
- **Shot types rotate:** wide → aerial → detail → driving → human → POV (≤20 %); ≤2 hand shots per video; no clip repeated within a batch.
- **V8 = six series** (`research/identity_v8.md`); editor `tools/edit8.py`, checks `tools/check_v8.py`, register `tools/register_v8.py`, voice `tools/voice_master.py`, 3D `tools/path3d.py`.
- **V11 images:** `tools/still_move.py` animates A/B image pairs that differ only in light (0 USD, geometry locked); paid AI only for real shape changes.
- **V12 one man:** `tools/same_man.py` tells a whole story from A/B pairs of one character (light switches, short cuts); `tools/domino3d.py` + `domino3d_finish.py` = 3D domino; a run cannot be faked for more than ~0.6 s per shot.
- **Three registers tested:**
  - A "After Dark" (night, 1 shot per beat);
  - B "Riviera" (day, aerials, people);
  - C "Quiet Money" (slow 3–4-beat takes, mono).
- **Editor:** `tools/edit4.py` (hand EDL on a beat grid, SAR 1:1 check, looks noir/alpine/dream/mono). EDLs in `scripts/`.
- **Research tools:**
  - `tools/pixabay.py` (key via env `PIXABAY_API_KEY`);
  - `tools/sb_survey.py` and `tools/sb_comps.py` (Storyblocks previews);
  - `tools/yt_shorts.py` (Shorts vs long);
  - `tools/music_rights.py` (TikTok CML / IG audio, read-only).
- **Learning:** `tools/learn.py` (EDL ↔ retention). Classes: pending → preliminary (≥3 videos) → consolidated (≥8).
