# Changelog

Release and rollout records for this repository. Runtime audit documents under
`docs/` are frozen point-in-time snapshots; ongoing change history lives here.

## 2026-12-29

Bahamut Anime Crazy (`bahamut.list`) routed to `流媒体` (defaults to `港区`: `Video → HK` to save Taiwan GCP quota, one-tap switchable to `台区` for Taiwan-only titles):

- `rule/Surge/sources/managed-rules.yaml` & `generated/bahamut.list`: switched `suggested_policy` to `流媒体` and included legacy HiNet media CDN hosts (`gamer-cds.cdn.hinet.net`, `gamer2-cds.cdn.hinet.net`) so no Bahamut traffic leaks back to `台区`.
- `generated/stream-tw.list`: excluded the 7 Bahamut entries (`ani.gamer.com.tw`, `api.gamer.com.tw`, `bahamut.com.tw`, `viblast.com`, `gamer-cds.cdn.hinet.net`, `gamer2-cds.cdn.hinet.net`, `USER-AGENT,Anime*`) so `stream-tw.list` stays strictly Taiwan-only.
- `generated/rule-section-managed.conf`, `scripts/test_ai_routing.py`, and `scripts/test_rule_hardening.py`: aligned template routing and regression tests.

Crawler egress isolation from `DMIT-HK` / `DMIT-US` onto Taiwan exit (`台区`: `HiNet家宽 → 台北`):

- `rule/Surge/tw-sites.list`: added leaked scraper/metadata/news hosts (`re0.me`, `hdhive.online`, `hdhive.com`, `mvdc.top`, `zaobao.com`, `zaobao.com.sg`, `mktnews.net`) and relocated the 11 Western scraper sources (`theporndb.net`, `r18.dev`, `metadataapi.net`, `1pondo.tv`, `10musume.com`, `caribbeancom.com`, `caribbeancompr.com`, `heydouga.com`, `heyzo.com`, `pacopacomama.com`, `tokyo-hot.com`) here from `us-priority.list`.
- `rule/Surge/us-priority.list`: kept strictly to Cloudflare/hCaptcha challenges, Stripe widget CDNs, and forums sharing one exit.
- `scripts/test_ai_routing.py`, `README.md`, and `generated/rule-section-managed.conf`: aligned tests and documentation.

## 2026-12-28

Ruleset consolidation for the simplified 100% self-hosted profile (policy groups trimmed to 10 visible; `视频` merged into `自动`):

- Added `rule/Surge/us-priority.list` (`自动`): merges `us-sites.list` and the non-BT Western scraper entries of `scrape-west.list`, adds measured `FINAL` leaks `hcaptcha.com`, `stripecdn.com`, `stripe.network`, and drops `static.cloudflareinsights.com` so it no longer shadows `generated/openai.list` (AI).
- Added `rule/Surge/bulk-download.list` (`自动`): lossless merge of `tmdb.list`, `docker-oci.list`, `dev-mirrors.list`, `download.list` (asserted as a superset in `scripts/test_ai_routing.py`).
- `rule/Surge/tw-sites.list`: moved the 8 public BT index sites (Nyaa / 1337x / TorrentGalaxy / YTS / EZTV / TokyoTosho) here from the profile's inline `中转` rules and added Apple TV gateway leak `1lou.me`; placement must stay after PrivateTracker.
- `managed-rules.yaml` / `generated/stream-hk.list`: added `DOMAIN-KEYWORD,tvbanywhere` so TVB Anywhere stays on `港区` instead of following `流媒体` switching.
- `generated/rule-section-managed.conf`: references the merged lists; TMDB now follows `自动` (same as the live profile), with routing tests updated.
- Legacy `us-sites.list`, `scrape-west.list`, `tmdb.list`, `docker-oci.list`, `dev-mirrors.list`, `download.list` are kept for one transition week, then removed.

## 2026-12-26

Multi-device Surge `6.13.1` / `6.1.x` live traffic & log audit rule refinements:

- `rule/Surge/download.list`: added high-volume app updaters, sync, and streaming hosts (`nssurge.com`, `sgupd.com`, `termius.com`, `input.im`, `flowmusic.app`) to offload them from the metered `HK` relay onto `自动` (`us` first).
- `rule/Surge/dev-mirrors.list`: widened `files.pythonhosted.org` to `pythonhosted.org` so apex/non-`files` requests no longer fall through to `FINAL` (`GEOIP,CN` lookup + `HK`).
- `rule/Surge/tiktok.list`: added `ibyteimg.com` to prevent international TikTok image CDN traffic from splitting onto `HK`.
- `rule/Surge/tmdb.list`: added `theintrodb.org` and `mb3admin.com` for Apple TV / Infuse / Emby metadata consistency without `FINAL` DNS fallthrough.
- `rule/Surge/direct.list`: added verified domestic Alibaba Cloud CDN `greennet-inc.com` (bypassing full-ruleset scan down to `GEOIP,CN`).
- `rule/Surge/adblock.domainset`: expanded to 171 entries with live-observed ad/tracking infrastructure (`.mtgglobals.com`, `.tremorhub.com`, `.rlcdn.com`, `.company-target.com`).
- Aligned `rule/Surge/generated/rule-section-managed.conf` (`stream-hk.list` -> `港区`, `streaming.*` -> `流媒体`) with active `DMIT-Common.dconf`.

## 2026-12-25

Unified three-device Surge Core `6013xxx` / Controller Protocol `47` audit and `local-surge-control` documentation sync across Mac `6.13.1 (13110)` (Core `6013001`), iPhone `6.1.0 (4063)` (Core `6013000`), and Apple TV `6.1.0 (4061)` (Core `6013000`):

