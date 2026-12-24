# awesome-blood

English | [简体中文](README.zh-CN.md)

A curated index of the [Blood](https://github.com/anomalyco/blood) ecosystem:
libraries, tools and learning resources for the language AI agents write.

Blood code is mostly AI-generated with little human review, so this list
favours packages that an agent can pick up and use correctly on the first
try: predictable APIs, machine-readable docs, and tests that actually run.
A machine-readable version of this index lives in [`index.yaml`](index.yaml)
for agents and for [blood-pip](https://github.com/monikalnbo/blood-pip).

> Blood is pre-alpha (0.0.22 at the time of writing). APIs may change;
> every entry below states the Blood versions it was tested on.

## Contents

- [Official resources](#official-resources)
- [Standard-library extensions](#standard-library-extensions)
- [Graphics and UI](#graphics-and-ui)
- [Networking](#networking)
- [Agent infrastructure](#agent-infrastructure)
- [Tools and package management](#tools-and-package-management)
- [Learning resources](#learning-resources)
- [Community submissions](#community-submissions)
- [Early launch incentive](#early-launch-incentive)
- [Contributing](#contributing)
- [License](#license)

## Official resources

- [anomalyco/blood](https://github.com/anomalyco/blood) — The Blood
  language itself: compiler, standard library and toolchain.
- [blood-lang.org](https://blood-lang.org) — Official website and docs.
- [Releases](https://github.com/anomalyco/blood/releases) — Toolchain
  releases (latest: v0.0.22).
- [Community packages discussion](https://github.com/anomalyco/blood/issues/4088)
  — Open issue asking where community extension packages should be listed;
  this index is the community-side answer until an official listing exists.

## Standard-library extensions

- [blood-kit](https://github.com/monikalnbo/blood-kit)
  ![CI](https://github.com/monikalnbo/blood-kit/actions/workflows/ci.yml/badge.svg)
  — General-purpose standard-library-plus: `math`, `string`, `collections`,
  `json`, `time`, `random`, `log`, `crypto`, `schema`, `test`, `eval`,
  `trace`. 92 tests, zero dependencies beyond `std`, tested on Blood
  0.0.21 / 0.0.22 (CI matrix).
  Install: `blood pkg add github:monikalnbo/blood-kit@v0.1.0`
  or `blood-pip install blood_kit --target my-app`.

## Graphics and UI

- [blood-graphics](https://github.com/monikalnbo/blood-graphics)
  ![CI](https://github.com/monikalnbo/blood-graphics/actions/workflows/ci.yml/badge.svg)
  — Software graphics: framebuffer `render`, 3D `model` with OBJ export,
  Qt-style `ui` rendered to images. Headless-first, so agents can verify
  output in tests. 17 tests, tested on Blood 0.0.21 / 0.0.22 (CI matrix).
  Honest limits: no native window or event loop yet.
  Install: `blood pkg add github:monikalnbo/blood-graphics@v0.1.0`
  or `blood-pip install blood_graphics --target my-app`.

## Networking

- [blood-net](https://github.com/monikalnbo/blood-net)
  ![CI](https://github.com/monikalnbo/blood-net/actions/workflows/ci.yml/badge.svg)
  — Networking and protocol layers: `http` server/client, `mcp`
  (Model Context Protocol) codec, OpenAI-compatible `llm` protocol layer.
  Protocol layers are pure and testable offline; no real API keys needed.
  22 tests, tested on Blood 0.0.21 / 0.0.22 (CI matrix).
  Install: `blood pkg add github:monikalnbo/blood-net@v0.1.0`
  or `blood-pip install blood_net --target my-app`.

## Agent infrastructure

- [blood-agent](https://github.com/monikalnbo/blood-agent)
  ![CI](https://github.com/monikalnbo/blood-agent/actions/workflows/ci.yml/badge.svg)
  — Application-layer building blocks for agents written in Blood: `agent`
  loop, `tools` registry, `memory`, `rag` retrieval, DAG `workflow`.
  38 tests, tested on Blood 0.0.21 / 0.0.22 (CI matrix).
  Install: `blood pkg add github:monikalnbo/blood-agent@v0.1.0`
  or `blood-pip install blood_agent --target my-app`.

## Tools and package management

- [blood-pip](https://github.com/monikalnbo/blood-pip)
  ![CI](https://github.com/monikalnbo/blood-pip/actions/workflows/ci.yml/badge.svg)
  — A pip-shaped package manager for Blood ecosystem packages: local index,
  one-command install into `vendor/`, automatic wiring into
  `package.blood` + `workspace.blood`. The tool itself is Python (build
  tooling, like a bootstrapper); the libraries it installs are pure Blood.
  Usage: `python3 blood_pip.py install blood_kit --target my-app`.

## Learning resources

- [Blood documentation](https://blood-lang.org) — Language reference and
  guides from the official site.
- Each package above ships `AGENTS.md` / `llms.txt` and a `manifest.json`
  so an agent can learn its API without guessing.

## Community submissions

No community entries yet — this section is where yours goes. If you have
built a Blood package, tool or resource, open a PR (see
[Contributing](#contributing)). Entries are mirrored into
[`index.yaml`](index.yaml) so agents and blood-pip can consume them.

## Early launch incentive

As an early launch incentive for the Blood ecosystem: **3 merged PRs =
0.5 USD**. PRs across the five packages above (and this index) count
together; only PRs that pass CI and get merged count — drive-by or
filler PRs do not. Rewards are paid out by the maintainer (lnbo)
personally at the project's one-year mark. Once you qualify, email
3874471438@qq.com to arrange payment privately; do not post payment
details in PRs or issues.

## Contributing

Additions and corrections are welcome via pull request.

**Listing criteria** — an entry must:

1. Actually run on a stated Blood version (say which; CI is a plus).
2. Ship tests (`blood test` or equivalent) that pass.
3. Have a complete README: what it does, install command, one copyable
   example, and honest limits.

**PR format:**

- One entry per PR.
- Add the entry to the matching category in both `README.md` and
  `README.zh-CN.md`, in the same format as existing entries:
  name (link), CI badge if any, one-to-three sentence description,
  test count, tested Blood versions, install command.
- Add the same entry to `index.yaml` (name, repo, category, modules,
  version) — CI validates the JSON and link formats.
- Alphabetical order within a category.

## License

APACHENC-1.0 (Apache License 2.0 + NO CLAUDE exclusion), source-available.
See [LICENSE](LICENSE). This is not an OSI open-source license and not
Apache 2.0 alone; do not represent it as either.
