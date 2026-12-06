# Changelog - fomoreferralcode/fomoapp

## 6 December 2026 - B2-3: two new pages (X cashtag trading, supported chains)

- New page `/fomo-x-cashtag-trading/`: since 10 November 2026, a Solana token cashtag on X opens a Trade on fomo button (Help Center 17831976, Fomo and Solana announcements 10 November 2026). Steps: tap cashtag, read the price screen, tap Trade on fomo, buy from your cash balance. What has not been published is stated plainly: which countries and devices the Fomo route covers, and how a cashtag shared by several tokens is resolved. The X referral trap is covered: an account created from an X token link gets a referral recorded at signup, so CODE10 must be in place first (Help Center 15171268).
- New page `/fomo-supported-chains/`: all 8 chains from Help Center 14436558 (updated 9 November 2026), one account and one cash balance, deposit asset per chain (USDC except USDG on Robinhood Chain), gas covered on Solana only. Corrects the live "6 chains" count on fomoapp.io, "7 chains" on fomo-trading.com, and "4 chains" in one copyfomo.com table, as facts only, checked 6 December 2026. Index links both new pages; both are in sitemap.xml, llms.txt, feed.xml, and README.md.

## 6 December 2026 - D2 trust + consistency (copy error, footer touch, unsourced claims, ghost promise, code-card dialect)

- Copy failure is no longer silent: when clipboard.writeText and the execCommand fallback both fail, the code card shows "Copy failed, select the code manually" (all 5 pages).
- Footer links now have 0.625rem vertical padding (about 40px touch target). Nav blur keeps a one-line purpose comment in styles.css.
- Removed the unsourced "you can start trading in under a minute" claim from the index and the how-to-use page; the how-to-use signup paragraph now only states Help Center facts (Apple ID / Google sign-in, two wallets, no seed phrase). The "no lengthy verification" claim in the same paragraph is gone with it.
- Ghost promises removed: the how-to-trade paper-trading section no longer says a full paper-trading debunk is planned for the CODE10 hub, and the same "planned for the CODE10 hub" promise is removed from the perps section, the gas paragraph, and the age-gate paragraph on the download page. None of those hub pages exists yet.
- Code-card dialect unified to the family style: struck-through 0.50% and bold 0.45% (all 5 pages).

## 6 December 2026 - Fase A (fee and template fixes, live as 84d857f8)

- A-1 fixed: the $75 fee was $1.50 in the fee tables and README; the correct fee is $0.95 (band $47.50 to $189.99, fixed $0.95). The $190 row now lists both honest outcomes, $0.95 floor or $0.86 rate, with the note that the Help Center gives two answers at exactly $190. The $250 referrer share in the fee CSV is now 0.28125, and two $190 fee-line-check rows were added to the CSV.
- Referral narrative aligned with Help Center 15171268: the mobile app asks for a code at login, the web app applies an invite-link code on its own after login, and a code can only be applied until the first trade. The download page no longer says the code is gone when you sign up without one: in-app support can attach it until the first trade.
- Meta descriptions on all 5 pages trimmed to 147-158 characters, each with its own short twitter:description. JSON-LD now matches the hub form: Offer, SoftwareApplication, and WebApplication nodes on all 5 pages, WebPage dateModified with time, no datePublished or inLanguage, Dataset license CC BY 4.0. LICENSE (CC BY 4.0) and LICENSE-CODE (MIT) added. og:locale and og:updated_time added to all 5 pages.
- scripts/fomo_app_check.py gains check-fees, which validates every fee-table row against the fee bands and now runs in check-all. It fails on the old tables and passes on the fixed ones.

## 6 December 2026 - UI/UX upgrade + unify template (04c0d922)

- UI/UX upgrade + unify template with the CODE10 hub: head meta (robots, twitter:title, og:type article on spokes) and shared UI tokens aligned with the hub.
- The four guides keep their content; no fee numbers changed in this commit.

## 6 December 2026 - Wave-1 (first push)

- Index `/` (Fomo App: Download, Sign Up With Referral Code CODE10, and Trade) + 4 spokes: `/fomo-app-download/`, `/how-to-use-the-fomo-app/`, `/how-to-trade-on-fomo/`, `/fomo-app-apk/`.
- App-first, invite-first order on every money page: open fomo.family/r/CODE10 first, then download, then sign up. The referral box inside the app is covered as a section in `/how-to-use-the-fomo-app/` (iOS, Android, web; fee line; four reasons a code fails), not as a page of its own.
- `/fomo-app-referral-code/` is NOT built here: that phrase belongs to the CODE10 hub (how-to-enter + which-code pages, already live) per research adjudication §4.3. The APK spoke is a debunk, not an app-referral-code page.
- Adjudications applied (§4.3): app-download and how-to-trade belong to this repo, so the CODE10 hub plan drops Wave-3 W3-8 (app-download) and W3-1 (how-to-trade). Clans belongs to the fomofamily repo, so the hub plan drops W3-7 (clans). The trade link in the fomofamily repo's clans page still needs retargeting to this repo's `/how-to-trade-on-fomo/` (follow-up push to fomofamily, after this repo is live).
- Open data: fee schedule CSV (same file as the CODE10 hub, byte for byte, md5 74514eebb90fa0e73d020f852e111283), app facts JSON (source + check date per fact), quick answers JSON, download checks CSV (no APK rows), and the `scripts/fomo_app_check.py` checker (fee calculator, $200 check, facts validation, download-checks validation, outbound-link liveness, invite-link counts, claims audit).
- QR invite bridge on the hub code card (inline SVG, generated with segno, version 3-Q, opens fomo.family/r/CODE10).
- Meta: robots.txt, sitemap.xml (5 URLs, lastmod 2026-12-06), llms.txt, feed.xml (5 items), 404.html.
- All facts checked 6 December 2026 against Fomo Help Center articles 15171268, 14436214, 14436558, 15453645, 15170883, 15171239, the Apple iTunes Lookup API (App Store 4.8, 28,968 ratings, version 1.108.4, iOS 16.4+), the Google Play listing (4.6, 9.49K reviews, updated 30 November 2026, package family.fomo.app), and fomo.family/affiliates ($16.3M+ in referral fees paid to date).
- Honest hedges kept in the content: the $190-$211 zone is unanswered by the Help Center (three $200 outcomes stated); the minimum Android version is not shown on the Google Play web listing fetched 6 December 2026 (Android 9 or later is the minimum recorded in the research notes, with the hedge in the facts JSON and the download page); the perps launch date (11 June 2026) and the 299-market count were NOT verified from the Help Center and are not used anywhere; tab labels are given with the check date because labels change between app versions.
- No screenshots in Wave-1. No og-image yet (needs a browser upload later). The GSC verification file google31dc725f943d920c.html is live.
