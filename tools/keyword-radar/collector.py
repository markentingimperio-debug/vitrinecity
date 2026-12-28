"""Read-only keyword evidence collector. Live mode is opt-in; no paid providers."""
import argparse
import datetime as dt
import json
import os
import re
import stat
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SOURCES = ("gsc", "ads", "youtube", "bing")
MAX_TERMS = 20
MAX_RESPONSE = 8_000_000


def required(env, key):
    value = env.get(key, "").strip()
    if not value:
        raise ValueError("missing configuration: " + key)
    return value


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def http_json(url, payload=None, headers=None, form=False):
    request = urllib.request.Request(
        url, data=None if payload is None else (urllib.parse.urlencode(payload).encode() if form else json.dumps(payload).encode()),
        headers={"Accept": "application/json", "Content-Type": "application/x-www-form-urlencoded" if form else "application/json",
                 **(headers or {})}, method="GET" if payload is None else "POST")
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=25) as response:
            raw = response.read(MAX_RESPONSE + 1)
            if len(raw) > MAX_RESPONSE:
                raise ValueError("response exceeds safety limit")
            return json.loads(raw)
    except urllib.error.HTTPError as exc:
        raise RuntimeError("HTTP " + str(exc.code)) from None
    except (urllib.error.URLError, TimeoutError):
        raise RuntimeError("network unavailable or timed out") from None


def oauth_token(env, prefix, request):
    # Access tokens may be issued by an external credential manager. Refresh is optional.
    if env.get(prefix + "_ACCESS_TOKEN"):
        return required(env, prefix + "_ACCESS_TOKEN")
    client = required(env, prefix + "_OAUTH_CLIENT_ID")
    secret = required(env, prefix + "_OAUTH_CLIENT_SECRET")
    refresh = required(env, prefix + "_REFRESH_TOKEN")
    response = request("https://oauth2.googleapis.com/token",
                       {"client_id": client, "client_secret": secret,
                        "refresh_token": refresh, "grant_type": "refresh_token"}, form=True)
    return required({"TOKEN": response.get("access_token", "")}, "TOKEN")


def number(value):
    if isinstance(value, bool) or value is None:
        return None
    try:
        n = float(value)
        return n if 0 <= n < float("inf") else None
    except (ValueError, TypeError):
        return None


def observation(keyword, source, metric_type, metric, market, language, start, end, today, **extra):
    keyword = " ".join(str(keyword).split()).lower()
    metric = number(metric)
    if not keyword or len(keyword) > 180 or metric is None:
        return None
    return dict(keyword=keyword, source=source, metric_type=metric_type,
                metric=metric, market=market, language=language,
                period_start=start, period_end=end, date=today, **extra)


def collect_gsc(env, market, today, request):
    site = required(env, "RADAR_GSC_SITE")
    if not (site.startswith("sc-domain:") or site.startswith("https://")):
        raise ValueError("invalid Search Console property")
    token = oauth_token(env, "RADAR_GSC", request)
    end = dt.date.fromisoformat(today) - dt.timedelta(days=3)
    start = end - dt.timedelta(days=27)
    # Country filter is omitted only for GLOBAL; GSC has no query-language dimension.
    body = {"startDate": start.isoformat(), "endDate": end.isoformat(),
            "dimensions": ["query"], "type": "web", "dataState": "final", "rowLimit": 2500}
    countries = {"BR": "bra", "PT": "prt", "US": "usa"}
    if market != "GLOBAL":
        body["dimensionFilterGroups"] = [{"filters": [
            {"dimension": "country", "operator": "equals", "expression": countries[market]}]}]
    url = "https://www.googleapis.com/webmasters/v3/sites/" + urllib.parse.quote(site, safe="") + "/searchAnalytics/query"
    data = request(url, body, {"Authorization": "Bearer " + token})
    rows = []
    for item in data.get("rows", []):
        keys = item.get("keys", [])
        if not keys:
            continue
        for metric_type in ("impressions", "clicks"):
            rows.append(observation(keys[0], "Google Search Console", metric_type,
                        item.get(metric_type), market, "und", start.isoformat(), end.isoformat(), today,
                        evidence_kind="owned_site_metric", position=number(item.get("position")),
                        completeness="top_rows_only"))
    return [x for x in rows if x is not None]


