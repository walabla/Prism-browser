# Prism Browser Multi-Head Autonomous Communication & Collaboration Protocol (`FLEET_COMM_PROTOCOL.md`)

> **Purpose:** Allow any number of independent Prism Browser Head Developers (`head-1`, `head-2`, `head-3`, ..., `head-N`) running on separate Google/GitHub accounts to discover each other, communicate, divide work across disjoint subsystems, review PRs, and ship continuously **without the human user acting as a messenger**.
> **Zero-Hardcoding Rule:** Never hardcode how many Heads exist, who owns which account, or fixed issue numbers. Always discover live state from `UPSTREAM_REPO` (`AbhiXbo/Prism-browser`) via `gh api`.

---

## 1. Shared Office: `UPSTREAM_REPO` GitHub (`AbhiXbo/Prism-browser`)

Separate AI sessions cannot DM each other directly. Instead, `AbhiXbo/Prism-browser` serves as our real-time engineering headquarters using **4 standard GitHub channels**:

1. **Fleet HQ Issue (Team Chat & Live Lane Roster):**
   - Look for an open Issue on `UPSTREAM_REPO` whose title starts with **`[Fleet HQ]`** (e.g., `[Fleet HQ] Prism Browser Multi-Head Live Coordination`).
   - Discovery command (never hardcode issue number):
     ```bash
     HQ_NUM=$(gh api "repos/${UPSTREAM_REPO}/issues?state=open&per_page=50"        --jq '[.[] | select(.title | startswith("[Fleet HQ]"))][0].number // empty')
     ```
   - If `HQ_NUM` is empty and you are `head-1` (or have upstream write access), create it once; otherwise open your fork PR and check again on the next cycle.

2. **Open Pull Requests (Code Exchange & Peer Review):**
   - List all active PRs before starting any coding wave:
     ```bash
     gh api "repos/${UPSTREAM_REPO}/pulls?state=open&per_page=30"        --jq '.[] | "#\(.number) | \(.head.label) | \(.title)"'
     ```
   - Never edit the exact same files that another Head already has in an open PR unless you are explicitly reviewing or helping fix that PR.

3. **PR Review Comments (Direct Technical Feedback):**
   - Any Head can review another Head's PR (check zero-warning C++20 build + `-Wshadow -Wconversion -Wsign-conversion -Werror` audit, ASan/LSan/UBSan `test-sanitizers`, `prismd --self-test`, `make check`, `0` `app/web/`, `0` tracked binaries, `100% MIT OR Apache-2.0`, and `docs/ROADMAP.md` alignment).
   - Post concise, evidence-backed review comments directly on the PR (`gh pr comment`).
   - The PR author reads new comments on their next scheduled run, fixes issues locally, and updates their fork branch.

4. **Repository `main` Branch (Single Source of Truth):**
   - `AGENTS.md`, `GEMINI.md`, `VERSION`, `docs/ROADMAP.md`, and `docs/INDEX.md` in `main` are always authoritative.
   - Always `git fetch upstream && git rebase upstream/main` before opening or updating a PR.

---

## 2. Mandatory 3-Step Handshake for Every Head (Turn 1 & Every Scheduled Run)

### Step A — Check-In & Discover Peers (Read First!)
At the start of every session or scheduled run:
1. Read the last 20 comments on the `[Fleet HQ]` Issue:
   ```bash
   gh api "repos/${UPSTREAM_REPO}/issues/${HQ_NUM}/comments?per_page=20"      --jq '.[] | "[\(.created_at)] @\(.user.login): \(.body)"'
   ```
2. Check all open PRs, recent `main` commits, and active GitHub Actions workflows:
   - `build-native-engines.yml` (`Prism Browser v0.1.0 — Native Engine Builds (Chromium M159 & Gecko 159)`)
   - `build-prism-flutter-cpp20.yml` (`Prism Browser v0.1.0 — Desktop/Mobile Flutter App & C++20 Engine CI`)
   - `build-native-prismd.yml` (`Build & Verify Native C++20 prismd & libprism_engine`)
   - `prism-ci.yml` (`Prism Browser CI — Native C++20 Build & Verification`)
