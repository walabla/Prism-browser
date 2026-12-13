# Prism Browser Multi-Head Lane Registry (`v0.1.0-alpha.90`)

Each Head claims **ONE** unclaimed lane on the `[Fleet HQ]` Issue to keep Pull Requests strictly conflict-free across the locked 2-Layer Native architecture:

| Lane ID | Scope & Directories | Typical Focus | Primary Local Gate |
| :--- | :--- | :--- | :--- |
| `LANE_CORE_ENGINE` | `engine/src_overlay/prism/`, `engine/ffi/`, `engine/gecko_patches/`, `engine/chromium_patches/`, `engine/tests/` | 35 C++20 overlay modules, 64 C-ABI symbols, Gecko 159 & Chromium M159 patches, ASan/LSan/UBSan & multi-thread stress tests | `make -j2 engine && make -C engine/tests test && make -C engine/tests test-extended && make -C engine/tests test-sanitizers` |
| `LANE_DAEMON_VAULT` | `daemon/src/{core,vault,profiles,snapshots,network,anchors,audit,privacy}/`, `daemon/tests/` | `prismd` loopback HTTP/1.1 API, E2EE vault/sync, HTTP/SOCKS5 proxy relay, SHA-256 `EngineRegistry`, atomic profile store, C++20 unit tests | `make -j2 daemon && make -C daemon/tests test && ./daemon/prismd --self-test` |
| `LANE_FLUTTER_MOBILE_DOCS` | `app/`, `docs/` | Flutter Desktop (Windows/Linux/macOS), `dart:ffi` C-ABI parity, 9 golden screenshots, Android Kotlin & iOS Companion, clean `docs/` | `make -j2 daemon && python3 tools/tests/test_prismd_flutter_api_live_e2e.py && python3 tools/tests/test_prismd_mobile_companion_live_e2e.py` |
| `LANE_CI_LOG_AUDITOR` | `.github/workflows/`, `engine/build/` (`build_prism_*.py`, `mozconfig.*`) | Daily GitHub Actions log inspection (`--allow-escape-sequences`), Gecko 159 all-platform + Drive upload fixes, Flutter CI fixes | `python3 tools/verify_patch_series.py && make check` |
| `LANE_SYNC_RELEASE_QA` | `corpus/`, `tools/`, `docs/SBOM_V010.json`, `docs/ROADMAP.md` | 410-capture hardware corpus validation, CycloneDX 1.5 SBOM, clean-room license audit, PR integration & daily `main` sync | `make sbom && make check && python3 corpus/validate_corpus.py` |

**Golden Rules:**
- Only `LANE_CI_LOG_AUDITOR` (or explicit maintainer approval) should modify `.github/workflows/`.
- Because `.gitignore` has a global `build/` rule that matches `engine/build/`, use `git add -u` when staging tracked edits under `engine/build/` (or `git add -f` for brand-new tracked files there).
- Always rebase on `upstream/main` before pushing, and never bump `VERSION` in fork PRs.
