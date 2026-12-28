import unittest
from collector import collect, number, write_private, main
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
from unittest.mock import patch


class CollectorTests(unittest.TestCase):
    def test_dry_run_has_no_network(self):
        def fail(*args):
            self.fail("network called")
        self.assertEqual(collect(["gsc", "ads", "youtube", "bing"], ["adubo"], request=fail)["observations"], [])

    def test_live_requires_explicit_guard(self):
        self.assertEqual(collect(["gsc"], [], live=True, env={})["sources"][0]["status"], "disabled")

    def test_missing_credentials(self):
        self.assertEqual(collect(["gsc"], [], live=True, env={"RADAR_ALLOW_LIVE":"YES"})["sources"][0]["status"], "blocked")

    def test_gsc_market_period(self):
        def mock(url, body, headers):
            self.assertIn("searchAnalytics/query", url)
            self.assertEqual(body["dimensionFilterGroups"][0]["filters"][0]["expression"], "bra")
            self.assertEqual(body["startDate"], "2026-11-28")
            self.assertEqual(body["endDate"], "2026-12-25")
            return {"rows":[{"keys":["adubo"], "impressions":100,"clicks":5,"position":8}]}
        r = collect(["gsc"], [], live=True, env={"RADAR_ALLOW_LIVE":"YES","RADAR_GSC_SITE":"sc-domain:example.org","RADAR_GSC_ACCESS_TOKEN":"test"}, today="2026-12-28", request=mock)
        self.assertEqual(len(r["observations"]),2)
        self.assertEqual(r["observations"][0]["language"],"und")
        self.assertEqual(r["observations"][0]["metric_type"],"impressions")

    def test_ads_estimate_and_no_mutation(self):
        def mock(url, body, headers):
            self.assertTrue(url.endswith(":generateKeywordHistoricalMetrics"))
            self.assertEqual(body["geoTargetConstants"],["geoTargetConstants/2076"])
            return {"results":[{"text":"adubo","keywordMetrics":{"avgMonthlySearches":"120","competitionIndex":60}},{"text":"missing","keywordMetrics":{}}]}
        env={"RADAR_ALLOW_LIVE":"YES","RADAR_ADS_CUSTOMER_ID":"1234567890","RADAR_ADS_ACCESS_TOKEN":"test","RADAR_ADS_API_VERSION":"v26"}
        rows=collect(["ads"],["adubo"],live=True,env=env,request=mock)["observations"]
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["evidence_kind"],"provider_estimate")
        self.assertEqual(rows[0]["metric"],120)
        self.assertNotIn("competition",rows[0])

    def test_oauth_refresh(self):
        calls=[]
        def mock(url, body=None, headers=None, form=False):
            calls.append(url)
            if form:
                self.assertEqual(url,"https://oauth2.googleapis.com/token")
                self.assertEqual(body["grant_type"],"refresh_token")
                return {"access_token":"temporary"}
            self.assertEqual(headers["Authorization"],"Bearer temporary")
            return {"rows":[]}
        env={"RADAR_ALLOW_LIVE":"YES","RADAR_GSC_SITE":"sc-domain:example.org",
             "RADAR_GSC_OAUTH_CLIENT_ID":"id","RADAR_GSC_OAUTH_CLIENT_SECRET":"test",
             "RADAR_GSC_REFRESH_TOKEN":"test"}
        r=collect(["gsc"],[],live=True,env=env,request=mock)
        self.assertEqual(r["sources"][0]["status"],"ok")
        self.assertEqual(len(calls),2)

    def test_youtube_never_volume(self):
        r=collect(["youtube"],["adubo"],live=True,env={"RADAR_ALLOW_LIVE":"YES","RADAR_YOUTUBE_API_KEY":"test"},request=lambda url:{"pageInfo":{"totalResults":42}})
        self.assertEqual(r["observations"][0]["evidence_kind"],"supply_proxy")
        self.assertEqual(r["observations"][0]["metric_type"],"matching_video_results_estimate")

    def test_bing_owned_site_global_and_read_only(self):
        from urllib.parse import urlsplit, parse_qs
        def mock(url, headers):
            parts = urlsplit(url)
            self.assertEqual(parts.hostname, "www.bing.com")
            self.assertEqual(parts.path, "/webmaster/api.svc/json/GetQueryStats")
            self.assertEqual(parse_qs(parts.query), {"siteUrl": ["https://example.org/"]})
            self.assertEqual(headers, {"Authorization": "Bearer test"})
            return {"d":[{"Query":"terra adubada","Date":"/Date(1316156400000-0700)/",
                          "Clicks":0,"Impressions":100,"AvgImpressionPosition":17},
                         {"Query":"sem dados"}]}
        env={"RADAR_ALLOW_LIVE":"YES","RADAR_BING_SITE":"https://example.org/",
             "RADAR_BING_ACCESS_TOKEN":"test"}
        r=collect(["bing"],[],market="GLOBAL",live=True,env=env,request=mock)
        self.assertEqual(r["sources"][0]["status"],"ok")
        self.assertEqual(len(r["observations"]),2)
        for row in r["observations"]:
            self.assertEqual(row["source"],"Bing Webmaster")
            self.assertEqual(row["market"],"GLOBAL")
            self.assertEqual(row["language"],"und")
            self.assertEqual(row["evidence_kind"],"owned_site_metric")
            self.assertEqual(row["provider_date"],"2011-09-16")
            self.assertIsNone(row["period_end"])
        self.assertEqual(r["observations"][1]["metric"],0)

    def test_bing_key_fallback_and_invalid_response(self):
        def mock(url, headers):
            self.assertIn("https://ssl.bing.com/webmaster/api.svc/json/GetQueryStats?",url)
            self.assertIn("apikey=test-key",url)
            self.assertEqual(headers,{})
            return {"error":"test-key"}
        r=collect(["bing"],[],market="GLOBAL",live=True,
                  env={"RADAR_ALLOW_LIVE":"YES","RADAR_BING_SITE":"https://example.org/","RADAR_BING_API_KEY":"test-key"},request=mock)
        self.assertEqual(r["sources"][0]["status"],"blocked")
        self.assertNotIn("test-key",json.dumps(r))

    def test_bing_rejects_country_filter(self):
        def fail(*args, **kwargs):
            self.fail("network should not be called")
        r=collect(["bing"],[],market="BR",live=True,env={"RADAR_ALLOW_LIVE":"YES"},request=fail)
        self.assertEqual(r["sources"][0]["status"],"blocked")
        self.assertIn("GLOBAL",r["sources"][0]["reason"])

    def test_failure_does_not_leak_secret(self):
        def mock(*args):
            raise RuntimeError("secret-token")
        r=collect(["youtube"],["adubo"],live=True,env={"RADAR_ALLOW_LIVE":"YES","RADAR_YOUTUBE_API_KEY":"test"},request=mock)
        self.assertNotIn("secret-token",json.dumps(r))
        self.assertEqual(r["sources"][0]["status"],"failed")

    def test_term_limit(self):
        with self.assertRaises(ValueError):
            collect(["youtube"],list(map(str,range(21))))

    def test_zero_is_valid_missing_is_not(self):
        self.assertEqual(number(0),0)
        self.assertIsNone(number(None))
        self.assertIsNone(number(float("nan")))

    def test_private_output(self):
        with TemporaryDirectory() as d, patch("collector.Path.home", return_value=Path(d)):
            live = {"mode": "live", "observations": []}
            path = write_private(live)
            self.assertEqual(path, Path(d)/".keyword-radar"/"radar-live.json")
            self.assertEqual(json.loads(path.read_text()), live)
            dry = write_private({"mode": "dry_run"})
            self.assertEqual(dry.name, "radar-dry-run.json")
            self.assertEqual(json.loads(path.read_text()), live)
            if os.name == "posix":
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)
                self.assertEqual(path.parent.stat().st_mode & 0o777, 0o700)

    def test_cli_rejects_arbitrary_output_path(self):
        with TemporaryDirectory() as d, patch("collector.Path.home", return_value=Path(d)):
            outside = Path(d)/"outside.json"
            with patch("sys.argv", ["collector", "--source", "gsc", "--output", str(outside)]):
                with self.assertRaises(SystemExit) as error:
                    main()
            self.assertEqual(error.exception.code, 2)
            self.assertFalse(outside.exists())

    @unittest.skipUnless(os.name == "posix", "POSIX permissions and symlinks")
    def test_rejects_symlink_directory(self):
        with TemporaryDirectory() as d, patch("collector.Path.home", return_value=Path(d)):
            target = Path(d)/"outside"
            target.mkdir(mode=0o700)
            (Path(d)/".keyword-radar").symlink_to(target, target_is_directory=True)
            with self.assertRaises(ValueError):
                write_private({"mode": "live"})
            self.assertEqual(list(target.iterdir()), [])

    @unittest.skipUnless(os.name == "posix", "POSIX permissions")
    def test_rejects_public_directory(self):
        with TemporaryDirectory() as d, patch("collector.Path.home", return_value=Path(d)):
            directory = Path(d)/".keyword-radar"
            directory.mkdir(mode=0o755)
            directory.chmod(0o755)
            with self.assertRaises(ValueError):
                write_private({"mode": "live"})
            self.assertEqual(list(directory.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
