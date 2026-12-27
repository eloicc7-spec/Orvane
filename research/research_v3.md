# Project 02 · Research V3 — short-form luxury content (28/12/2026)

## 0. Method (verifiable, no estimates presented as data)
- **YouTube (verified, public pages, 27–28/12/2026):**
  - The "Shorts" tab of each channel gives ~48 recent Shorts with views. The view count comes from YouTube's own text and is **rounded** ("11 million").
  - RSS feed: the last 15 uploads with **exact** views and dates.
  - Separation: a video is a Short if it appears in the Shorts tab; it is long-form if it is in the RSS feed and not in that tab.
  - "×median" = the Short's views / the median of that channel's recent Shorts (= how far it stands out from its usual performance).
  - Code: `tools/yt_shorts.py`, data: `shorts_vs_long.json`.
- **TikTok / Instagram:** follower counts verified on public profiles (`social_verified.json`). TikTok does not expose the per-video list without logging in, so we do not show per-video TikTok stats.
- **Visual analysis:** public Short covers (i.ytimg.com), for observation only. **No videos were downloaded or reused.**
  Not available without downloading: exact shot durations, music used (YouTube labels most of them "Original Sound"). Not shown.

## 1. Shorts vs long-form by channel (28 channels)
| Canal | Subs | Shorts en pestaña | Mediana Shorts | Short más destacado (vistas · fecha · ×mediana) | Largos recientes: mediana vistas | Largo top reciente |
|---|---|---|---|---|---|---|
| [@supercarblondie](https://www.youtube.com/@supercarblondie) | 22.5M | 48 | 209,500 | [This 2,000HP Yacht is on EVERY millionaire's wishl](https://www.youtube.com/shorts/ye0CkmoVU-M) · ≈11,000,000 (pestaña, redondeado) · older than the last 15 uploads · ×52.5 | — | — |
| [@Carspotterdailymonaco](https://www.youtube.com/@Carspotterdailymonaco) | 780K | 48 | 27,000 | [Monaco best luxury 💃 #monaco #bestluxury #supercar](https://www.youtube.com/shorts/DffePE54KRg) · ≈78,000 (pestaña, redondeado) · older than the last 15 uploads · ×2.9 | 34,779 | [MONACO CHRISTMAS ELEGANCE 🎄✨#monaco#luxu](https://www.youtube.com/watch?v=2NDS59Xy1KY) · 202,513 · 2026-12-15 |
| [@Shmee150](https://www.youtube.com/@Shmee150) | 247K | 48 | 119,500 | [Introducing the new McLaren W1! 🔥](https://www.youtube.com/shorts/q0BgWvf5p1Y) · ≈970,000 (pestaña, redondeado) · older than the last 15 uploads · ×8.1 | 212,011 | [GROUNDWORKS COMPLETE! Not Long to Go Now](https://www.youtube.com/watch?v=tQE_jTlBx5o) · 212,797 · 2026-12-20 |
| [@TFJJ](https://www.youtube.com/@TFJJ) | 247K | 7 | 23,000 | [Gordon Ramsay’s $1.7m Ferrari Monza SP2 REVEAL!! #](https://www.youtube.com/shorts/nBT9zaf6d3o) · ≈12,000,000 (pestaña, redondeado) · older than the last 15 uploads · ×521.7 | 17,076 | [Gordon Ramsay driving his new Ferrari 29](https://www.youtube.com/watch?v=MWvmZ3U9Vjs) · 159,827 · 2026-12-24 |
| [@WoyshnisMedia](https://www.youtube.com/@WoyshnisMedia) | 803K | 48 | 8,300 | [He was chill thankfully..](https://www.youtube.com/shorts/Xd6HTb8_X7E) · 211,581 (exacto) · 2026-12-19 · ×25.4 | — | — |
| [@ExoticCarspotters](https://www.youtube.com/@ExoticCarspotters) | — | 48 | 12,000 | [Thoughts on this TechArt build? 👇 #techart #porsch](https://www.youtube.com/shorts/luDlAbpovuc) · ≈78,000 (pestaña, redondeado) · older than the last 15 uploads · ×6.5 | 15,000 | [Supercars Accelerating - 1100HP Turbo S,](https://www.youtube.com/watch?v=1VS4g1COKAY) · 75,508 · 2026-12-22 |
| [@Velonl312l](https://www.youtube.com/@Velonl312l) | — | 39 | 247,000 | [Ranking The Most Expensive Car Crash (pt2) 😬 #shor](https://www.youtube.com/shorts/UVaKpbqhctY) · 43,338,087 (exacto) · 2026-03-19 · ×174.1 | 1,032,640 | [Most Expensive Supercar Crashes & Fails ](https://www.youtube.com/watch?v=s8pWD0W11qE) · 1,032,640 · 2026-03-03 |
| [@QuietRacing](https://www.youtube.com/@QuietRacing) | — | 5 | 52,000 | [1200 whp C7 Launch control 👀 #corvette #quiet #qpt](https://www.youtube.com/shorts/VlOY0pC6St4) · 513,030 (exacto) · 2024-09-29 · ×9.9 | 34,490 | [The Quiet Twin Turbo Viper / 4K](https://www.youtube.com/watch?v=0V-wQnxT_wA) · 1,432,369 · 2026-01-30 |
| [@Supercarsonthestreets_official](https://www.youtube.com/@Supercarsonthestreets_official) | — | 48 | 8,950 | [Andrew Tate back in Dubai with his Iconic Bugatti!](https://www.youtube.com/shorts/9JloxvkO7aA) · ≈1,900,000 (pestaña, redondeado) · older than the last 15 uploads · ×212.3 | 52,272 | [SUPERCARS in Dubai November 2026](https://www.youtube.com/watch?v=AlimmKASvLA) · 192,999 · 2026-11-30 |
| [@YachtBuyer](https://www.youtube.com/@YachtBuyer) | 662K | 48 | 19,000 | [600m² of glass 🤯](https://www.youtube.com/shorts/XcdOoJhRGu0) · ≈138,000 (pestaña, redondeado) · older than the last 15 uploads · ×7.3 | 68,246 | [Has This Owner Built the Ultimate Explor](https://www.youtube.com/watch?v=23B9S45v-Qg) · 97,317 · 2026-12-19 |
| [@EnesYilmazer](https://www.youtube.com/@EnesYilmazer) | 4.28M | 48 | 28,500 | [You Found the Dream Home. Now What?](https://www.youtube.com/shorts/FQYtkO9SpmU) · ≈373,000 (pestaña, redondeado) · older than the last 15 uploads · ×13.1 | 2,622 | [Inside Michael Jordan's $15M Basketball ](https://www.youtube.com/watch?v=ZeF03prGyEg) · 7,185 · 2026-08-16 |
| [@Archdigest](https://www.youtube.com/@Archdigest) | 8.08M | 48 | 23,000 | [How Gilded Age Families Mansion Hid Their Servants](https://www.youtube.com/shorts/Z4g0Pjo8Fao) · ≈334,000 (pestaña, redondeado) · older than the last 15 uploads · ×14.5 | 710,430 | [The Morning After SNL With Ashley Padill](https://www.youtube.com/watch?v=Z-QUAw7J0jE) · 1,054,198 · 2026-12-13 |
| [@Porsche](https://www.youtube.com/@Porsche) | 1.65M | 48 | 30,500 | [Big reveal #shorts](https://www.youtube.com/shorts/P4wzMRL9-zs) · ≈951,000 (pestaña, redondeado) · older than the last 15 uploads · ×31.2 | 62,549 | [Porsche x Pixar / The making of Sally Ca](https://www.youtube.com/watch?v=YHWOTZeN5pI) · 333,835 · 2026-12-21 |
| [@Ferrari](https://www.youtube.com/@Ferrari) | 2.39M | 48 | 19,000 | [Lisa's engineers for race night 🎧 Go get ‘em Lisa!](https://www.youtube.com/shorts/BmQXwZXrO4Y) · ≈331,000 (pestaña, redondeado) · older than the last 15 uploads · ×17.4 | 34,083 | [Charles Leclerc in Abu Dhabi 🇦🇪 / 8 Hour](https://www.youtube.com/watch?v=Zup6NLrj46c) · 162,651 · 2026-12-20 |
| [@lamborghini](https://www.youtube.com/@lamborghini) | 64.5K | 48 | 22,000 | [Lamborghini V12 Vision Gran Turismo / Every Detail](https://www.youtube.com/shorts/Cx2X4OEWVwg) · ≈135,000 (pestaña, redondeado) · older than the last 15 uploads · ×6.1 | 13,221 | [Lamborghini World Finals 2026 - Race 1 P](https://www.youtube.com/watch?v=T7cOSz0cvew) · 36,865 · 2026-10-24 |
| [@ROLEX](https://www.youtube.com/@ROLEX) | 26.7M | 48 | 32,500 | [Mirra Andreeva Wins Roland-Garros 2026](https://www.youtube.com/shorts/vqJwX4r7i2I) · ≈133,000 (pestaña, redondeado) · older than the last 15 uploads · ×4.1 | 3,607,633 | [Rolex presents: Rolex and National Geogr](https://www.youtube.com/watch?v=rNV_CXGVkpY) · 12,304,142 · 2026-12-15 |
| [@hodinkee](https://www.youtube.com/@hodinkee) | 17.7K | 48 | 13,500 | [Talking Watches With Brad Pitt And David Fincher](https://www.youtube.com/shorts/98x4IuV-ZSg) · ≈477,000 (pestaña, redondeado) · older than the last 15 uploads · ×35.3 | 61,810 | [Talking Watches, Part Two: Gary Shteynga](https://www.youtube.com/watch?v=RsenJ4XNKRk) · 114,274 · 2026-12-21 |
| [@Courchevel](https://www.youtube.com/@Courchevel) | 17.4K | 7 | 103 | [Neige - 07/01/2016](https://www.youtube.com/shorts/hh3QRDZkbc8) · ≈3,200 (pestaña, redondeado) · older than the last 15 uploads · ×31.1 | 948 | [This is Rusutsu with @ian_morrison, @emi](https://www.youtube.com/watch?v=uEUbTTGWo_g) · 1,232 · 2026-12-07 |
| [@Cercle](https://www.youtube.com/@Cercle) | 3.66M | 48 | 18,000 | [Monolink’s full performance at Cercle Odyssey is o](https://www.youtube.com/shorts/pM7Xk_DfjIA) · ≈625,000 (pestaña, redondeado) · older than the last 15 uploads · ×34.7 | 1,500 | [Massane, Teho - Back From There](https://www.youtube.com/watch?v=oIgHjxeQn3k) · 4,009 · 2026-10-29 |
| [@pacha](https://www.youtube.com/@pacha) | 38.3K | 33 | 1,700 | [Pacha Ibiza 2025 / One Club. One Sanctuary. One Sh](https://www.youtube.com/shorts/5kfwDkr86hw) · ≈33,000 (pestaña, redondeado) · older than the last 15 uploads · ×19.4 | 8,401 | [Solomun - Christmas in Bed 2026](https://www.youtube.com/watch?v=DHk2k4HGxNA) · 119,956 · 2026-12-23 |
| [@visitdubai](https://www.youtube.com/@visitdubai) | 471K | 48 | 2,700 | [Maria Sharapova - DFC](https://www.youtube.com/shorts/TTdXeXrz3mw) · ≈1,900,000 (pestaña, redondeado) · older than the last 15 uploads · ×703.7 | 5,951 | [محمد بن راشد يلتقي عدداً من الشيوخ وأعيا](https://www.youtube.com/watch?v=XQMuQ7aEHMc) · 20,975 · 2026-12-23 |
| [@FourSeasons](https://www.youtube.com/@FourSeasons) | — | 12 | 678 | [Four Seasons Hotel Sydney / Discover Your Sydney E](https://www.youtube.com/shorts/j4n1bp947SE) · ≈1,400 (pestaña, redondeado) · older than the last 15 uploads · ×2.1 | 996 | [“Fall in Love with Christmas in Prague /](https://www.youtube.com/watch?v=1YR5CiG682Q) · 1,063 · 2026-11-24 |
| [@TheBillionaireView-t5f](https://www.youtube.com/@TheBillionaireView-t5f) | — | 3 | 2,200 | [Billionaire Lifestyle Visualization #2](https://www.youtube.com/shorts/jSSSLq5lETA) · 3,422 (exacto) · 2025-07-14 · ×1.5 | 164,398 | [Billionaire Lifestyle Visualization 2025](https://www.youtube.com/watch?v=H4BpQhfrNcQ) · 379,771 · 2025-08-14 |
| [@RichieRich-r18](https://www.youtube.com/@RichieRich-r18) | — | 48 | 24,000 | [Billionaire Lifestyle Monaco🔥💎  #luxurylifestyle #](https://www.youtube.com/shorts/FeDAavtC2Xo) · ≈54,000 (pestaña, redondeado) · older than the last 15 uploads · ×2.2 | 20,754 | [Dreamed Luxury lifestyle of Billionaires](https://www.youtube.com/watch?v=ipwupyxao_U) · 46,171 · 2026-10-11 |
| [@BenTaylorNYC](https://www.youtube.com/@BenTaylorNYC) | 197K | 48 | 53,000 | [my favorite annual tradition 🎈 🎄](https://www.youtube.com/shorts/20gVqEJJuZ8) · 1,229,857 (exacto) · 2026-12-13 · ×22.6 | 50,450 | [Apartment Makeover for my Holiday Party ](https://www.youtube.com/watch?v=zSdWx6UJoTY) · 58,770 · 2026-12-16 |
| [@darylswalker](https://www.youtube.com/@darylswalker) | 275K | 16 | 2,050 | [Neo 2 Fly More Combo Unboxing 👀 #djidrone #drone #](https://www.youtube.com/shorts/9HHQCM_W9cs) · ≈17,000 (pestaña, redondeado) · older than the last 15 uploads · ×8.3 | 71,183 | [you can shoot a feature film on this wei](https://www.youtube.com/watch?v=SygrBVnlRY8) · 332,878 · 2026-09-04 |
| [@BrutalBikes](https://www.youtube.com/@BrutalBikes) | — | 48 | 48,500 | [WE WILL RIDE - TILL WE DIE /// brutal-bikes.com](https://www.youtube.com/shorts/CSdoUXUqwQA) · ≈574,000 (pestaña, redondeado) · older than the last 15 uploads · ×11.8 | 33,073 | [NIGHT LOVE - CITY TAKEOVER - Superbikes ](https://www.youtube.com/watch?v=GFwmgylOZCg) · 211,706 · 2026-08-26 |

## 2. TikTok / Instagram verified
See `competitors_report.md` §B2: Supercar Blondie (TikTok 20.4 M, IG 17 M), Ferrari 7.5 M, Lamborghini 5.7 M, Porsche 5.5 M (TikTok),
GERCOLLECTOR (IG 2 M), Shmee150 (TikTok 899.5 K), Ushuaïa Ibiza (TikTok 701.8 K), Visit Dubai 492.7 K, Rolex 233.8 K, etc.

## 3. What the outliers show (covers of the most standout Short per channel)
1. **A person and an action in frame 1:**
   - The big outliers (TFJJ ×522, Visit Dubai ×704, Supercars on the Streets ×212, Supercar Blondie ×52) open with a human moment: a valet opening a door, a cover coming off a car, a reaction.
   - Pure "stock aesthetic" edits barely stand out (The Billionaire View ×1.5, Richie Rich ×2.2).
2. **Reveal / micro-story > collage:** "unveiling", "arrival", "door opens", "first time". The hook is a promise to see something.
3. **Light and colour:** night with neon/tail lights (cars, motorbikes) or bright daylight with saturated blues. Rarely grey or neutral.
4. **On-screen text:** when present, it is a short curiosity line ("where the DJ no longer plays above you…"), not a title.
5. **Brands (Porsche ×31, Ferrari ×17, Rolex ×4):** campaign aesthetic, very little text, a person in a sporting/aspirational moment.
6. **Implication for us (hypothesis):** with stock footage the risk is looking "generic". Mitigation:
   - Every pilot opens with a **moment** (action/reveal/POV) instead of a static beauty shot.
   - Coherent semantic selection; original music, recognisable as ours; and later our own footage or partnerships.

## 4. Production research and what was implemented (0 USD)
| Area | Free option | Status |
|---|---|---|
| Footage | Mixkit (Free licence, checked per page) — 60+ new searches, 4K/vertical prioritised | ✅ implemented (`survey3.py`) |
| More banks | Pexels / Pixabay: free commercial licence and API, **need a free key (account)** | ⏸ owner decision (no accounts) |
| Semantic selection | CLIP ViT-B/32 (OpenAI weights, MIT) in ONNX on CPU: scores every 0.5 s of every clip against the shot description | ✅ `semantic.py` + `edit3.py` |
| Music | Our own composition + **CC0 samples** (Freesound, licence checked on each sound page: drums, percussion, vocal chops, FX) + our synths; chords/vocals tuned to the key | ✅ `house3.py` + `samples.py` |
| Platform music | **TikTok Commercial Music Library:** pre-cleared for brands; the Content Posting API documents adding CML tracks in Direct Post (requires an approved app and the `discovery.cml.read` scope) | 🔎 compatible with future automation, needs an approved TikTok app |
| | **Meta Sound Collection:** commercial use **only inside Facebook/Instagram** | 🔎 usable only when publishing in the app |
| | **YouTube Audio Library:** licence varies by track; the standard licence is YouTube-only according to secondary sources | ⚠ not suitable for 3 platforms |
| Grade | Our own 3D LUTs (.cube) per film (filmic curve, split toning, highlight roll-off) + exposure matching + soft bloom + grain | ✅ `lut.py` |
| Transitions | Hard cuts on the beat; punch-in only at the drop; **seamless loop** (the last shot ends where the first begins) | ✅ `edit3.py` |
| Learning | Independent P02 system: EDL per shot ↔ retention curve → scores by category, move, length, section, music | ✅ `learn.py` |

Sources (platform music): [TikTok dev – add music](https://developers.tiktok.com/doc/content-posting-api-add-music) ·
[TikTok CML](https://ads.tiktok.com/help/article/commercial-music-library) · [Meta Sound Collection (secondary analysis)](https://usethirdchair.com/blog/meta-sound-collection-what-it-means-for-music-licensing) ·
[YouTube Audio Library (comparison)](https://licenseorg.com/compare/youtube-audio-library-vs-artlist).
