#!/usr/bin/env python3
"""Fomo App guide (CODE10) checks.

Modes:
  fee <amount> [--no-code]   Fee for a spot trade of <amount> USDC (default: with CODE10).
  check-200                  The three $200 fee outcomes (ambiguous zone;
                             the $250 preview, $1.13 vs $1.25, is decisive).
  check-facts                Every fact in data/fomo-app-facts-2026.json has source + checked date.
  check-downloads            data/fomo-app-download-checks-2026.csv has no APK row, seller is
                             FOMO Labs Inc., Android package is family.fomo.app, and iOS and
                             Android minimum versions are present.
  check-links                Every outbound link to sibling repos, referralcode.site,
                             Perplexity, Spotify, fomo.family and help.fomo.family in the five
                             HTML pages resolves to HTTP 200 (live check via curl).
  check-invite               Every money page carries fomo.family/r/CODE10 at least twice.
  check-claims               No discount claim above 10%, no perps referral-discount claim,
                             no stale chain counts (correct count is 9), no private Rewards numbers.
  check-fees                 Every fee-table row in index.html, how-to-trade-on-fomo/index.html
                             and README.md matches the fee bands; the $190-$211 zone must
                             list both outcomes ($0.95 floor or percentage rate).
  check-all                  Runs check-200, check-facts, check-downloads, check-links,
                             check-invite, check-claims, check-fees.
"""
import csv
import json
import os
import re
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(os.environ.get("FOMOAPP_ROOT") or Path(__file__).resolve().parent.parent)
BASE_URL = "https://fomoreferralcode.github.io/fomoapp/"
INVITE = "fomo.family/r/CODE10"
PAGES = [
    ROOT / "index.html",
    ROOT / "fomo-app-download" / "index.html",
    ROOT / "how-to-use-the-fomo-app" / "index.html",
    ROOT / "how-to-trade-on-fomo" / "index.html",
    ROOT / "fomo-app-apk" / "index.html",
]
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

# Outbound domains the live check covers. Plain fomo.family links (other than the
# invite link and help.fomo.family) are not allowed anywhere in the pages.
LINK_DOMAINS = (
    "fomoreferralcode.github.io",
    "referralcode.site",
    "xzxmuserver.github.io",
    "www.perplexity.ai",
    "open.spotify.com",
    "fomo.family",
    "help.fomo.family",
)


