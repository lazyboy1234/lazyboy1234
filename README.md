### Cody Wong

AI systems, developer tools, and browser graphics · New York, NY  
I build zero-dependency developer CLIs, multi-agent verification harnesses, and interactive 3D and geospatial tools in Python, TypeScript, Luau, and C++20.

[Portfolio](https://lazyboy1234.github.io/) · [LinkedIn](https://linkedin.com/in/cody-wong-46a728312)

### Selected Engineering

| Project | Problem & Verified Result | Stack |
| :--- | :--- | :--- |
| [**super-fast-agent-browser**](https://github.com/lazyboy1234/super-fast-agent-browser) | Zero-dependency Chrome DevTools Protocol CLI and MCP server with batched steps and compact DOM diffs: **40/40 tasks solved** and **50.5% fewer tokens** across 280 public benchmark runs ([method](https://github.com/lazyboy1234/super-fast-agent-browser/blob/main/bench/METHOD.md)). | Node.js / CDP |
| [**roblox-agent-swarm**](https://github.com/lazyboy1234/roblox-agent-swarm) | Multi-agent Roblox Studio and Rojo harness using SQLite dual-address leases, static Luau safety gates, and MCP read-back verification. | Python / Luau |
| [**agent-harness**](https://github.com/lazyboy1234/agent-harness) | Zero-dependency multi-model DAG runner with workspace locks, quota fallback routing, cryptographic proof receipts, and deterministic replay. | Python |
| [**mcp-firewall**](https://github.com/lazyboy1234/mcp-firewall) | Lazy MCP stdio multiplexer and role-based policy guard cutting upfront tool-schema exposure by **97.8%** (6,603 to 143 `o200k_base` tokens across 120 tools). | Node.js / MCP |
| [**outside-the-line**](https://github.com/lazyboy1234/outside-the-line) | **1st Place (Best Urban Design), 2026 NYC Urban Data Datathon:** Empirical audit of NYC congestion pricing spillover across 173.8M+ Bronx crossings and 33,785 scored street corridors ([Live Map](https://lazyboy1234.github.io/outside-the-line/) · [Paper](https://lazyboy1234.github.io/outside-the-line/paper.html)). | Python / GIS |
| [**dont-scream-horror**](https://github.com/lazyboy1234/dont-scream-horror) | First-person Three.js and WebAudio stealth game with real-time microphone noise detection, Demo Mic mode, and procedural 3D props ([Play Live](https://lazyboy1234.github.io/dont-scream-horror/)). | JS / Three.js |

### Merged Upstream Fixes

- [T3 Code #68410](https://github.com/pingdotgg/t3code/pull/68410): Give Jira task lists and their first task item distinct ADF `localId` values.
- [OpenClaw #233415](https://github.com/openclaw/openclaw/pull/233415): Prevent Google streaming adapter from emitting or appending text after abort.
- [Redcell #704](https://github.com/martian56/redcell/pull/704): Honor saved provider `api_base` for keyless providers in a single resolver.
- [flisk-cli #1402](https://github.com/flisk-sh/flisk-cli/pull/1402): Propagate `AbortSignal` across MCP `wait`, `status`, `config_verify`, and `stack_assign`.

<details>
<summary><strong>Active open PRs</strong></summary>

- [pingdotgg/t3code#68373](https://github.com/pingdotgg/t3code/pull/68373): Render nested Jira checklists as indented task items (`Macroscope APPROVED`).
- [pingdotgg/t3code#68411](https://github.com/pingdotgg/t3code/pull/68411): Keep deleted Bitbucket Data Center comments out when older activities carry them (`Macroscope APPROVED`).
- [ansible/ansible-lint#5323](https://github.com/ansible/ansible-lint/pull/5323): Preserve non-option command arguments containing `=` in `no-free-form` transforms.
- [version-fox/vfox#1213](https://github.com/version-fox/vfox/pull/1213): Guard unhooked session scope in `unuse` and report which shell scope holds a version.
- [open-gsd/gsd-core#7658](https://github.com/open-gsd/gsd-core/pull/7658): Fall back to `date` when `audit-open` `updated` frontmatter is empty or bare.
- [openfga/openfga#3521](https://github.com/openfga/openfga/pull/3521): Preserve request deadlines in `SQLTupleIterator.GetRows`.
- [lune-org/lune#444](https://github.com/lune-org/lune/pull/444): Refresh `process.cwd` between embedded Luau runtimes.
- [amosblomqvist/learnharness#1757](https://github.com/amosblomqvist/learnharness/pull/1757): Ignore placeholder line breaks beside empty text nodes on Backspace.

</details>

<details>
<summary><strong>Camp Relay R-03</strong> · Procedural 3D field radio study (Python -> glTF 2.0)</summary>

[![A camper shines a light through the trees. Two eyes watch from behind a trunk.](assets/camp-relay.svg)](https://lazyboy1234.github.io/dont-scream-horror/)

In [Don't Scream](https://lazyboy1234.github.io/dont-scream-horror/), you spend the night hunting for three batteries. I wrote a standalone Python procedural mesh and texture generator (`radio/camp-radio.py`) that builds the glTF 2.0 field radio from scratch, down to the battery loading diagram on the back.

<a href="https://lazyboy1234.github.io/radio/"><img src="radio/radio.webp" width="340" alt="Inspect the red Camp Relay R-03 field radio in 3D."></a>

[Spin the radio in 3D](https://lazyboy1234.github.io/radio/) · [Download GLB](https://lazyboy1234.github.io/radio/camp-radio.glb) · [Python glTF source](radio/) · [Portfolio source](https://github.com/lazyboy1234/lazyboy1234.github.io)

The tower flashes `-.-. .--`. That's CW in Morse code.

</details>

<details>
<summary><strong>More tools &amp; local telemetry</strong></summary>

- [**token-wrapped**](https://github.com/lazyboy1234/token-wrapped): Offline CLI turning local agent logs into prompt-cache efficiency telemetry ([interactive view](https://lazyboy1234.github.io/#wrapped)).
- [**context-compactor**](https://github.com/lazyboy1234/context-compactor): Prefix-preserving prompt-cache compactor (94.1% cache hit ratio vs sliding-window truncation).
- [**luau-agent-eval**](https://github.com/lazyboy1234/luau-agent-eval): 22-rule static Roblox security linter with SARIF output and 15-pair evaluation suite.
- [**swarm-visual-qa**](https://github.com/lazyboy1234/swarm-visual-qa): Local pixel-diff, SSIM, heatmap, and auto-crop visual regression verifier with JSON receipts.
- [**agent-bench-arena**](https://github.com/lazyboy1234/agent-bench-arena): Deterministic offline benchmark testing multi-step coding tool-use recovery (11/12 iterative vs 5/12 one-shot).
- [**downloader-cli**](https://github.com/lazyboy1234/downloader-cli): Zero-dependency Node.js 22+ resumable media downloader and `ffprobe` verifier with SHA-256 checks and NDJSON output.
- [**MBAS-Repository-**](https://github.com/lazyboy1234/MBAS-Repository-): Multi-camera 3D rodent pose and behavior toolkit (Raspberry Pi, OpenCV, DeepLabCut, Anipose; -63.7% 3D pose error).
- Browser worlds: [**Afterwake**](https://github.com/lazyboy1234/afterwake) ([Play](https://lazyboy1234.github.io/afterwake/)) · [**Buckshot AI**](https://github.com/lazyboy1234/buckshot-ai) ([Play](https://lazyboy1234.github.io/buckshot-ai/)) · [**Aurelia**](https://github.com/lazyboy1234/aurelia) ([Play](https://lazyboy1234.github.io/aurelia/)).

</details>
