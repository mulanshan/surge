#!/usr/bin/env python3
"""Check representative AI requests against the distributed rule order."""

from pathlib import Path
import unittest
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]


def payload(path):
    return [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith(("#", "["))
    ]


def matches(rule, host):
    kind, _, value = rule.partition(",")
    value = value.split(",")[0]
    if kind == "DOMAIN":
        return host == value
    if kind == "DOMAIN-SUFFIX":
        return host == value or host.endswith("." + value)
    if kind == "DOMAIN-KEYWORD":
        return value in host
    return False


def template_policy(host):
    for line in payload(ROOT / "rule/Surge/generated/rule-section-managed.conf"):
        parts = line.split(",")
        if parts[0] not in {"RULE-SET", "DOMAIN-SET"}:
            if len(parts) > 2 and matches(line, host):
                return parts[2]
            continue
        remote_path = urlsplit(parts[1]).path
        marker = "/rule/Surge/"
        if marker not in remote_path:
            continue
        path = ROOT / "rule/Surge" / remote_path.split(marker, 1)[1]
        for rule in payload(path):
            if parts[0] == "DOMAIN-SET":
                rule = ("DOMAIN-SUFFIX," + rule[1:]) if rule.startswith(".") else "DOMAIN," + rule
            if matches(rule, host):
                return parts[2]
    return None