- Updated `local-surge-control/SKILL.md`, `local-surge-control/references/surge-control-reference.md`, and `local-surge-control/test_surge_68_docs_contract.py` to record unified Core `6013xxx` / protocol `47` parity, lifting the 2026-12-04 cross-version restrictions (iOS/tvOS now support Smart Group 3.0, `client-fingerprint`, `ech-config`, DoH3 hang fix, and per-device `diagnostic-setting` over `--remote`, while `http-api-mcp = true` and optional `vif-lockdown` remain isolated to `DMIT-Mac.conf`).
- Documented the rewritten 6.1 / 6.13 HTTPS Web Dashboard (`http-api-web-dashboard = true` + `http-api-tls = true` backed by the shared `[MITM]` CA in `DMIT-Common.dconf`, verified reachable at `:1132/web/` across Mac, iPhone, and Apple TV) and per-device `diagnostic-setting` management after retiring `loglevel` / `log-file-size-limit` from all three shell profiles.
- Verified 100% external-resource readiness across all three devices (Mac `51/51`, Apple TV `51/51`, iPhone `59/59`), with Apple TV at `9.1 MB` (`0 ERROR / 0 WARNING`) and iPhone running all 8 private iOS modules at `21.9 MB` (`0 ERROR`).

## 2026-12-10

Decoupled all Surge modules and response scripts into a dedicated private repository (fronted by Cloudflare Pages Edge Dual-Lock token + Surge client authentication), turning `mulanshan/surge` into a pure rules-only public repository while expanding `rule/Surge/adblock.domainset` to 166 entries:

- Removed `rewrite/`, `releases/`, `.github/workflows/release-integrity.yml`, `scripts/verify-surge-release.py`, `scripts/test_release_invariants.py`, and module-specific research/status docs from the public repository, and added permanent CI guards in `.github/scripts/check_repository.py` and `scripts/check-basic-adblock.py` rejecting any public `.sgmodule` or `.response.js` files.
- Expanded `rule/Surge/adblock.domainset` from 163 to 166 entries with Apple ad-attribution and iAd hosts (`api-adservices.apple.com`, `iadsdk.apple.com`, `.qwapi.com`) while keeping every `rule/Surge/` URL backward-compatible across Mac, iOS, Apple TV (`192.168.50.107`), and `mulanshan` (`192.168.50.104`).

Re-tiered exits by quota after a three-device (Mac `6.13.0 (13010)`, iPhone `6.0.1 (4037)`, Apple TV `6.0.1 (4039)`) runtime, node-quality and traffic audit. Quota baseline from Beszel: the two Aliyun CDT relays behind `HK` have 200 GB/month each (15.9 GB used after 10 days), `dmit-hk` and `dmit-us` 1 TB each (`dmit-us` 240 GB used), GCP nodes 200 GB each. Measured on Mac: `HK` RTT 44 ms / 331 Mbps, `us` 168 ms / 239 Mbps, `video` (`us` → `dmit-hk`, bypasses the Aliyun relays) 327 ms / 236 Mbps.

- `social.list` now feeds the HK-default `社交` group (template policy `HK`), and also carries Muse / Meta AI (`muse.ai`, `meta.ai`, `metaaivm.com`, `metaaiusercontent.com`). These and the `auth.meta.com` / `accountscenter.meta.com` pins were removed from `ai.list`, so one Meta account always leaves through a single exit (`meta.com` in `social.list` already covers the account endpoints). Grok / xAI stay in `ai.list` because HK is not a supported region.
- Added `tiktok.list` (moved verbatim out of `social.list`, template policy `us`, main profile `视频`). A `dmit-hk` exit is redirected to `tiktok.com/about`.
- Added `download.list` (`自动`, `us` first) for GitHub release / raw / codeload / LFS CDNs, `gvt1.com` / `gvt2.com` and Speedtest / Cloudflare speed tests, which previously fell through to `global` → `Proxy (HK)` and could drain the metered relay quota. Hugging Face is not duplicated because `ai.list` already routes it to `us`.
- `rule-section-managed.conf`, `README.md` and `scripts/test_ai_routing.py` were updated for the new HK social exit, the TikTok split and the download list. The `managed-rules.yaml` `streaming` description still says TikTok is routed by `social.list`; it is left unchanged here to avoid regenerating the pinned `streaming.*` outputs and will be refreshed with the next managed-rule regeneration.

## 2026-12-04

Surge Mac 6.13.0 (13000, Core `6013000`, protocol `46`) upgrade audit across Mac, iPhone / iPad `6.0.1 (4037)` and Apple TV `6.0.1 (4039)` (Core `6012000`):

- Corrected `local-surge-control/SKILL.md` and `references/surge-control-reference.md`: `DMIT-ATV.conf` keeps `allow-wifi-access = true` (with `proxy-restricted-to-lan = true`) because the Apple TV is the LAN proxy gateway `192.168.50.107:6152` / `:6153` for the `mulanshan` containers; only `DMIT.conf` keeps `false`. The 2026-11-25 entry below that recorded `DMIT-ATV.conf` `allow-wifi-access = false` was inaccurate.
- Removed the now-ignored `loglevel` / `log-file-size-limit` keys from `DMIT-Mac.conf` and moved them to Mac per-device Diagnostic Settings (`log-level warning`, `log-file-size-limit 100`); `DMIT.conf` / `DMIT-ATV.conf` keep them until iOS/tvOS reach Core `6013000`. Added a 6.13 notes section to the reference.

## 2026-11-26

Aligned cookie-bearing routes with the live mulanshan server proxy gateway after a Mac / iOS / tvOS + server exit audit (exit endpoints compared by hash: Surge `us` == `[DMIT] dmit-us`, `ECS国际` == `[ECS] ECS国际`, `hinet` == `[HiNet] tw-hinet`):

- Added `DOMAIN-SUFFIX,ig.me` to `rule/Surge/social.list` so the Instagram short-link host follows `us`, keeping server and client cookie exits identical (it previously fell through to `FINAL` -> `HK`).
- Removed the cookieless image CDN `doubanio.com` from `rule/Surge/douban.list`; it now falls through to `china-direct` (`DIRECT`) across all endpoints, while `douban.com` / `douban.fm` keep the shared HiNet cookie-sync exit.
- Added `test_cookie_sync_hosts_use_shared_exits` to `scripts/test_ai_routing.py` and documented the cross-gateway contract in `README.md`.

