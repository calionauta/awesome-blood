# Contributing to awesome-blood

Thanks for helping map the [Blood](https://github.com/anomalyco/blood)
ecosystem — the language AI agents write. This index is maintained for
both humans and agents: [`index.yaml`](index.yaml) is the machine-readable
source of truth, and `README.md` / `README.zh-CN.md` are rendered from it.

## Before you open a PR: you may already be indexed

An automated sync runs **twice a day (08:00 and 18:00 Asia/Shanghai)**
plus a daily GitHub Actions run. It scans the blood.supply registry,
GitHub topics (`blood-lang`, `blood-language`, `blood`), `package.blood`
code search, and every community awesome list, then classifies,
star-refreshes, and re-renders both READMEs. If your project is tagged
`blood-lang` or ships a `package.blood`, it is probably already here —
search `index.yaml` for your repo URL first. PRs that duplicate an
auto-indexed entry will be closed with thanks.

To get indexed faster, tag your repo `blood-lang` and declare your Blood
version in `package.blood` (`blood_version` / `blood_versions` /
`min_blood`) so the version classification picks you up.

## Adding or fixing an entry by PR

One entry per PR. Keep all three files in sync:

1. **`index.yaml`** — add the record under `packages:`:

   ```yaml
   - name: your-project
     repo: https://github.com/you/your-project
     author: you
     category: networking   # one of the 12 categories below
     description: One clean sentence, no newlines, no marketing fluff.
     description_zh: 一句干净的中文描述（没有可留空，同步时会报告待译）。
     verified: false        # true only with .blood / package.blood evidence
     sources:
     - pull-request
     stars: 0               # refreshed automatically; use the real count
     blood_versions:
     - unknown              # or the versions you explicitly declare
   ```

2. **`README.md` and `README.zh-CN.md`** — add the matching row in the
   same category section, and update the total, the category count, and
   the `unknown` count if they move. (Or run the renderer, below, and
   commit its output.)

3. **Validate before pushing:**

   ```bash
   python3 scripts/validate_index.py
   ```

   It checks schema, duplicates, categories, README sync in both
   languages, translation coverage, and that every stated count matches
   the records. CI runs the same check; a red validator means no merge.

To re-render the READMEs from `index.yaml` instead of editing by hand:

```bash
python3 scripts/sync_index.py --render-only
```

## Categories

Pick by what the project does, not by what it is written in:

`official-packages` · `standard-library-extensions` · `graphics-and-ui` ·
`networking` · `agent-infrastructure` · `data-and-databases` ·
`tools-and-package-management` · `editor-support` · `applications` ·
`games` · `learning-resources` · `community`

## CI verification and watchlist

A prioritised subset (cap 250) is compile-tested daily in CI with
`blood check` on Blood 0.0.26: Tier A mandatory (maintainer's five
packages, lestercrafton's six, trash-boy/vein, blood-instructor),
Tier B declared-version entries, Tier C verified entries by stars with
a root `package.blood` pushed within 180 days. Measured verdicts live
in `compat.yaml`, separate from declared versions; unmeasured is never
inferred. The measured layer also ingests AkashPriyadarshii's CC0
compat feed with per-record `source` / `probe_runner` attribution;
infra-error/skip never overwrites an older real verdict, and our probe
prioritises repos his rotation has not covered. Repos with no .blood / package.blood evidence (empty repos,
ecosystem-adjacent sites) sit in the `watchlist:` section of
`index.yaml`, outside the official total, and are promoted automatically
by the sync once Blood code appears.

Error handling rule: never downgrade errors (`||true`,
`continue-on-error`, catch-and-continue are rejected by the
validator). Fix probe-side causes and re-measure (clone retries,
extended timeout retry, shallowest-package.blood directory
re-selection); record repo-side configuration errors as `fail` with
`error_category` + `suggested_fix`. Verdicts from older Blood
versions are `stale`; subdir verdicts carry `scope`. The rotating
probe, stamped verdicts and CC0 feed design are credited to
AkashPriyadarshii's awesome-blood; report pages/badges are planned,
not yet shipped.

## Inclusion bar and honesty rules

- The project exists, is Blood-related, and has a README.
- `verified: true` only when `.blood` / `package.blood` evidence was
  actually checked in the repo tree — never on the author's say-so.
- `blood_versions` records explicit declarations only; anything else is
  `unknown`. Never infer a version from dates, tags, or stars.
- Descriptions are one factual sentence. No badge/table fragments, no
  newline bleed, no superlatives.
- Removal requests from project authors are honoured — open an issue or
  PR and the entry goes, with the reason recorded so the sync does not
  re-add it.

## Other ways to help

- **Correct a category or description** — same PR flow, one fix per PR.
- **Translate** — entries with an empty `description_zh` are reported on
  every sync; filling one in (and the zh README row) is a welcome PR.
- **Declare your Blood version** in your own `package.blood` — the
  classification refresh will pick it up automatically.
- **Featured spot** — want your project at the top of the index? Contact
  lnbo at [lnbo@muse.ai](mailto:lnbo@muse.ai).

Early launch incentive: **3 merged PRs = 0.5 USD** across this index and
the maintainer's five packages (blood-kit, blood-graphics, blood-net,
blood-agent, blood-pip), paid by lnbo personally at the project's
one-year mark. Only CI-passing merged PRs count; filler PRs do not.

## 参与贡献（中文摘要）

- 每天 08:00 / 18:00 自动同步全网收录，打了 `blood-lang` 标签或带
  `package.blood` 的项目大概率已被收录，先在 `index.yaml` 里搜自己的
  仓库地址，避免重复 PR。
- 手工补充：一 PR 一条，`index.yaml`、`README.md`、`README.zh-CN.md`
  三处同步，字段格式见上；`verified` 只认 .blood / package.blood
  实证，版本没声明就写 `unknown`，不许猜。
- 提交前跑 `python3 scripts/validate_index.py`，CI 同样校验。
- 作者要求移除的照办。推荐位联系 lnbo：lnbo@muse.ai。
