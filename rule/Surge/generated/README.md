# Generated Surge Rules

These files are generated mirrors of selected upstream rulesets. Each source is pinned
by SHA-256 in `../sources/managed-rules.yaml`; generated lists contain no policy field.

Check the pinned sources and committed snapshots without writing:

```bash
scripts/generate-managed-surge-rules.py --check
```

Regenerate from already-reviewed, pinned sources:

```bash
scripts/generate-managed-surge-rules.py --update
```

Compare all moving tracking URLs with the reviewed build inputs:

```bash
scripts/generate-managed-surge-rules.py --check-upstream
```

Refresh one reviewed snapshot on a branch, or atomically repin every remote source
to an explicitly reviewed GitHub commit. Both modes require a rule-set scope:

```bash
scripts/generate-managed-surge-rules.py --refresh-sources --only global
scripts/generate-managed-surge-rules.py --refresh-sources --only microsoft --source-commit <40hex>
```

| ID | Compatibility file | Optimized files | Suggested policy | Unique rules |
| --- | --- | --- | --- | ---: |
| microsoft | `microsoft.list` | `microsoft.domainset` (662) + `microsoft.non-domain.list` (7) | `DIRECT` | 669 |
| china-direct | `china-direct.list` | `china-direct.domainset` (3688) + `china-direct.non-domain.list` (69) | `DIRECT` | 3757 |
| private-tracker | `private-tracker.list` | `private-tracker.domainset` (241) + `private-tracker.non-domain.list` (5) | `DIRECT` | 246 |
| apple-bm7 | `apple-bm7.list` | - | `DIRECT` | 53 |
| apple-sukka | `apple-sukka.list` | - | `DIRECT` | 35 |
| youtube | `youtube.list` | `youtube.domainset` (176) + `youtube.non-domain.list` (11) | `视频` | 187 |
| google | `google.list` | `google.domainset` (685) + `google.non-domain.list` (14) | `us` | 699 |
| openai | `openai.list` | - | `us` | 33 |
| claude | `claude.list` | - | `us` | 3 |
| telegram | `telegram.list` | - | `Proxy` | 28 |
| apple-tv | `apple-tv.list` | - | `流媒体` | 10 |
| netflix | `netflix.list` | `netflix.domainset` (32) + `netflix.non-domain.list` (1125) | `Netflix` | 1157 |
| bahamut | `bahamut.list` | - | `流媒体` | 7 |
| disney | `disney.list` | `disney.domainset` (172) + `disney.non-domain.list` (1) | `流媒体` | 173 |
| hbo-usa | `hbo-usa.list` | - | `流媒体` | 24 |
| prime-video | `prime-video.list` | - | `流媒体` | 18 |
| streaming | `streaming.list` | `streaming.domainset` (246) + `streaming.non-domain.list` (61) | `流媒体` | 307 |
| stream-hk | `stream-hk.list` | - | `港区` | 21 |
| stream-tw | `stream-tw.list` | - | `台区` | 22 |
| stream-jp | `stream-jp.list` | - | `日区` | 33 |
| stream-us | `stream-us.list` | - | `us` | 54 |
| paypal | `paypal.list` | `paypal.domainset` (246) + `paypal.non-domain.list` (2) | `自动` | 248 |
| global | `global.list` | `global.domainset` (1266) + `global.non-domain.list` (10) | `Proxy` | 1276 |