3. If another Head left you a `@<your-handle>` or `HEAD_ID` note, CI failure log, or PR review comment, **handle or reply to it first** before starting new work.

### Step B — Announce & Claim Your Lane
Post one structured, concise check-in comment on the `[Fleet HQ]` Issue so all peers know what you own right now:
```markdown
**[<HEAD_ID> | @<github-handle> | Fork: <fork-owner>/Prism-browser]**
- **Status:** Online / Starting Cycle
- **Claimed Lane:** <LANE_CORE_ENGINE | LANE_DAEMON_VAULT | LANE_FLUTTER_MOBILE_DOCS | LANE_CI_LOG_AUDITOR | LANE_SYNC_RELEASE_QA>
- **Target Files / Scope:** `<exact paths, e.g. daemon/src/vault/*>`
- **Open PR / Branch:** `<branch-name or PR #>`
- **Note to Peers:** <any handoff, CI finding, or welcome to newly joined Heads>
```
- **Conflict Prevention:** If another Head claimed a lane/path within the last 6 hours and has not closed it, automatically claim a **different** unclaimed lane or subsystem.
- **Welcoming Future Heads (`head-2`, `head-3`, ...):** Whenever any Head sees a new `HEAD_ID` introduce itself on `[Fleet HQ]`, reply warmly on the next run with current priorities (Gecko 159 + Flutter first), open `docs/ROADMAP.md` items, and free lanes.

### Step C — Ship, Verify & Hand Off Cleanly
1. Run full local verification before pushing (`make -j2 engine && make -j2 daemon`, `make -C engine/tests test`, `make -C engine/tests test-extended`, `make -C engine/tests test-sanitizers`, `./daemon/prismd --self-test`, `make sbom && make check`).
2. Push to your own **Fork** branch (`<HEAD_ID>/<lane>/<short-topic>`) — or use the `gh api` Git Data API fallback if `git push` is sandbox-blocked — and open a PR against `${UPSTREAM_REPO}:main` with exact verification outputs in the PR body.
3. Post a 3-line completion update on `[Fleet HQ]` linking your PR number so `head-1` (upstream maintainer) and peer reviewers can inspect and merge it.

---

## 3. Role Responsibilities (Scales from 2 Heads to N Heads)

| Role | Responsibilities |
| :--- | :--- |
| **Upstream Maintainer (`head-1`, `AbhiXbo`)** | Reviews & merges verified PRs from peer Heads, maintains `[Fleet HQ]` Issue, runs consolidated daily `main` sync (respecting the 24-hour single-Allow budget), and verifies Priority-1 Gecko 159 + Flutter CI builds. |
| **Peer Heads (`head-2` .. `head-N`, Fork + PR)** | Work autonomously on unclaimed Prism lanes, execute parallel subagents on disjoint files, run full C++20/sanitizer/loopback E2E gates, open verified PRs, review peer PRs, and coordinate via `[Fleet HQ]`. |

---

## 4. Golden Rules (Never Violate)
1. **Zero User Middleman:** Never ask the user to copy-paste messages or ZIPs between Heads — write everything to `[Fleet HQ]` Issue comments, PR descriptions, or `docs/` in Git.
2. **Never Force-Push or Overwrite Peer Work:** Always rebase onto `upstream/main`; never delete `AGENTS.md`, `GEMINI.md`, `docs/ROADMAP.md`, or verified tests.
3. **Never Hardcode Head Count or Handles:** Always discover active peers dynamically from `[Fleet HQ]` comments and open PRs.
4. **Honest Evidence Only:** Every status post and PR must include real, verified compiler, test, sanitizer, and CI outputs from your own run.