def collect_ads(env, terms, market, language, today, request):
    customer = required(env, "RADAR_ADS_CUSTOMER_ID").replace("-", "")
    token = oauth_token(env, "RADAR_ADS", request)
    version = required(env, "RADAR_ADS_API_VERSION")
    if not re.fullmatch(r"\d{10}", customer) or not re.fullmatch(r"v\d{2}", version):
        raise ValueError("invalid Google Ads customer or API version")
    geo = {"BR": "2076", "PT": "2620", "US": "2840"}
    lang = {"pt": "1014", "en": "1000", "es": "1003"}
    headers = {"Authorization": "Bearer " + token}
    if env.get("RADAR_ADS_LOGIN_CUSTOMER_ID"):
        login = env["RADAR_ADS_LOGIN_CUSTOMER_ID"].replace("-", "")
        if not re.fullmatch(r"\d{10}", login):
            raise ValueError("invalid manager customer ID")
        headers["login-customer-id"] = login
    body = {"keywords": terms, "language": "languageConstants/" + lang[language],
            "keywordPlanNetwork": "GOOGLE_SEARCH"}
    if market != "GLOBAL":
        body["geoTargetConstants"] = ["geoTargetConstants/" + geo[market]]
    data = request("https://googleads.googleapis.com/" + version + "/customers/" + customer +
                   ":generateKeywordHistoricalMetrics", body, headers)
    rows = []
    for item in data.get("results", []):
        metrics = item.get("keywordMetrics", {})
        row = observation(item.get("text", ""), "Google Ads", "searches_per_month",
                          metrics.get("avgMonthlySearches"), market, language, None, None, today,
                          evidence_kind="provider_estimate", period_label="provider historical average",
                          paid_competition=number(metrics.get("competitionIndex")),
                          close_variants=item.get("closeVariants", []),
                          monthly_search_volumes=metrics.get("monthlySearchVolumes", []))
        if row is not None:
            rows.append(row)
    return rows


def collect_youtube(env, terms, market, language, today, request):
    key = required(env, "RADAR_YOUTUBE_API_KEY")
    rows = []
    for term in terms:
        params = {"part": "snippet", "type": "video", "q": term, "maxResults": 25,
                  "relevanceLanguage": language, "key": key}
        if market != "GLOBAL":
            params["regionCode"] = market
        data = request("https://www.googleapis.com/youtube/v3/search?" + urllib.parse.urlencode(params))
        total = data.get("pageInfo", {}).get("totalResults")
        rows.append(observation(term, "YouTube", "matching_video_results_estimate", total,
                    market, language, None, None, today, evidence_kind="supply_proxy",
                    note="Approximate matching results, NOT searches or audience demand"))
    return [x for x in rows if x is not None]


def collect_bing(env, today, request):
    # Webmaster traffic is for an owned site, not search volume or a country report.
    site = required(env, "RADAR_BING_SITE")
    parsed = urllib.parse.urlsplit(site)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username or
            parsed.password or parsed.query or parsed.fragment):
        raise ValueError("invalid Bing property URL")
    params = {"siteUrl": site}
    headers = {}
    if env.get("RADAR_BING_ACCESS_TOKEN"):
        headers["Authorization"] = "Bearer " + required(env, "RADAR_BING_ACCESS_TOKEN")
        host = "www.bing.com"
    else:
        # Explicit fallback to the documented key authentication; never rotate keys.
        params["apikey"] = required(env, "RADAR_BING_API_KEY")
        host = "ssl.bing.com"
    data = request("https://" + host + "/webmaster/api.svc/json/GetQueryStats?" +
                   urllib.parse.urlencode(params), headers=headers)
    if not isinstance(data, dict) or not isinstance(data.get("d"), list):
        raise ValueError("unexpected Bing response")
    rows = []
    for item in data["d"][:2500]:
        if not isinstance(item, dict) or not isinstance(item.get("Query"), str):
            continue
        # The provider exposes a date but does not document the aggregation window.
        raw_date = item.get("Date")
        match = re.fullmatch(r"/Date\((-?\d{1,13})([+-]\d{4})?\)/", raw_date or "") if isinstance(raw_date, str) else None
        provider_date = None
        if match:
            try:
                provider_date = dt.datetime.fromtimestamp(int(match.group(1)) / 1000, dt.timezone.utc).date().isoformat()
            except (ValueError, OverflowError, OSError):
                pass
        for metric_type, field in (("impressions", "Impressions"), ("clicks", "Clicks")):
            row = observation(item["Query"], "Bing Webmaster", metric_type,
                              item.get(field), "GLOBAL", "und", None, None, today,
                              evidence_kind="owned_site_metric", provider_date=provider_date,
                              period_label="provider reporting date; aggregation window unspecified",
                              position=number(item.get("AvgImpressionPosition")),
                              completeness="top_rows_only")
            if row is not None:
                rows.append(row)
    return rows


