#!/usr/bin/env python3
"""Validate the canonical Basic AdBlock Surge DOMAIN-SET and retired modules."""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "rule/Surge/adblock.domainset"
RETIRED_MODULES = (
    ROOT / "rewrite/Surge/fanqie-novel-adblock.sgmodule",
    ROOT / "rewrite/Surge/basic-adblock.sgmodule",
)
README = ROOT / "README.md"
CAMSCANNER = ROOT / "rewrite/Surge/camscanner-self.sgmodule"

DOMAINSET_LINE_RE = re.compile(r"^\.?[A-Za-z0-9][A-Za-z0-9._-]*$")
FORBIDDEN_TOKENS = {
    "fanqienovel.com",
    "fqnovelpic.com",
    "fqnovelvod.com",
    "bytegecko.com",
    "douyinpic.com",
    "ecombdapi.com",
    "ecombdimg.com",
    "ydycdn.com",
    "manlaxycloud.com",
    "amap.com",
    "intsig.net",
    "camscanner.com",
    "jd.com",
    "youtube.com",
    "instagram.com",
    "appsflyer.com",
    "adjust.com",
    "app-measurement.com",
    "mmstat.com",
    "imasdk.googleapis.com",
    "volces.com",
    "pgdt.gtimg.cn",
    "scorecardresearch.com",
    "id6.me",
}
EXPECTED_FANQIE_RULES = {
    "log0-applog-lq.fqnovel.com",
    "log3-applog.fqnovel.com",
    "log3-applog-lq.fqnovel.com",
    "log5-applog.fqnovel.com",
    "log5-applog-lq.fqnovel.com",
    "rtlog3-applog.fqnovel.com",
    "rtlog3-applog-lq.fqnovel.com",
    "rtlog5-applog.fqnovel.com",
    "rtlog5-applog-lq.fqnovel.com",
    "mon11-misc-lq.fqnovel.com",
    "mon11-misc.fqnovel.com",
    "mon3-misc-lq.fqnovel.com",
    "mon3-misc.fqnovel.com",
}
EXPECTED_WEB_ENTRIES = {
    ".amazon-adsystem.com",
    ".adsrvr.org",
    ".criteo.com",
    ".outbrain.com",
    ".pubmatic.com",
    ".taboola.com",
    ".tsyndicate.com",
    ".uuidksinc.net",
    ".mavrtracktor.com",
    ".rallytrck.website",
    ".snaptrckr.fun",
    "cm.pxltag.com",
    "creative.marzaent.com",
    "go.marzaent.com",
    "creative.mayzaent.com",
    "go.mayzaent.com",
    "creative.myavlive.com",
    "go.myavlive.com",
    ".app-ads-services.com",
    ".pangolin-sdk-toutiao.com",
    ".pangolin-sdk-toutiao1.com",
    ".pangolin-dsp-toutiao.com",
    ".tanx.com",
    ".adukwai.com",
    ".anythinktech.com",
    ".ads-pixiv.net",
    ".ad-stir.com",
    ".alphonso.tv",
    ".admaster.cc",
    ".appier.net",
    ".crwdcntrl.net",
    ".creativecdn.com",
    ".adkwai.com",
    ".beizi.biz",
    ".miaozhen.com",
    ".gsspat.jp",
    ".whitetrafsa.com",
    ".puata.info",
    ".3lift.com",
}


def domainset_entries(path: Path) -> list[str]:
    entries: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line != raw:
            raise SystemExit(f"{path}: leading or trailing whitespace: {raw!r}")
        if not DOMAINSET_LINE_RE.fullmatch(line):
            raise SystemExit(f"{path}: invalid DOMAIN-SET entry: {line!r}")
        entries.append(line)
    return entries


def main() -> int:
    for retired in RETIRED_MODULES:
        if retired.exists():
            raise SystemExit(f"retired module must not exist: {retired.relative_to(ROOT)}")
    if not CANONICAL.is_file():
        raise SystemExit(f"missing canonical adblock domainset: {CANONICAL.relative_to(ROOT)}")

    entries = domainset_entries(CANONICAL)
    if len(entries) < 120:
        raise SystemExit(f"unexpectedly small domainset: {len(entries)}")
    if len(entries) != len(set(entries)):
        raise SystemExit("duplicate entries found in adblock.domainset")

    actual_fanqie_rules = set()
    for entry in entries:
        bare = entry[1:] if entry.startswith(".") else entry
        if any(token in bare for token in FORBIDDEN_TOKENS):
            raise SystemExit(f"app-specific or high-risk domain in adblock.domainset: {entry}")
        if bare.endswith(".fqnovel.com"):
            if entry.startswith(".") or bare not in EXPECTED_FANQIE_RULES:
                raise SystemExit(f"unsafe Fanqie entry in adblock.domainset: {entry}")
            actual_fanqie_rules.add(bare)

    if actual_fanqie_rules != EXPECTED_FANQIE_RULES:
        missing = sorted(EXPECTED_FANQIE_RULES - actual_fanqie_rules)
        extra = sorted(actual_fanqie_rules - EXPECTED_FANQIE_RULES)
        raise SystemExit(f"Fanqie allowlist mismatch; missing={missing}, extra={extra}")

    missing_web = sorted(EXPECTED_WEB_ENTRIES - set(entries))
    if missing_web:
        raise SystemExit(f"required web advertising entries missing: {missing_web}")

    readme = README.read_text(encoding="utf-8")
    if "RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/fanqie-novel-adblock.list" in readme:
        raise SystemExit("README still recommends the legacy advertising RULE-SET")
    if "https://raw.githubusercontent.com/mulanshan/surge/main/rewrite/Surge/basic-adblock.sgmodule" in readme:
        raise SystemExit("README still recommends retired basic-adblock.sgmodule")

    camscanner = CAMSCANNER.read_text(encoding="utf-8")
    if not camscanner.startswith("#!name=扫描全能王\n"):
        raise SystemExit("current CamScanner module must use the canonical display name")
    migrated_tokens = {
        "doubleclick.net",
        "googleadservices.com",
        "googlesyndication.com",
        "a.gdt.qq.com",
        "sdk.e.qq.com",
        "apmplus.volces.com",
        "appsflyer.com",
        "app-measurement.com",
        "adjust.com",
    }
    leftovers = sorted(token for token in migrated_tokens if token in camscanner)
    if leftovers:
        raise SystemExit(f"generic third-party rules remain in CamScanner module: {', '.join(leftovers)}")

    exporter = (ROOT / "rule/Surge/scripts/export-fanqie-candidates.sh").read_text(encoding="utf-8")
    removed_fanqie_module = "fanqie-novel-" + "self.sgmodule"
    if "adblock.domainset" not in exporter or removed_fanqie_module in exporter:
        raise SystemExit("Fanqie candidate exporter must use rule/Surge/adblock.domainset")

    print(
        f"adblock.domainset OK: {len(entries)} entries; "
        "web advertising coverage present; retired modules absent; no mixed business domains"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
