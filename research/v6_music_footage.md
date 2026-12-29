# ORVANE · V6: original music and premium footage access (29/12/2026)

**New direction from the owner:**
- No code-generated music: use the owner's original songs.
- Authentic, licensed footage, with varied shots (wide, aerial, detail, driving, natural human moments, some POV). No constant hands, no repeated clips.
- No new batch of pilots until music and footage are solved.

## 1. Music: what was tested (read-only, 29/12)
**TikTok — Commercial Music Library (CML) via Zernio**

What the Zernio documentation says:
- `GET /v1/accounts/{id}/tiktok/commercial-music` (v2: `GET /v2/accounts/{id}/sounds`).
- **It only returns the top 100 CML tracks trending in each country. There is no search of the full catalogue.**
- The track is attached with `tiktokSettings.musicSoundInfo.musicSoundId = clip.id` (or `id` when there is no clip).
- It needs an account connected through the **TikTok for Business** app. On a developer-app account the post fails.
- Zernio does not check that the sound plays in every country.

Test run:
- 20 country charts (global, ES, US, GB, FR, DE, IT, MX, BR, AE, NL, PT, AR, CO, CH, AT, BE, CA, AU, TR) → **1,038 different CML tracks**.
- Read only, on the ViceCrypta TikTok account: GET, nothing changed. ORVANE has no account yet.
- Result: **none of the 14 songs appears**.
- The CML is mostly cleared/production music (top genres: electronic 280, hip-hop 230, pop 84). Major-label hits ("Summertime Sadness", "Voyage Voyage", "Show Me Love", "Free Your Mind"…) are not usually in it.
- Being absent from the trending charts does not prove a song is absent from the full catalogue. That is only checkable inside the TikTok app (Business account → add sound → "Commercial sounds" → search). Not doable via the API.

**Instagram — Meta's licensed audio via Zernio**
- `GET /v1/accounts/{id}/instagram/audio?audioType=music&q=…` searches **only Meta's catalogue licensed for third-party apps** (smaller than the in-app one).
- It requires an account connected with **Facebook Login**.
- Test: our current account answers `instagram_audio_requires_facebook_login` for all 14 songs. The answer is unverifiable without reconnecting, and that is ViceCrypta's account, so I did not touch it.
- When the Reel is published, `audioConfiguration.audioId` is attached.

**YouTube (Shorts)**
- There is **no API** to add catalogue music to a Short.
- If the song goes inside the video file without a licence, Content ID claims it: revenue goes to the rights holder, or the video gets blocked in some countries. It is not a legal use for a brand.

### Verdict by song
| Song | TikTok (CML, automatable) | Instagram (licensed catalogue API) | YouTube |
|---|---|---|---|
| All 14 | Not in the trending CML of 20 countries → **not usable automatically today** | Unverified (needs a Facebook Login account; the ViceCrypta account was not touched) | No legal automated route |

### Authorised routes, and what can really be automated
| Route | Legal? | Automatable? | Notes |
|---|---|---|---|
| Song inside our MP4 without a licence | ❌ (no sync licence) | — | Claims, muting or removal; risky for a brand |
| TikTok, picked manually in the app (general library) on a **personal/creator** account | ✅ within TikTok's terms for non-commercial use | ❌ manual | Business accounts only see the CML. A brand making commercial content should not use the general library |
| TikTok CML via API (Zernio) | ✅ commercial | ✅ | Only tracks trending in some country; none of the 14 today |
| Instagram, picked manually in the app | ✅ inside IG, under Meta's terms | ❌ manual | Business accounts have a narrower catalogue than creator accounts |
| Instagram API (audioId, Facebook Login) | ✅ | ✅ | Only Meta's third-party catalogue; needs ORVANE connected with Facebook Login |
| YouTube: the Shorts editor's audio library | ✅ inside YouTube | ❌ manual (app) | Some songs may carry claims |
| Mainstream music licence (e.g. Lickd) | ✅ | ✅ (licensed file) | Creator plans are YouTube-only according to secondary sources. The brand product covers organic TikTok/Reels/Shorts; price not public. Paid: owner decision |
| Direct sync licence (label + publisher) | ✅ | ✅ | Expensive and slow for hits |

**Recommendation (0 USD):**
- Export the master **without music, or with a backing bed**, and add the song **inside each app** at publishing time:
  - TikTok creator account;
  - IG creator account;
  - Shorts editor.
- That part is manual (~1 min per platform).
- Automated alternative: CML tracks with the same mood (deep/melodic house) pulled from the trending list, with a pre-listening step.
- With budget: a brand licence (Lickd Brands or similar) for specific songs.

## 2. Footage: sources and alternatives
| Source | Licence | Cost | Real level for supercars/yachts/mansions | Status |
|---|---|---|---|---|
| Pixabay | Pixabay Content License (commercial, no attribution) | 0 | Good for real places (Monaco, Alps, yachts); weak on night supercars, mansions, money | ✅ key working |
| Mixkit | Mixkit Free (commercial); "Restricted" excluded | 0 | Medium; little exclusivity | ✅ |
| Pexels | Pexels License (commercial) | 0 | Better on cars and city at night | ⏸ new API keys paused (V5 note) |
| Coverr / Videvo / Vecteezy / Mazwai / Dareful | mixed (some require attribution or are "editorial") | 0 / freemium | Medium | Coverr host blocked here; check licence clip by clip |
| Brand media sites (Porsche, Ferrari, Lamborghini) | **editorial / press only** | 0 | Excellent | ❌ not for commercial use |
| **Envato Elements** | lifetime commercial licence per Envato (secondary sources disagree) | from **16.50 USD/month** | Good (millions of clips, many luxury) | proposal |
| **Artgrid (Artlist)** | worldwide; one source says social-only | ~20–40 USD/month (annual; unofficial figures) | **Very high** (cinematic, cars, night, travel) | proposal |
| Storyblocks / Pond5 / Adobe Stock / Shutterstock | commercial, per clip or subscription | variable | High per clip, expensive at volume | proposal |
| Licensing from creators (drone/supercar videographers, Monaco/Dubai) | direct licence agreed by email/contract | negotiable | **Authentic, exclusive** | needs owner contact |
| Own footage (Top Marques Monaco, rental of a supercar/yacht with a camera operator) | ours | high | maximum | future |

**Recommendation:**
- (1) 0 USD: Pixabay + Mixkit for places, yachts and the Alps; accept the gaps (night supercars, mansions, money).
- (2) For the brand's quality level: **Artgrid 4K** or **Envato Elements**, one month to test.
- (3) Medium term: licences from creators for exclusive footage.

Pricing sources (unofficial, check before paying): [Artgrid – licenseorg](https://licenseorg.com/guide/video/artgrid) ·
[Envato help](https://help.elements.envato.com/hc/en-us/articles/360000621663-About-Envato-Elements) · [Lickd – Tubefilter](https://www.tubefilter.com/2024/07/18/lickd-youtube-creator-music-licensing/) ·
[Lickd brands – Music Week](https://www.musicweek.com/public_html/index.php/brands/read/lickd-launches-licensed-music-platform-for-brands-social-media-campaigns/092026) ·
[Zernio CML](https://docs.zernio.com/accounts/list-tiktok-commercial-music) · [Zernio IG audio](https://docs.zernio.com/instagram/search-instagram-audio).

## 3. Shot rules for the next batch (applied to edit4 when we produce)
- Rotating types: wide → aerial → detail → driving → natural human moment → POV (≤20 % of shots); **at most 2 hand shots per video**.
- **No clip repeated within a video, nor across videos in the same batch** (cross-video register in `analytics/`).