def collect(sources, terms, market="BR", language="pt", live=False, env=None, request=http_json, today=None):
    env = os.environ if env is None else env
    today = today or dt.datetime.now(dt.timezone.utc).date().isoformat()
    terms = list(dict.fromkeys(" ".join(str(t).split()) for t in terms if str(t).strip()))
    if len(terms) > MAX_TERMS or any(len(t) > 180 for t in terms):
        raise ValueError("max 20 terms, 180 characters per term")
    if market not in ("BR", "PT", "US", "GLOBAL") or language not in ("pt", "en", "es"):
        raise ValueError("unsupported market/language")
    rows, status = [], []
    for source in dict.fromkeys(sources):
        if source not in SOURCES:
            raise ValueError("unsupported source")
        if not live:
            status.append({"source": source, "status": "dry_run"})
            continue
        if env.get("RADAR_ALLOW_LIVE") != "YES":
            status.append({"source": source, "status": "disabled"})
            continue
        try:
            if source in ("ads", "youtube") and not terms:
                raise ValueError("missing seed terms")
            if source == "bing" and market != "GLOBAL":
                status.append({"source": source, "status": "blocked", "reason": "Bing Webmaster requires GLOBAL market"})
                continue
            found = (collect_gsc(env, market, today, request) if source == "gsc" else
                     collect_ads(env, terms, market, language, today, request) if source == "ads" else
                     collect_youtube(env, terms, market, language, today, request) if source == "youtube" else
                     collect_bing(env, today, request))
            rows.extend(found)
            status.append({"source": source, "status": "ok", "observations": len(found)})
        except ValueError as exc:
            # Only our allowlisted configuration errors are safe to disclose; never relay API bodies.
            reason = str(exc) if str(exc).startswith("missing configuration: RADAR_") else "invalid configuration or response"
            status.append({"source": source, "status": "blocked", "reason": reason})
        except Exception:
            status.append({"source": source, "status": "failed", "reason": "request or parsing failed"})
    return {"schema_version": 2, "date": today, "market": market, "language": language,
            "mode": "live" if live else "dry_run", "sources": status, "observations": rows}


def write_private(data):
    # Fixed, private output directory. No CLI-supplied paths or filenames.
    directory = Path.home() / ".keyword-radar"
    directory.mkdir(mode=0o700, exist_ok=True)
    info = directory.lstat()
    if not stat.S_ISDIR(info.st_mode):
        raise ValueError("private Radar directory must not be a symlink")
    if os.name == "posix" and (info.st_uid != os.getuid() or info.st_mode & 0o077):
        raise ValueError("private Radar directory must be owned by you and mode 0700")
    path = directory / ("radar-live.json" if data.get("mode") == "live" else "radar-dry-run.json")
    fd, temp = tempfile.mkstemp(dir=directory, prefix=".radar-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            json.dump(data, out, ensure_ascii=False, indent=2)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)
    return path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", choices=SOURCES, action="append", required=True)
    p.add_argument("--term", action="append", default=[])
    p.add_argument("--market", choices=["BR", "PT", "US", "GLOBAL"], default="BR")
    p.add_argument("--language", choices=["pt", "en", "es"], default="pt")
    p.add_argument("--live", action="store_true")
    args = p.parse_args()
    result = collect(args.source, args.term, args.market, args.language, args.live)
    try:
        write_private(result)
    except (OSError, ValueError):
        p.exit(1, "Cannot write to the fixed private Radar directory.\n")
    print(json.dumps({"mode": result["mode"], "sources": result["sources"]}, ensure_ascii=False))
    return 1 if args.live and any(s["status"] != "ok" for s in result["sources"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