## 2026-11-25

Activated canonical bundle `surge-self-v2026.11.25` across all nine cloud modules (`?v=20261125-1`) after passed Surge iOS 6.0.1 live-device validation (`docs/MODULE_STATUS.md#live-device-evidence-for-surge-self-v20261125`) and a four-device Surge 6 runtime and log audit (Mac `6.12.0 (12900)`, iPhone & iPad `6.0.1 (4037)`, Apple TV `6.0.1 (4039)`), fixing YouTube single-card continuation ad false-positive aborts, adding zero-allocation gRPC cursor fast-paths and default `PCDN节点策略:REJECT` to Bilibili, and aligning `rule-section-managed.conf` and `local-surge-control` notes:

- `YouTube` (`youtube-self`): allowed `cleanFeedSurfaceProtobuf` to strip 1–2 item `ItemSectionRenderer` sponsored blocks inside intact `browse`/`next` envelopes (`ratio >= 0.5`) when corroborated by both explicit `ad_ui` and sponsor-badge/ad-network byte markers, eliminating false-positive `browse-schema-safety` aborts observed on iOS (`sections=1 items=1 removed=1 remaining=0 ratio=0.808`) while dropping empty ad-only `ItemSectionRenderer` shells and preserving bare-payload over-removal guards.
- `哔哩哔哩` (`bilibili-self`): replaced recursive `parseFields()` allocations in `isRelateCardUniteAd`, `isRelateV1Ad`, `isDynamicAdItem`, and non-matching `ViewUnite`/`Reply`/`Dynamic` subtrees with zero-allocation wire-cursor fast-paths to eliminate 0.5–2.1 s JSC GC spikes on >1 MB uncompressed gRPC payloads, and switched `#!arguments` default `PCDN节点策略` from `DIRECT` to `REJECT` (`mcdn.bilivideo.cn`, `szbdyd.com`) to prevent `[SGUDPForwarder] UDP NAT context reached limit: 300` bursts on iOS.
- Aligned `rule/Surge/generated/rule-section-managed.conf` with active `DMIT-Common.dconf` (`douban.list -> hinet` and `,no-resolve` across residual `.non-domain.list` / `apple-*` / `telegram` rulesets), added a Douban routing assertion in `scripts/test_ai_routing.py`, and updated `local-surge-control` docs for `block-quic = per-policy`, `DOMAIN-SET` `update-interval=86400`, and `DMIT-ATV.conf` `allow-wifi-access = false`.

## 2026-11-20

Added `rule/Surge/web-video.list` for high-bandwidth web video / adult streaming (`us`), expanded HBO / Max Asia coverage (`流媒体`), sanitized and rerouted `bahamut.list` (`hinet`), aligned `extended-matching` across domain rulesets, added `rule/Surge/shopping.list` for regional storefront and payment-gateway routing (`自留地`), added Google IPv6 prefix coverage (`2001:4860::/32`), aligned `google` managed-rule policy metadata to `us`, recorded Surge 6 unified Core `6012000` / Controller Protocol `45` baselines (Mac `6.12.0 (12900)`, tvOS `6.0.1 (4039)`, and iOS/iPadOS 6), and bumped pinned GitHub Actions (`setup-python` & `setup-node` `v7.1.0`):

- Added `rule/Surge/web-video.list` (pure `DOMAIN-SUFFIX` coverage for Pornhub + `phncdn.com`/`phprcdn.com`/`ypncdn.com` CDNs, Madou & adult web-video sites, Twitch, Vimeo, Dailymotion, and Kick routed to `us`), expanded `hbo-usa` in `managed-rules.yaml` with HBO/Max Asia/HK & `warnermediacdn.com`/`wbd.com` (`流媒体`), stripped upstream `digicert.com`/`gvt1.com`/`hinet.net` from `bahamut.list` and switched its suggested policy to `hinet`, enabled `extended-matching` uniformly across managed domain rulesets in `rule-section-managed.conf`, and added regression tests in `scripts/test_ai_routing.py` and `scripts/test_rule_hardening.py`.

- Added `rule/Surge/shopping.list` (pure `DOMAIN-SUFFIX` rules for `oyunfor.com`, `paytr.com`, `bkm.com.tr`, and `isbank.com.tr` routed to `自留地`), wired it into `rule/Surge/generated/rule-section-managed.conf` and `README.md`, and added routing + syntax assertions in `scripts/test_ai_routing.py`.