def fee(amount, code=True):
    """Spot fee for a trade of `amount` USDC on the Solana lowest-fee route.

    Money rounds half up: $250 at 0.45% is $1.125, which is $1.13, not
    $1.12. Python's round() uses banker's rounding on binary floats and
    gets this wrong, so the math is done in Decimal.
    """
    amt = Decimal(str(amount))
    if amt < 5:
        return 0.10
    if amt < Decimal("47.50"):
        return float((amt * Decimal("0.02")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    if amt < 190:
        return 0.95
    rate = Decimal("0.0045") if code else Decimal("0.005")
    return float((amt * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def cmd_fee(args):
    if len(args) < 1:
        print("usage: fomo_app_check.py fee <amount> [--no-code]")
        return 1
    try:
        amount = float(args[0])
    except ValueError:
        print("fee: amount must be a number")
        return 1
    code = "--no-code" not in args
    print(f"${amount:g} trade: ${fee(amount, code):.2f} {'with CODE10' if code else 'without a code'}")
    if code:
        print(f"${amount:g} trade: ${fee(amount, False):.2f} without a code")
        if 190 <= amount <= 211:
            print("Note: the $190 to $211 zone is unanswered by the Help Center: the $0.95 "
                  "floor and the percentage rate both give an answer here, so the figure "
                  "above is the percentage-rate outcome only.")
    return 0


def cmd_check_200(_args):
    ok = True
    got = (fee(200, True), fee(200, False))
    # The percentage-rate outcome is $0.90; the fixed-floor outcome is $0.95.
    # The Help Center does not say which applies in the $190-$211 zone.
    print(f"$200 with CODE10, percentage rate: ${fee(200, True):.2f} (expect $0.90)")
    print(f"$200 with CODE10, fixed floor:     $0.95 (expect $0.95)")
    print(f"$200 with no code:                 ${fee(200, False):.2f} (expect $1.00)")
    if abs(fee(200, True) - 0.90) > 0.001:
        print("FAIL: $200 CODE10 percentage-rate outcome is not $0.90")
        ok = False
    if abs(fee(200, False) - 1.00) > 0.001:
        print("FAIL: $200 no-code outcome is not $1.00")
        ok = False
    if abs(fee(250, True) - 1.13) > 0.001:
        print(f"FAIL: $250 CODE10 is ${fee(250, True):.2f}, expect $1.13")
        ok = False
    print("check-200:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def cmd_check_facts(_args):
    path = ROOT / "data" / "fomo-app-facts-2026.json"
    data = json.loads(path.read_text())
    facts = data.get("facts", [])
    ok = True
    if not facts:
        print("FAIL: no facts in fomo-app-facts-2026.json")
        return 1
    for fact in facts:
        key = fact.get("key", "?")
        if not fact.get("source"):
            print(f"FAIL: fact {key} has no source")
            ok = False
        if not fact.get("checked"):
            print(f"FAIL: fact {key} has no checked date")
            ok = False
        if not fact.get("value"):
            print(f"FAIL: fact {key} has no value")
            ok = False
    print(f"check-facts: {len(facts)} facts, " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def cmd_check_downloads(_args):
    path = ROOT / "data" / "fomo-app-download-checks-2026.csv"
    ok = True
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        print("FAIL: download-checks CSV is empty")
        return 1
    for row in rows:
        store = row.get("store", "?")
        if "apk" in store.lower() or "apk" in row.get("listing_name", "").lower():
            print(f"FAIL: APK row present: {store}")
            ok = False
        if row.get("seller") != "FOMO Labs Inc.":
            print(f"FAIL: seller for {store} is {row.get('seller')!r}, expect 'FOMO Labs Inc.'")
            ok = False
    play = [r for r in rows if r.get("store") == "Google Play"]
    if not play:
        print("FAIL: no Google Play row")
        ok = False
    elif play[0].get("package") != "family.fomo.app":
        print(f"FAIL: Android package is {play[0].get('package')!r}, expect 'family.fomo.app'")
        ok = False
    ios = [r for r in rows if r.get("store") == "App Store"]
    if not ios or "16.4" not in (ios[0].get("minimum_version") or ""):
        print("FAIL: iOS minimum version missing or not 16.4")
        ok = False
    if not play or "9" not in (play[0].get("minimum_version") or ""):
        print("FAIL: Android minimum version missing")
        ok = False
    print(f"check-downloads: {len(rows)} rows, " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def _outbound_urls():
    urls = set()
    href_re = re.compile(r'href="([^"]+)"')
    for page in PAGES:
        for m in href_re.finditer(page.read_text()):
            url = m.group(1)
            if url.startswith("https://") and any(d in url for d in LINK_DOMAINS):
                urls.add(url)
    return sorted(urls)


def _http_code(url):
    try:
        out = subprocess.run(
            ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-L",
             "-A", UA, "--max-time", "30", url],
            capture_output=True, text=True, timeout=60,
        )
        return out.stdout.strip()
    except Exception as e:
        return f"error: {e}"


def cmd_check_links(_args):
    urls = _outbound_urls()
    ok = True
    for url in urls:
        # Self-links (this repo's own canonical URLs) are checked against the
        # A wrong canonical path fails here, before it can mislead readers.
        if url.startswith(BASE_URL):
            rel = url[len(BASE_URL):]
            local = ROOT / rel if rel and not rel.endswith("/") else ROOT / rel / "index.html"
            if rel == "":
                local = ROOT / "index.html"
            if local.exists():
                print(f"OK  local {url}")
            else:
                print(f"FAIL missing local file for {url}")
                ok = False
            continue
        code = _http_code(url)
        mark = "OK " if code == "200" else "FAIL"
        if code != "200":
            ok = False
        print(f"{mark} {code} {url}")
    print(f"check-links: {len(urls)} outbound URLs, " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def cmd_check_invite(_args):
    ok = True
    for page in PAGES:
        text = page.read_text()
        n = text.count(INVITE)
        rel = page.relative_to(ROOT)
        mark = "OK " if n >= 2 else "FAIL"
        if n < 2:
            ok = False
        print(f"{mark} {rel}: {n} invite links (min 2)")
    print("check-invite:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def _sentences(text):
    plain = re.sub(r"<[^>]+>", " ", text)
    plain = re.sub(r"\s+", " ", plain)
    return re.split(r"(?<=[.!?])\s+", plain)


def cmd_check_claims(_args):
    ok = True
    for page in PAGES:
        text = page.read_text()
        rel = page.relative_to(ROOT)
        # Discount claims above 10%: any "N% off" with N > 10.
        for m in re.finditer(r"(\d+(?:\.\d+)?)\s*%\s*off", text, re.I):
            if float(m.group(1)) > 10:
                print(f"FAIL: {rel}: discount claim above 10%: {m.group(0)!r}")
                ok = False
        # No stale chain count presented as fact (the correct count is 9).
        # A debunk sentence ("write 6 chains, and that number is wrong")
        # is allowed: it must carry a debunk marker in the same sentence.
        for sent in _sentences(text):
            # "the other eight chains" is correct: nine total minus Solana.
            stale = [m for m in re.finditer(r"\b[678] chains\b|\b(?:six|seven|eight) chains\b", sent, re.I)
                     if not sent[:m.start()].lower().endswith("other ")]
            if stale:
                if not re.search(r"\b(wrong|not|false|incorrect|never|mistake|error|short|stale)\b", sent, re.I):
                    print(f"FAIL: {rel}: stale chain-count claim (correct count is 9): {sent.strip()[:120]!r}")
                    ok = False
        # No positive perps referral-discount claim. Denials ("no discount",
        # "does not change", "never") are allowed.
        for sent in _sentences(text):
            if "perp" in sent.lower() and "discount" in sent.lower():
                low = sent.lower()
                if not re.search(r"\b(no|not|never|does not|has not|has never|without)\b", low):
                    print(f"FAIL: {rel}: positive perps-discount claim: {sent.strip()[:120]!r}")
                    ok = False
        # No private Rewards numbers: first-person referral earnings/counts.
        for pat in (r"my referrals", r"I have referred", r"referral earnings",
                    r"referred \d+", r"\d+ referrals"):
            if re.search(pat, text, re.I):
                print(f"FAIL: {rel}: private Rewards claim: {pat!r}")
                ok = False
    print("check-claims:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def _expected_fees(amount):
    """(no-code fee, with-CODE10 fee) for a Solana lowest-fee-route trade.

    Returns None for the with-code fee inside the $190-$211 zone, where the
    Help Center gives two answers (the $0.95 floor or the percentage rate).
    """
    amt = Decimal(str(amount))
    if amt < 5:
        return (Decimal("0.10"), Decimal("0.10"))
    if amt < Decimal("47.50"):
        v = (amt * Decimal("0.02")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return (v, v)
    if amt < 190:
        return (Decimal("0.95"), Decimal("0.95"))
    std = (amt * Decimal("0.005")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if amt <= 211:
        return (std, None)
    code = (amt * Decimal("0.0045")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return (std, code)


def _parse_fee_cells(cells):
    """Fee-cell text ('$0.90 or $0.95', '0.10') -> list of Decimals."""
    return [Decimal(x) for x in re.findall(r"([\d.]+)", " ".join(cells))]


def cmd_check_fees(_args):
    ok = True
    total = 0
    html_re = re.compile(
        r'<tr><td>\$([\d,]+)</td><td class="num">([^<]*)</td><td class="num">([^<]*)</td>')
    md_re = re.compile(
        r'^\| \$([\d,]+) \| \$([^|]*) \| \$([^|]*) \|', re.M)
    sources = [
        (ROOT / "index.html", html_re),
        (ROOT / "how-to-trade-on-fomo" / "index.html", html_re),
        (ROOT / "README.md", md_re),
    ]
    for path, pattern in sources:
        rel = path.relative_to(ROOT)
        rows = pattern.findall(path.read_text())
        if not rows:
            print(f"FAIL: {rel}: no fee-table rows found")
            ok = False
            continue
        for size_s, no_s, code_s in rows:
            total += 1
            amount = Decimal(size_s.replace(",", ""))
            exp_no, exp_code = _expected_fees(amount)
            got_no = _parse_fee_cells([no_s])
            got_code = _parse_fee_cells([code_s])
            label = f"{rel} ${amount:g}"
            if got_no != [exp_no]:
                print(f"FAIL: {label}: no-code fee is {got_no}, expect ${exp_no:.2f}")
                ok = False
                continue
            if exp_code is None:
                # $190-$211 zone: the cell must list both honest outcomes,
                # the $0.95 floor and the percentage rate.
                rate = (amount * Decimal("0.0045")).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP)
                if set(got_code) != {Decimal("0.95"), rate}:
                    print(f"FAIL: {label}: with-CODE10 fee is {got_code}, expect both "
                          f"$0.95 floor and ${rate:.2f} rate in the $190-$211 zone")
                    ok = False
                    continue
            elif got_code != [exp_code]:
                print(f"FAIL: {label}: with-CODE10 fee is {got_code}, expect ${exp_code:.2f}")
                ok = False
                continue
            print(f"OK   {label}: no-code ${exp_no:.2f}, CODE10 "
                  f"{'both zone outcomes' if exp_code is None else '$' + format(exp_code, '.2f')}")
    print(f"check-fees: {total} rows, " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def cmd_check_all(_args):
    results = []
    for name, fn in (
        ("check-200", cmd_check_200),
        ("check-facts", cmd_check_facts),
        ("check-downloads", cmd_check_downloads),
        ("check-links", cmd_check_links),
        ("check-invite", cmd_check_invite),
        ("check-claims", cmd_check_claims),
        ("check-fees", cmd_check_fees),
    ):
        print(f"--- {name} ---")
        results.append((name, fn([])))
    failed = [n for n, rc in results if rc != 0]
    print("check-all:", "PASS" if not failed else f"FAIL ({', '.join(failed)})")
    return 0 if not failed else 1


COMMANDS = {
    "fee": cmd_fee,
    "check-200": cmd_check_200,
    "check-facts": cmd_check_facts,
    "check-downloads": cmd_check_downloads,
    "check-links": cmd_check_links,
    "check-invite": cmd_check_invite,
    "check-claims": cmd_check_claims,
    "check-fees": cmd_check_fees,
    "check-all": cmd_check_all,
}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print("usage: fomo_app_check.py <" + "|".join(COMMANDS) + "> [args]")
        return 1
    return COMMANDS[sys.argv[1]](sys.argv[2:])


if __name__ == "__main__":
    raise SystemExit(main())
