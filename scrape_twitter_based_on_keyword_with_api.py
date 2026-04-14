# -*- coding: utf-8 -*-
"""Twitter (X) scraping with snscrape + auto cookie pickup from browser cache."""

import os
import sys
import subprocess
import importlib
from datetime import date, datetime
from itertools import islice
from pathlib import Path

# --- hard guard: snscrape doesn't support 3.12/3.13 reliably ---
if sys.version_info >= (3, 12):
    raise SystemExit("snscrape currently breaks on Python 3.12/3.13. Please run with Python 3.11.")

def install_and_import(package, import_name=None):
    try:
        return importlib.import_module(import_name or package)
    except ImportError:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])
        return importlib.import_module(import_name or package)

snscrape = install_and_import("snscrape.modules.twitter")
pd = install_and_import("pandas")
tz = install_and_import("dateutil.tz")
bc3 = install_and_import("browser-cookie3")

# ============== Auto-cookie plumbing =================

def write_netscape_cookie_file(cookiejar, outfile_path, domain_filters=("x.com", "twitter.com")):
    """
    Write a CookieJar to Netscape cookies.txt format that snscrape understands.
    Filters to the specified domains.
    """
    lines = [
        "# Netscape HTTP Cookie File",
        "# This file was generated automatically for snscrape.",
        "# Format: domain\tflag\tpath\tsecure\texpiration\tname\tvalue",
    ]

    # Deduplicate cookies by (domain, path, name)
    seen = set()
    for c in cookiejar:
        dom = (c.domain or "").lstrip(".")
        if not any(dom.endswith(df) for df in domain_filters):
            continue

        key = (c.domain, c.path, c.name)
        if key in seen:
            continue
        seen.add(key)

        domain_field = c.domain if c.domain.startswith(".") else "." + c.domain if c.domain else ""
        include_subdomains = "TRUE" if domain_field.startswith(".") else "FALSE"
        path = c.path or "/"
        secure = "TRUE" if c.secure else "FALSE"
        # Use 0 when expiry is None (session cookie). snscrape will still try to use it.
        expiry = str(int(getattr(c, "expires", 0) or 0))
        name = c.name or ""
        value = c.value or ""
        lines.append("\t".join([domain_field, include_subdomains, path, secure, expiry, name, value]))

    outfile_path.parent.mkdir(parents=True, exist_ok=True)
    outfile_path.write_text("\n".join(lines), encoding="utf-8")
    return outfile_path.exists() and outfile_path.stat().st_size > 0

def ensure_snscrape_cookie_file():
    """
    If SNSCRAPE_TWITTER_COOKIES_FILE is unset or missing, try to extract cookies
    from local browsers via browser-cookie3 and write a cookies.txt for snscrape.
    """
    # Respect existing env if valid
    env_path = os.environ.get("SNSCRAPE_TWITTER_COOKIES_FILE")
    if env_path and Path(env_path).exists():
        print(f"🍪 Using existing cookie file from env: {env_path}")
        return env_path

    # Default target path (matches snscrape docs)
    default_path = Path.home() / ".config" / "snscrape" / "twitter_cookies.txt"

    try:
        print("🔐 Attempting to load X/Twitter cookies from your browser keychain…")
        # Some browsers partition x.com vs twitter.com. Grab both and merge.
        jar_x = bc3.load(domain_name="x.com")
        jar_tw = bc3.load(domain_name="twitter.com")
        # Merge: load() returns a CookieJar; easiest way is to add both into one.
        for c in jar_tw:
            jar_x.set_cookie(c)

        success = write_netscape_cookie_file(jar_x, default_path)
        if success:
            os.environ["SNSCRAPE_TWITTER_COOKIES_FILE"] = str(default_path)
            print(f"✅ Cookies saved for snscrape -> {default_path}")
            return str(default_path)
        else:
            print("⚠️ Could not write a usable cookies.txt (no matching cookies found).")
            return None
    except Exception as e:
        print(f"⚠️ Cookie extraction failed: {e}")
        return None

# Try to prepare cookies before searching
ensure_snscrape_cookie_file()

# ============== Your original config =================

search_term = "Bhavesh Bhatt Data Scientist"
from_date_str = "2019-01-01"
end_date = date.today()
max_results = 100
user_name = "_bhaveshbhatt"

from_date = datetime.strptime(from_date_str, "%Y-%m-%d").date()
until_date = end_date
# Tip: X’s search is finicky; including both brands in query can help, but this is fine.
query = f"{search_term} since:{from_date.isoformat()} until:{until_date.isoformat()}"

# ============== Scraping helpers =====================

def try_search(query, limit):
    print(f"\n🔍 Searching: '{query}'")
    tweets = []
    try:
        scraper = snscrape.TwitterSearchScraper(query)
        for tw in islice(scraper.get_items(), limit):
            tweets.append({
                "id": tw.id,
                "date": tw.date.astimezone(tz.tzlocal()).strftime("%Y-%m-%d %H:%M:%S"),
                "user": getattr(tw.user, "username", None),
                "content": tw.content,
                "url": tw.url,
            })
        return tweets, None
    except Exception as e:
        return None, e

def fetch_user_tweets(username, limit, from_d, until_d):
    print(f"\n👤 Scraping user timeline: @{username}")
    tweets = []
    scraper = snscrape.TwitterUserScraper(username)
    for tw in scraper.get_items():
        d = tw.date.date()
        if d < from_d:
            break
        if d <= until_d:
            tweets.append({
                "id": tw.id,
                "date": tw.date.astimezone(tz.tzlocal()).strftime("%Y-%m-%d %H:%M:%S"),
                "content": tw.content,
                "url": tw.url,
            })
        if len(tweets) >= limit:
            break
    return tweets

# ============== Run searches =========================

search_tweets, err = try_search(query, max_results)

if search_tweets is None or len(search_tweets) == 0:
    print("\n⚠️  Search failed or returned nothing.")
    if err:
        print(f"   Error: {err}")
    # Make one more attempt: sometimes cookies were just generated; recreate scraper
    if os.environ.get("SNSCRAPE_TWITTER_COOKIES_FILE") and Path(os.environ["SNSCRAPE_TWITTER_COOKIES_FILE"]).exists():
        print("   Retrying once now that cookies are set…")
        search_tweets, err = try_search(query, max_results)

if search_tweets is None or len(search_tweets) == 0:
    print("   Common cause: X/Twitter blocks unauthenticated search.")
    print("   If auto-pickup failed, export your logged-in cookies and set:")
    print("     SNSCRAPE_TWITTER_COOKIES_FILE=~/.config/snscrape/twitter_cookies.txt")
else:
    print(f"✅ Found {len(search_tweets)} tweets for the search term")
    for i, row in enumerate(search_tweets[:5], start=1):
        print(f"{i:>2}. @{row['user']} • {row['date']}\n   {row['content']}\n")
    pd.DataFrame(search_tweets).to_csv("search_tweets.csv", index=False, encoding="utf-8")
    print("💾 Saved search results -> search_tweets.csv")

# --- User timeline (usually works even without cookies) ---
user_tweets = fetch_user_tweets(user_name, max_results, from_date, until_date)
if not user_tweets:
    print("No tweets found for this user in the given date range.")
else:
    print(f"✅ Found {len(user_tweets)} tweets from @{user_name}")
    for i, row in enumerate(user_tweets[:5], start=1):
        print(f"{i:>2}. {row['date']}\n   {row['content']}\n")
    pd.DataFrame(user_tweets).to_csv("user_tweets.csv", index=False, encoding="utf-8")
    print("💾 Saved user results -> user_tweets.csv")

print("\n🎉 Done")