- Added `IP-CIDR6,2001:4860::/32,no-resolve` to `google` in `rule/Surge/sources/managed-rules.yaml`, updated `suggested_policy` / description to `us`, regenerated `rule/Surge/generated/google.*` and `rule/Surge/generated/README.md`, added a regression test in `scripts/test_rule_hardening.py`, and documented the GitHub Pages raw mirror (`https://mulanshan.github.io/surge/rule/Surge/...`) in `rule/Surge/generated/rule-section-managed.conf`.
- Updated `local-surge-control/SKILL.md` and `local-surge-control/references/surge-control-reference.md` for unified Surge 6 (`Core 6012000`, Controller Protocol `45`) across Mac `6.12.0 (12900)`, tvOS `6.0.1 (4039)`, and iOS/iPadOS 6, verified 72 live loopback MCP tools via `surge-mcp-bridge.py`, and confirmed zero DoH `429`/`502` warnings on Mac and Apple TV under dual AliDNS DoH.
- Bumped pinned `actions/setup-python` (`v7.1.0`, `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`) and `actions/setup-node` (`v7.1.0`, `949feb2413d6458794dcd2491c4babbbce0c15c1`) across `.github/workflows/*.yml`, `scripts/check_workflow_contracts.rb`, and `scripts/test_workflow_contracts.py` (superseding Dependabot PR #29).

## 2026-11-19

Added `rule/Surge/social.list`, expanded Meta AI SSO coverage in `rule/Surge/ai.list`, aligned Google & social routing to `us`, and updated `local-surge-control` for Surge Mac 6.12.0 (Controller Protocol 43) and multi-device DoH rate-limit mitigation:

- Added `rule/Surge/social.list` (pure `DOMAIN-SUFFIX` coverage for Meta/Facebook/Instagram/Threads/WhatsApp/Oculus, X/Twitter, Reddit, and Discord without `DOMAIN-KEYWORD` substring scans), added `auth.meta.com` and `accountscenter.meta.com` to `rule/Surge/ai.list`, and aligned `rule/Surge/generated/rule-section-managed.conf` (`google.{domainset,non-domain.list}` and `social.list` -> `us`) with `scripts/test_ai_routing.py`.
- Updated `local-surge-control/SKILL.md` and `local-surge-control/references/surge-control-reference.md` for Surge Mac 6.12.0 (build 12880, Core `6012000`, Controller Protocol `43`), multi-iOS/iPadOS `DMIT.conf` client inventory, and domestic DoH `HTTP 429` / `502` rate-limit mitigation (`encrypted-dns-server = https://223.5.5.5/dns-query, https://223.6.6.6/dns-query` with `[Host]` `*.mulanshan.uk = server:119.29.29.29`).

## 2026-11-17

Upgraded `local-surge-control`, candidate-export tooling, and Mainland China IPv6 fast-path routing for Surge Mac 6.11.0 (Controller Protocol 41), local MCP integration, and native dual-stack IPv6:

- Added `local-surge-control/scripts/surge-mcp-bridge.py` plus unit tests (`local-surge-control/test_surge_mcp_bridge.py`): provides a credential-safe, loopback-only (`127.0.0.1` / `[::1]` / `localhost`) Stdio-to-Streamable-HTTP bridge to `https://127.0.0.1:1132/v1/mcp` that reads `X-Key` from `DMIT-Mac.conf` at runtime and passes it to TLS-verified `curl --config -` over `stdin` so API keys never enter `mcp_config.json` or process `argv`.
- Updated `local-surge-control/SKILL.md`, `local-surge-control/references/surge-control-reference.md`, and `local-surge-control/test_surge_68_docs_contract.py` for Surge Mac 6.11.0 (build 12800, Controller Protocol 41) and cross-version compatibility with App Store stable Surge iOS/tvOS 5.23.0: documented `profile section` (including the unredacted secret boundary on `profile section get`), `policy-avoid`, `module show`, `capture-filter`, `capture-session` (including the raw-body redaction boundary on `capture-session data`), `rule explain` source tracing, loopback-only `http-api-mcp = true`, `block-quic = auto`, and `ipv6 = true` / `ipv6-vif = auto`.
- Upgraded `rule/Surge/scripts/export-fanqie-candidates.sh`, `rule/Surge/scripts/export-camscanner-candidates.sh`, and `rule/Surge/scripts/surge_candidate_common.py`: added `--session <latest|name>` and `--session-filter` paged export over `/v1/capture/sessions[/requests]` using verified `stdin` `X-Key` authentication, and hardened `extract_host()` / `base_domain()` to preserve bracketed and unbracketed IPv6 literals under dual-stack traffic.
- Added verified Mainland China carrier and CERNET2 IPv6 fast-path blocks (`240e::/18`, `2408:8000::/20`, `2409:8000::/20`, `2400:3200::/32`, `2402:4e00::/32`, `2001:da8::/32`, `2001:250::/31`, `2402:f000::/32`, all `no-resolve`) to `china-direct` in `rule/Surge/sources/managed-rules.yaml` and regenerated `rule/Surge/generated/china-direct.*` so domestic P2P/PT and CDN IPv6 traffic short-circuits to `DIRECT` without scanning down to `GEOIP,CN`.

## 2026-11-13

Activated canonical bundle `surge-self-v2026.11.13.2`, upgraded six script-backed modules (`京东`, `小红书`, `微博`, `扫描全能王`, `高德地图`, `YouTube`), and promoted `高德地图` and `扫描全能王` to `stable`:

- Activated immutable nine-script bundle `surge-self-v2026.11.13.2` after passed Surge iOS 5.23.0 live-device validation (`docs/MODULE_STATUS.md#live-device-evidence-for-surge-self-v202611132`), transitioning `surge-self-v2026.11.13.1` to `inactive` and updating all nine canonical cloud modules under `rewrite/Surge/` to `surge-self-v2026.11.13.2` (`?v=20261113-3`).
- `京东` (`jd-self`): added ICU negative-lookahead `functionId` URL gating to avoid buffering non-whitelisted cart/product/checkout responses, added `DOMAIN,dns.jd.com,{{{HTTPDNS策略}}}`, exposed `清理明确广告` + `debug={{{启用调试模式}}}`, and added `openUpgrade` popup neutralization plus `welcomeHome` splash/float floor cleanup.
- `小红书` (`xiaohongshu-self`): moved `ads/resource` from static `[Map Local]` `{}` into `xiaohongshu-self.response.js` so `{code, success, data}` envelopes remain intact and honor `清理明确广告`, added `DOMAIN,ads-img-al.xhscdn.com,REJECT`, and covered `splash_list` / `ads_groups` / `ads` containers.
- `微博` (`weibo-self`): added parameterized `dns.weibo.cn` + `httpdns.uve.weibo.com` HTTPDNS rules, extended `[Map Local]` to `actionad.php`, and extended `mix_comments` / `build_comments` cleanup to `datas` / `comments` / `trends` promotional sub-items.
- `扫描全能王` (`camscanner-self`, promoted to `stable`): separated `SENSITIVE_ENDPOINT_MARKERS` from `PROTECTED_KEY_MARKERS` so `user/cs/operating/app/get_startpic` is cleaned while `purchase/cs/query_property` remains untouched, added `api.intsig.net` + `api-cs.intsig.net` coverage, tightened compound ad key tokens (protecting `float_btn`), and removed duplicate `get_ad_*` `[Map Local]` short-circuits.
- `高德地图` (`amap-self`, promoted to `stable`): added User-Agent-scoped `AND,((DOMAIN,amdc.m.taobao.com), (USER-AGENT,AMap*)),{{{高德HTTPDNS策略}}}` (preserving Taobao/Alipay), added `m6.amap.com` coverage, added opt-in `精简周边与出行推广:false` (`afootprint` + `main-page` `pull3`/activity promo cards), and added `Content-Type: application/json` headers to JSON `[Map Local]` mocks.
- `YouTube` (`youtube-self`): eliminated per-card UTF-8 `TextDecoder.decode()` allocations on protobuf feeds via pre-encoded byte-subsequence scanning (`31 ms` on `2.10 MB` `browse` payload in iOS JSC), added `reel/reel_watch_sequence` Shorts ad stripping, and exposed default-off iOS Protobuf `guide` bottom-bar switches (`隐藏上传按钮:false`, `隐藏Shorts入口:false`, `隐藏选段入口:false`).

Upgraded `基础去广告模块` (`rewrite/Surge/basic-adblock.sgmodule`) from 94 to 119 exact domain rules after Mac + iOS live traffic-stat and rule-match audit:

- Upgraded dedicated ByteDance Pangolin SDK domains (`pangolin-sdk-toutiao*.com`) to `DOMAIN-SUFFIX` and added `pangolin-sdk-toutiao1.com` and `pangolin-dsp-toutiao.com` to stop unblocked ad SDK subdomains from leaking through `FINAL` proxy policies.
- Added cross-verified pure ad networks and domestic SDK endpoints observed in iPhone `traffic-stat-host`: `app-ads-services.com`, `tanx.com`, `adukwai.com`, `anythinktech.com`, `ads-pixiv.net`, `ad-stir.com`, `ads-twitter.com`, `paypal-ads.com`, `openxcdn.net`, `mfadsrvr.com`, `ad-delivery.net`, `ad.gt`, plus exact GDT/Kuaishou/Sigmob/Baidu SDK hosts (`c/rpt/v/win.gdt.qq.com`, `sdkreport/tangram.e.qq.com`, `open.e.kuaishou.com`, `dc.sigmob.cn`, `mobads.baidu.com`, `mobads-logs.baidu.com`, `wn.pos.baidu.com`).
- Hardened `scripts/check-basic-adblock.py` to enforce explicit exclusions on mixed-purpose domains (`mmstat.com`, `imasdk.googleapis.com`, `volces.com`, `pgdt.gtimg.cn`).

Activated canonical bundle `surge-self-v2026.11.13.1` and promoted WeChat (`微信`) to `limited` cloud status:

- Activated immutable nine-script bundle `surge-self-v2026.11.13.1` after passed iOS 5.23.0 live-device validation (`docs/MODULE_STATUS.md#live-device-evidence-for-surge-self-v202611131`), transitioning `surge-self-v2026.11.13` to `inactive` and updating all nine canonical cloud modules under `rewrite/Surge/` to `surge-self-v2026.11.13.1` (`?v=20261113-2`).
- Upgraded `rewrite/Surge/wechat-self.sgmodule` and `rewrite/Surge/scripts/wechat/wechat-self.response.js`: extended whitelisted `mp.weixin.qq.com` response cleanup to `/mp/getappmsgext` (strictly preserving `appmsgstat` read/like metrics, albums, and rewards), `/mp/cps_product_info` (replacing static `[Map Local]` `{}` with schema-safe empty response under `cleanAds`), and optional `/mp/masonryfeed` + `/mp/relatedarticle` (`隐藏文末推荐流:false`), plus parameterized `{{{小程序广告素材策略}}}` (`wxa/wximg/wxsmw.wxs.qq.com`) and `{{{前端遥测策略}}}` (`badjs.weixinbridge.com` `REJECT-NO-DROP`).
- Promoted `微信` in `docs/MODULE_STATUS.md` from `candidate` to `limited` within its documented HTTPS boundary (explicitly excluding `MMTLS` Moments and Channels feeds and avoiding whole-domain blocks on `gdtimg.com` / `wxs.qq.com`).

Activated canonical bundle `surge-self-v2026.11.13` and promoted Bilibili (`哔哩哔哩`) to a public cloud module:

- Activated immutable nine-script bundle `surge-self-v2026.11.13` after passed iOS 5.23.0 + Bilibili 9.19.0 live-device validation (`docs/MODULE_STATUS.md#live-device-evidence-for-surge-self-v20261113`), transitioning `surge-self-v2026.11.11` to `inactive` and updating all nine canonical cloud modules under `rewrite/Surge/` to `surge-self-v2026.11.13` (`?v=20261113-1`).
- Promoted `rewrite/Surge/bilibili-self.sgmodule` (`#!name=哔哩哔哩`) from `rewrite/Surge/candidates/` to its permanent `main` cloud install URL, backed by clean-room MIT sanitizer `rewrite/Surge/scripts/bilibili/bilibili-self.response.js`, unit test suite `bilibili-self.response.test.js`, and boundary documentation `docs/BILIBILI_SELF_RESEARCH.md`.
- Covered whitelisted JSON splash, home/story feeds (preserving organic `is_ad_loc` fallback slots), search square promotions, live room ad banners, and unary uncompressed gRPC Protobuf ad slots across `viewunite.v1`, `view.v1`, `reply.v1` (preserving `up_top` creator-pinned comments), and `dynamic.v2` (`DYNAMIC_TYPE_AD`), with optional switches for bottom Mall tab hiding and PCDN policy.

## 2026-11-11

Activated canonical bundle `surge-self-v2026.11.11`, promoted Xiaohongshu and Weibo to public cloud modules, retired legacy Fanqie module duplicate, and landed YouTube protobuf feed latency optimization + Netflix domain-set split:

- Activated immutable bundle `surge-self-v2026.11.11` after passed iOS 5.23.0
  live-device validation (`docs/MODULE_STATUS.md#live-device-evidence-for-surge-self-v20261111`),
  transitioning legacy `surge-self-v2026.07.27.1` to `inactive`, revoking
  six-script rollback eligibility on `surge-self-v2026.07.13.4`, and updating
  all eight canonical cloud modules under `rewrite/Surge/` (`youtube-self.sgmodule`,
  `instagram-self.sgmodule`, `amap-self.sgmodule`, `camscanner-self.sgmodule`,
  `jd-self.sgmodule`, `wechat-self.sgmodule`, `xiaohongshu-self.sgmodule`,
  `weibo-self.sgmodule`) to `surge-self-v2026.11.11` (`?v=20261111-1`).
- Promoted `xiaohongshu-self.sgmodule` (`小红书`) and `weibo-self.sgmodule` (`微博`)
  from `rewrite/Surge/candidates/` to canonical `rewrite/Surge/` cloud subscription
  paths, and retired/deleted obsolete compatibility duplicate
  `rewrite/Surge/fanqie-novel-adblock.sgmodule` in favor of `basic-adblock.sgmodule`.
- Optimized `rewrite/Surge/scripts/youtube/youtube-self.response.js` to eliminate
  ~460–580 ms script spikes on large `browse`, `search`, `next`, and `get_watch`
  protobuf responses: lazy-evaluated `markerHits()` only on `debug=true` or
  schema-safety aborts, switched `parseFields()` to zero-copy `subarray()`,
  shared a single `TextDecoder` instance with one decode per `RichItemContent`,
  and added exact `ITEM_SECTION_RENDERER_TAG` / subtree marker guards before
  recursing into nested protobuf fields.
- Transitioned `surge-self-v2026.11.10` to `rejected`, registered and tagged
  `surge-self-v2026.11.11`, and documented the GitHub Pages CDN propagation
  window before refreshing device external resources.
- Split `netflix` managed rules into `netflix.domainset` + `netflix.non-domain.list`
  with `IP-ASN,2906,no-resolve` coverage while retaining `netflix.list` as the
  compatibility snapshot, and aligned `rule-section-managed.conf` policies with
  active `DMIT-Common.dconf` (`Netflix` for Netflix, `hinet` for `tmdb.list`).
- Removed retired `rule/Surge/generated/gemini.list` and `gemini.list.json`
  compatibility artifacts now that all devices use `ai.list` / `openai.list` /
  `claude.list`.
- Added `DOMAIN,speedv6.m.jd.com,REJECT-NO-DROP` to `rewrite/Surge/jd-self.sgmodule`
  to silence repeated AAAA-only probe failures when `ipv6 = false`.

## 2026-11-10

Candidate bundle `surge-self-v2026.11.10` and rule/template alignment:

- Fixed `protobuf-inflation-abort` on YouTube `account/get_setting` and
  `account/get_setting_values` responses (`26683 -> 26784`, `+101` bytes) by
  raising the additive protobuf byte cap to `256` bytes for setting endpoints
  while preserving the `64`-byte cap on all other endpoints.
- Transitioned `surge-self-v2026.08.15` to `rejected` and registered candidate
  `surge-self-v2026.11.10` carrying the YouTube setting fix along with the
  Xiaohongshu and Weibo candidate modules.
- Simplified Google routing to two tiers (`ai.list` -> `us`; merged Google
  general services + YouTube video & music under ruleset `谷歌` /
  `google.{domainset,non-domain.list,list}` -> `HK`), retaining `youtube.*` as
  frozen compatibility artifacts for un-redeployed devices and documenting the
  `224.0.0.0/4` multicast block ordering relative to `RULE-SET,LAN`.

## 2026-08-15

Unreleased Xiaohongshu and Weibo candidate modules:

- Added self-authored, single-script candidates for Xiaohongshu 9.43 and Weibo
  16.8.1 after reviewing current Surge documentation, Apple version metadata,
  and maintained community implementations from fmz200, zirawell, QingRex and
  ddgksf2013.
- Xiaohongshu removes only explicitly marked entries from selected feed,
  search-result, note and splash containers. Save/watermark switches, search UI,
  generic system configuration and write endpoints are deliberately excluded.
  Weibo uses endpoint/container double allowlists and excludes profile, account,
  membership, message, notification and wallet-adjacent APIs.
- Excluded third-party runtime code, mutable `main` script URLs, raw-body logs,
  signed-media persistence, broad first-party domain rejection, and Weibo
  membership/skin/icon mutation.
- Both modules remain under `rewrite/Surge/candidates/` and point to the planned
  `surge-self-v2026.08.15` bundle. Before the immutable tag exists they are not
  installable. After tag creation they are Surge iOS test entries only; they must
  not be installed in Surge Mac or advertised as public/stable until current
  iPhone live-device regressions pass and activation completes.

## 2026-08-13

Upstream drift notification hardening:

- Classified reviewed-source drift separately from generator or network errors.
  Scheduled checks now maintain one deduplicated maintenance issue for ordinary
  drift while genuine execution failures still fail the workflow.
- Reviewed the latest Blackmatrix Apple tracking change as ordering-only after
  normalization, then refreshed the immutable Blackmatrix commit pins through
  the existing generated-rule workflow.
- Added structured workflow contracts and regression tests so drift cannot be
  silenced with `continue-on-error` or by swallowing unexpected exit statuses.

## 2026-08-09

Unreleased stability hardening:

- Added a reproducible Claude/Anthropic managed rule set pinned to Blackmatrix
  commit `ccc2d6b` and SHA-256, while retaining the active `hinet` policy.
- Isolated Mac, iOS, and Apple TV HTTP API credentials in the status helper;
  Apple TV now defaults to `DMIT-ATV.conf`, with legacy single-profile behavior
  and explicit profile overrides covered by behavior tests.
- Runtime gate: merge and verify the hosted `generated/claude.list` first, then
  replace the active moving Claude URL one-for-one, reload, and read back each
  explicit target. Repository checks alone do not complete that rollout.
- Device gate: iPhone and Apple TV verification remains pending until their
  current trusted LAN addresses are explicitly supplied.

## 2026-07-27

Repository-wide audit remediation (PRs #15–#21), bundles `surge-self-v2026.07.27`
and `surge-self-v2026.07.27.1`:

- Reviewed managed-source refresh: all blackmatrix7 inputs repinned to commit
  `8f67b64` (Apple.list comment/ordering change only), Sukka Telegram IP
  snapshot refreshed, clearing the drift alarms ongoing since 2026-07-16.
- YouTube module hygiene: ~410 lines of dead code removed, overfitted brand
  markers dropped, DEFAULTS aligned with the module argument, text fallback
  hardened with a card-size floor and exact badge strings, and the hand-written
  UDP REJECT rules replaced by Surge's documented auto-quic-block behavior.
  Released as `surge-self-v2026.07.27`.
- Archived-feature recovery: captionLang works again on JSON player responses
  (`&tlang=` translated caption track), eight curated ad/promotional renderer
  keys restored, and script/MITM coverage extended to `m.youtube.com` and
  `music.youtube.com`. Released as `surge-self-v2026.07.27.1`.
- License separation: the Apple managed set split into `apple-bm7.list`
  (GPL-2.0-only) and `apple-sukka.list` (AGPL-3.0-only).
- Test/CI hardening: hand-kept count ledgers replaced by metadata-derived
  expectations, fanqie three-copy consistency test, domain-before-IP ordering
  invariant, a syntax gate for every distributed rule payload
  (`scripts/test_rule_list_syntax.py`), and CI now fails when a test suite
  silently disappears. Documented that `surge-cli --check` does not validate
  external rule resources.
- Canonical alignment: `rule-section-managed.conf` declares the active profile
  as the single source of truth, gains the live-only references, and drops the
  nonexistent `绿云` policy name. New runtime audit snapshot
  `docs/RUNTIME_AUDIT_2026-07-27.md`.
- Governance: dependabot updates merged (setup-node v7, checkout v7.0.1,
  setup-python v7) with pinning assertions made structural; stale branches
  pruned.

Pending: iOS live-device regression for both 07-27 bundles
(`docs/MODULE_STATUS.md` evidence entry).

## 2026-07-15

Supply-chain hardening (PR #14, commit `25cbc75`): dependabot for GitHub
Actions, daily pinned-upstream drift monitoring, third-party license text
hashing, `releases/retired-tags.json`, and the SECURITY.md supply-chain
provisions.

## 2026-07-13

Bundles `surge-self-v2026.07.13` (later retired-moved) through
`surge-self-v2026.07.13.4`. The following records were migrated verbatim from
`docs/RUNTIME_AUDIT_2026-07-13.md`, where they had accumulated as appendices.

## Post-release rollout result

The repository hardening release was deployed later on 2026-07-13:

- Pull request CI and the subsequent `main` push both passed.
- Immutable tag and GitHub Release: `surge-self-v2026.07.13`.
- The five tagged response scripts matched the reviewed local SHA-256 values.
- `main` now requires pull requests and the `validate` status check; force push
  and branch deletion are disabled.
- The obsolete `gh-pages` branch was deleted. GitHub Pages continues to build
  from `main` with HTTPS enforced.
- Private vulnerability reporting is enabled.
- The scheduled managed-rule workflow completed successfully and created no PR
  because all 17 reviewed source pins still matched.

The installed remote iOS module cache did not refresh through the public HTTP
API because Surge exposes module enable/disable state but no module-install or
module-update endpoint. To avoid continuing to run the old broad MITM and
unlimited-response definitions, the audited modules were copied into the shared
iCloud `modules/` directory with versioned names and switched atomically:

- YouTube Self 2026.07.13
- Instagram Self 2026.07.13
- 高德地图 Self 2026.07.13
- 扫描全能王 Self v2 2026.07.13
- 京东 Self 2026.07.13

The previous five installed module entries remain available but disabled. The
existing 基础去广告模块 remains enabled because its rule payload did not require
a script-definition migration. The final effective profile confirmed:

- all five script paths use `surge-self-v2026.07.13`;
- all response size limits are finite;
- the narrowed MITM host list is active;
- every tagged script resource reports `ready=1`;
- Apple TV media rules precede Apple system DIRECT rules;
- the Apple TV ruleset reports `ready=1` after the initial Pages deployment
  race was resolved by a successful external-resource refresh;
- the final recent-request window contains no failed or rejected requests.

`allow-wifi-access` remained unchanged, as required by the explicit release
exception above.

## Subsequent cloud-module migration

The owner later chose permanent cloud subscriptions for easier setup on
replacement and additional devices. A live check after the cloud entries were
manually re-enabled showed that their installed definitions were still stale:
they had unlimited response sizes and pre-release script URLs. The fixed public
URLs are therefore retained as the canonical identities so every installed
device can use Surge's normal module update action. Their display names are now
`YouTube`, `Instagram`, `高德地图`, `扫描全能王`, and `京东`; the URL paths remain
stable for one-time installation and subsequent in-place updates.

## Protected patch release and final iOS regression

A later integrity audit found that `surge-self-v2026.07.13` had been moved after
its GitHub Release was published. The Release recorded Instagram SHA-256
`21b5cec6...`, while the moved tag served a different script. That tag is now
marked `retired-moved` and protected against any further update or deletion.

The replacement release completed on 2026-07-13:

- pull request `#5` passed the protected `validate` check and merged to `main`;
- protected tag and GitHub Release: `surge-self-v2026.07.13.1`;
- a repository tag ruleset blocks update and deletion of every
  `refs/tags/surge-self-v*` ref with no bypass actor;
- release manifests, CI checks, tag/release event checks, and a scheduled remote
  audit verify the exact five script SHA-256 values;
- all five canonical module files stayed at their original `main` install URLs.

The existing iOS module subscriptions were updated in place rather than
reinstalled. Final effective-profile checks on the explicitly selected iOS
Surge endpoint showed five
references to `surge-self-v2026.07.13.1`, zero references to the retired tag,
and 26 of 26 external resources ready.

Targeted regression results:

- 高德地图: a temporary no-rewrite probe first confirmed that
  `m5-x.amap.com` supports MITM and carries `shield/alc/collect` plus
  `shield/amapstream/upload`. The final canonical module then matched both
  paths repeatedly with `modified=true`, no rejected/failed business request,
  and no MITM or script error. The temporary probe was disabled and removed.
- Instagram: native HTTPS connections remained healthy; expected QUIC attempts
  fell back to HTTPS. The narrowed logical rule matched six verified
  `netseer-ipaddr-assoc` requests only when the host also ended in `fbcdn.net`,
  while 27 sampled HTTPS requests completed normally and no unexpected failure
  appeared.
- Both module debug arguments were returned to `false` after validation.

The iOS module set ended as `HomeKit Accessories Quirk`, `YouTube`,
`Instagram`, `高德地图`, `扫描全能王`, `京东`, and `基础去广告模块`, with no legacy or
temporary probe entry remaining.

## Basic web advertising hardening and iOS rollout

Pull request `#9` later expanded the canonical Basic AdBlock module from 44 to
94 auditable domain rules. The new layer covers common programmatic advertising,
pop-up/redirect networks, and exact advertising hosts observed in the current
iPhone web session. It still contains no JavaScript, MITM, URL rewrite, Map
Local, broad application business domains, or media CDN rules.

The fixed `main` install URL and commit-specific GitHub payload both matched
SHA-256 `8c961ebc...` after the merge. Surge's `external-resource update all`
and profile reload did not update the installed cloud-module cache: the remote
`基础去广告模块` entry still expanded to 44 rules. The validated payload was therefore
copied into the shared iCloud `modules/` directory as
`basic-adblock-web-20260713.sgmodule`, with the device-local display name
`基础去广告模块 网页增强 2026.07.13`. The old cloud entry was disabled and the local
enhanced entry enabled atomically.

The final effective iOS profile contained all 94 enhanced rules and none from
the disabled cloud entry. Controlled requests through the iPhone LAN proxy
confirmed `REJECT` for `tsyndicate.com`, `amazon-adsystem.com`,
`go.mayzaent.com`, and `mavrtracktor.com`; `cdnjs.cloudflare.com` remained
allowed and returned HTTP 200. No unexpected non-REJECT request failure or
error-like Surge event was present after the switch.

When the iPhone Surge UI eventually refreshes the canonical cloud subscription
to 94 rules, the durable cleanup path is to enable `基础去广告模块`, disable the
versioned local entry, and remove the local `.sgmodule` file only after the
effective-profile rule count is reconfirmed.

## Native DOMAIN-SET and YouTube log hardening rollout

Pull request `#11` and immutable release `surge-self-v2026.07.13.4` completed on
2026-07-13. The release, tag payload, GitHub Release checksum block, historical
release audit, pull-request CI, `main` CI, and Pages deployment all passed.

Nine domain-heavy mixed rulesets were split into 7,391 native DOMAIN-SET entries
and 175 residual rules. The original 7,566-rule compatibility snapshots remain
available for rollback, and automated tests reconstruct every original rule
exactly from each optimized pair. The live profile retained its Pages URLs,
policies, options, and first-match order. Its optimized downloaded text is
124,352 bytes instead of 212,233 bytes for the nine full lists, a 41.4% decrease.

After a timestamped iCloud profile backup and local `surge-cli --check`, the iOS
profile was reloaded and all external resources refreshed. A first reload raced
the new resource cache and recorded transient load-failure events; after the
resources became ready, a clean reload produced no new event. Final state:

- 36 of 36 external resources ready: 9 domain sets, 21 rule sets, and 6 scripts;
- 205 top-level effective rules, including all 18 optimized pair entries;
- successful controlled requests matched `microsoft.domainset`,
  `youtube.domainset`, and `paypal.domainset` with their intended policies;
- no failed or rejected controlled request after the final switch.

The YouTube script now routes normal JSON, protobuf, schema-cleanup, and
passthrough diagnostics through strict `debug === true` logging. Safety aborts
and top-level errors remain unconditional. Synthetic tests cover debug false,
debug true, the string value `"false"`, schema safety, growth/inflation aborts,
and malformed input.

The official module API can toggle modules but cannot refresh an installed cloud
definition. The cloud `YouTube` entry therefore remained on the previous script
pin after an off/on cycle and full external-resource refresh. It was disabled
atomically and replaced by one iCloud-local fallback named `YouTube 稳定 .4`.
The final effective profile contains exactly one YouTube response script, pinned
to `.4` with `debug=false`; a controlled player request matched
`youtube.domainset`, executed that script, and was modified without request
failure. The fallback file should be removed only after the canonical cloud
subscription is updated to `.4` and the single-script invariant is reconfirmed.

The owner then used Surge's manual module-update action. Final verification
confirmed that the canonical cloud `YouTube` module is enabled, the local
fallback is no longer available, and all eight intended modules remain enabled.
The effective profile contains one YouTube response script from the cloud
module, pinned to `surge-self-v2026.07.13.4` with query `v=20260713-2` and
`debug=false`. All 36 resources remained ready, the profile retained 205
top-level rules, and a new controlled player request was modified by
`youtube.self.response (YouTube)` without failure or rejection. A clean reload
after the cloud switch produced no new failure-like event.