class AIRoutingTests(unittest.TestCase):
    def test_ai_requests_use_us_before_broad_vendor_or_china_rules(self):
        for host in (
            "www.google.com", "www.youtube.com",
            "api.anthropic.com", "claude.ai", "claude.com", "files.claudeusercontent.com",
            "chatgpt.com", "api.openai.com", "cdn.oaistatic.com", "files.oaiusercontent.com",
            "copilot.microsoft.com", "api.githubcopilot.com", "copilot-proxy.githubusercontent.com",
            "gemini.google.com", "generativelanguage.googleapis.com", "notebooklm-pa.googleapis.com",
            "cloudaicompanion.googleapis.com", "jetski-webchannel.googleapis.com",
            "antigravity.google", "antigravity.google.com", "businessaicode.googleapis.com",
            "flow-content.google", "g.ai", "turns.goog", "x.usercontent.goog",
            "cursor.com", "api.openrouter.ai", "api.groq.com",
            "manus.im", "midjourney.com", "api.elevenlabs.io", "chat.qwen.ai",
            "kimi.ai", "www.coze.com", "z.ai", "minimax.io", "chat.com", "claude.site",
            "anthropic.team", "claudeacademy.com", "claudestudio.com",
            "grok.com", "api.x.ai",
        ):
            with self.subTest(host=host):
                self.assertEqual(template_policy(host), "us")

    def test_social_and_meta_ai_share_the_hk_social_exit(self):
        # One Meta account (Facebook / Instagram / Threads / WhatsApp, Muse /
        # Meta AI and the auth / accountscenter endpoints) must leave through a
        # single exit, and that exit is the HK-default social group.
        ai_rules = payload(ROOT / "rule/Surge/ai.list")
        for host in (
            "muse.ai", "api.muse.ai", "www.meta.ai", "vm.metaaivm.com", "x.metaaiusercontent.com",
            "auth.meta.com", "accountscenter.meta.com",
            "www.facebook.com", "accountscenter.facebook.com", "www.instagram.com", "x.com", "twitter.com",
            "www.threads.net", "web.whatsapp.com", "www.reddit.com", "discord.com", "cdn.discordapp.com",
        ):
            with self.subTest(host=host):
                self.assertFalse(any(matches(rule, host) for rule in ai_rules))
                self.assertEqual(template_policy(host), "HK")

    def test_domestic_ai_services_are_not_routed_as_foreign_ai(self):
        rules = payload(ROOT / "rule/Surge/ai.list")
        for host in (
            "www.kimi.com", "www.moonshot.cn", "www.doubao.com", "www.coze.cn", "open.bigmodel.cn",
            "chatglm.cn", "www.qianwen.com", "www.tongyi.com", "dashscope.aliyuncs.com", "www.minimaxi.com",
            "hailuoai.com", "metaso.cn", "yiyan.baidu.com", "yuanbao.tencent.com", "hunyuan.tencent.com",
            "www.trae.cn", "klingai.com",
        ):
            with self.subTest(host=host):
                self.assertFalse(any(matches(rule, host) for rule in rules))
                self.assertNotEqual(template_policy(host), "us")

    def test_tiktok_is_split_from_social_and_uses_us(self):
        tiktok_rules = payload(ROOT / "rule/Surge/tiktok.list")
        social_rules = payload(ROOT / "rule/Surge/social.list")
        for host in ("www.tiktok.com", "api16-normal-useast5.tiktokv.us", "p16-sign.tiktokcdn-us.com", "p16-tiktokcdn-com.akamaized.net", "p16-sign-sg.ibyteimg.com"):
            with self.subTest(host=host):
                self.assertTrue(any(matches(rule, host) for rule in tiktok_rules))
                self.assertFalse(any(matches(rule, host) for rule in social_rules))
                self.assertEqual(template_policy(host), "us")
        self.assertIn("USER-AGENT,TikTok*", tiktok_rules)
        self.assertNotIn("USER-AGENT,TikTok*", social_rules)

    def test_large_downloads_avoid_the_metered_hk_relay(self):
        rules = payload(ROOT / "rule/Surge/download.list")
        self.assertTrue(rules)
        for rule in rules:
            with self.subTest(rule=rule):
                self.assertTrue(rule.startswith(("DOMAIN,", "DOMAIN-SUFFIX,")))
        for host in (
            "objects.githubusercontent.com", "release-assets.githubusercontent.com", "raw.githubusercontent.com",
            "codeload.github.com", "dl.gvt1.com", "redirector.gvt1.com", "beacons.gvt2.com",
            "www.speedtest.net", "speed.cloudflare.com",
            "dl.nssurge.com", "sgupd.com", "autoupdate.termius.com", "api.input.im", "cdn.flowmusic.app",
        ):
            with self.subTest(host=host):
                self.assertEqual(template_policy(host), "自动")
        # Hugging Face model CDNs already leave through the unmetered AI exit.
        for host in ("huggingface.co", "cdn-lfs.huggingface.co", "cdn-lfs-us-1.hf.co", "cas-bridge.xethub.hf.co"):
            with self.subTest(host=host):
                self.assertFalse(any(matches(rule, host) for rule in rules))
                self.assertEqual(template_policy(host), "us")
        # Interactive GitHub pages / API stay on the low-latency HK fallback.
        for host in ("github.com", "api.github.com", "avatars.githubusercontent.com", "gist.github.com"):
            with self.subTest(host=host):
                self.assertFalse(any(matches(rule, host) for rule in rules))
                self.assertEqual(template_policy(host), "Proxy")

    def test_expanded_ai_list_does_not_claim_whole_vendors_or_ai_tld(self):
        rules = payload(ROOT / "rule/Surge/ai.list")
        for host in (
            "google.com", "mail.google.com", "microsoft.com", "login.microsoftonline.com",
            "github.com", "ordinary.ai", "notmuse.ai",
            "deepseek.com", "api.deepseek.com", "chat.deepseek.com", "deepseeksvc.com",
        ):
            with self.subTest(host=host):
                self.assertFalse(any(matches(rule, host) for rule in rules))
        for host in ("deepseek.com", "api.deepseek.com", "chat.deepseek.com", "deepseeksvc.com"):
            with self.subTest(host=host):
                self.assertIsNone(template_policy(host))

    def test_social_list_uses_exact_suffixes_without_keyword_rules(self):
        rules = payload(ROOT / "rule/Surge/social.list")
        self.assertTrue(rules)
        for rule in rules:
            with self.subTest(rule=rule):
                self.assertTrue(rule.startswith(("DOMAIN,", "DOMAIN-SUFFIX,")))
        tiktok_rules = payload(ROOT / "rule/Surge/tiktok.list")
        for rule in tiktok_rules:
            with self.subTest(rule=rule):
                self.assertTrue(rule.startswith(("DOMAIN,", "DOMAIN-SUFFIX,")) or rule in {"DOMAIN-KEYWORD,-tiktokcdn-com", "USER-AGENT,TikTok*"})

    def test_oyunfor_paytr_and_3ds_route_direct_v4_without_shopping_list(self):
        self.assertFalse((ROOT / "rule/Surge/shopping.list").exists())
        for host in (
            "www.oyunfor.com",
            "node2.oyunfor.com",
            "www.paytr.com",
            "acs.bkm.com.tr",
            "3dsecure.isbank.com.tr",
            "centinelapi.cardinalcommerce.com",
            "secure.visa.com",
            "verifiedbyvisa.com",
            "acs.arcot.com",
            "acs.modirum.com",
            "www.mastercard.com",
            "acs.mastercard.us",
        ):
            with self.subTest(host=host):
                self.assertEqual(template_policy(host), "DIRECT-V4")

    def test_web_video_list_routes_sites_and_media_cdns_to_us(self):
        rules = payload(ROOT / "rule/Surge/web-video.list")
        self.assertTrue(rules)
        for rule in rules:
            with self.subTest(rule=rule):
                self.assertTrue(rule.startswith(("DOMAIN,", "DOMAIN-SUFFIX,")) or rule in {"DOMAIN-KEYWORD,-tiktokcdn-com", "USER-AGENT,TikTok*"})
        for host in (
            "www.pornhub.com",
            "ev.phncdn.com",
            "di.phprcdn.com",
            "madou.club",
            "www.xvideos.com",
            "www.twitch.tv",
            "usher.ttvnw.net",
            "player.vimeo.com",
        ):
            with self.subTest(host=host):
                self.assertEqual(template_policy(host), "us")

    def test_hbo_asia_and_bahamut_sanitization_routing(self):
        for host in (
            "www.max.com",
            "play.hbomax.com",
            "www.hbogoasia.com",
            "api.hbogoasia.hk",
            "hbolb.onwardsmg.com",
            "hbounify-prod.evergent.com",
            "cdn.warnermediacdn.com",
        ):
            with self.subTest(host=host):
                self.assertEqual(template_policy(host), "流媒体")
        for host in (
            "ani.gamer.com.tw",
            "bahamut.akamaized.net",
            "gamer-cds.cdn.hinet.net",
            "gamer2-cds.cdn.hinet.net",
        ):
            with self.subTest(host=host):
                self.assertEqual(template_policy(host), "流媒体")
        for host in ("www.kktv.com.tw", "www.litv.tv"):
            with self.subTest(host=host):
                self.assertEqual(template_policy(host), "台区")
        for host in ("www.douban.com", "movie.douban.com"):
            with self.subTest(host=host):
                self.assertEqual(template_policy(host), "DIRECT")
        for host in (
            "www.themoviedb.org", "api.themoviedb.org", "image.tmdb.org",
            "webservice.fanart.tv", "private.omdbapi.com", "api.mdblist.com", "musicbrainz.org",
            "api.theintrodb.org", "mb3admin.com",
        ):
            with self.subTest(host=host):
                self.assertEqual(template_policy(host), "自动")
        self.assertNotEqual(template_policy("ocsp.digicert.com"), "台区")
        self.assertNotEqual(template_policy("ocsp.digicert.com"), "流媒体")
        self.assertNotEqual(template_policy("ocsp.identrust.com"), "us")

    def test_merged_us_priority_bulk_and_taiwan_routing(self):
        # us-priority.list must not shadow the AI route for Cloudflare Insights.
        us_priority = payload(ROOT / "rule/Surge/us-priority.list")
        self.assertFalse(any(matches(rule, "static.cloudflareinsights.com") for rule in us_priority))
        self.assertEqual(template_policy("static.cloudflareinsights.com"), "us")
        for host in (
            "challenges.cloudflare.com", "js.hcaptcha.com", "b.stripecdn.com", "m.stripe.network",
            "linux.do", "www.v2ex.com",
        ):
            with self.subTest(host=host):
                self.assertEqual(template_policy(host), "自动")
        # bulk-download.list keeps every entry of the four lists it replaces.
        bulk = set(payload(ROOT / "rule/Surge/bulk-download.list"))
        for legacy in ("tmdb.list", "docker-oci.list", "dev-mirrors.list", "download.list"):
            with self.subTest(legacy=legacy):
                self.assertTrue(set(payload(ROOT / "rule/Surge" / legacy)) <= bulk)
        for host in ("registry-1.docker.io", "ghcr.io", "pypi.org", "deb.debian.org"):
            with self.subTest(host=host):
                self.assertEqual(template_policy(host), "自动")
        # Public BT indexers, Western/metadata scrapers, and news crawlers leave through Taiwan exit (isolated from DMIT).
        for host in (
            "nyaa.si", "sukebei.nyaa.si", "nyaa.land", "1337x.to", "torrentgalaxy.one",
            "yts.lt", "yts.pw", "eztv.re", "www.tokyotosho.info", "www.1lou.me",
            "re0.me", "hdhive.online", "hdhive.com", "user.mvdc.top",
            "www.1pondo.tv", "api.theporndb.net", "r18.dev", "www.caribbeancom.com",
            "www.zaobao.com", "www.zaobao.com.sg", "mktnews.net",
        ):
            with self.subTest(host=host):
                self.assertEqual(template_policy(host), "台区")
        # TVB Anywhere stays Hong Kong-locked instead of following 流媒体 switching.
        self.assertEqual(template_policy("www.tvbanywhere.com"), "港区")

    def test_cookie_sync_hosts_use_shared_exits(self):
        # Cookie-bearing hosts must leave through the same exit as the
        # mulanshan server containers via shared ATV Surge (social group, HK).
        for host in ("x.com", "pbs.twimg.com", "video.twimg.com", "t.co", "www.instagram.com", "ig.me", "scontent.cdninstagram.com"):
            with self.subTest(host=host):
                self.assertEqual(template_policy(host), "HK")
        # The cookieless douban image CDN stays DIRECT on both gateways.
        douban_rules = payload(ROOT / "rule/Surge/douban.list")
        self.assertFalse(any(matches(rule, "img1.doubanio.com") for rule in douban_rules))
        self.assertEqual(template_policy("img1.doubanio.com"), "DIRECT")


if __name__ == "__main__":
    unittest.main()
