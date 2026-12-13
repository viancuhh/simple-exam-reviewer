# Version 3.0 release verification

Baseline: RC2/3.3. No Spotify integration. Final runtime changes: version/cache markers and bounded retry for academic ranking refreshes when another cloud operation is active. The retry waits at most eight seconds and cancels on view, selection or profile change.

## Executed in this environment

34 of 35 distinct executable test suites returned exit code 0. One real-browser PWA suite could not start because Chromium blocked navigation to the local HTTP test server (`ERR_BLOCKED_BY_ADMINISTRATOR`). Worker lifecycle unit tests passed. The separately run admin migration planner and all 18 inline JavaScript syntax checks also passed.

| Suite | Result |
|---|---|
| `arcade314_test.py` | Pass |
| `community_test.py` | Pass |
| `daily_wisdom_test.py` | Pass |
| `editor_cloud_test.py` | Pass |
| `editor_test.py` | Pass |
| `export_test.py` | Pass |
| `fishing_alignment_test.py` | Pass |
| `import_ignore313_test.py` | Pass |
| `local_test.py` | Pass |
| `mastery_cloud_test.py` | Pass |
| `mastery_test.py` | Pass |
| `mobile30_pages_test.py` | Pass |
| `mobile30_test.py` | Pass |
| `new_cloud_test.py` | Pass |
| `new_local_test.py` | Pass |
| `pdf_prefix_test.py` | Pass |
| `personalization27_public_avatar_test.py` | Pass |
| `personalization27_test.py` | Pass |
| `planner25_cloud_test.py` | Pass |
| `planner25_schedule_test.py` | Pass |
| `planner25_test.py` | Pass |
| `presets313_test.py` | Pass |
| `pwa_test.py` | Blocked: local navigation |
| `rc23_test.py` | Pass |
| `recovery30_final_test.py` | Pass |
| `study24_cloud_test.py` | Pass |
| `study24_test.py` | Pass |
| `sw-unit-test.cjs` | Pass |
| `v211_geometry_test.py` | Pass |
| `v21_public_avatar_test.py` | Pass |
| `v22_profile_test.py` | Pass |
| `v22_timer_test.py` | Pass |
| `v22c_progress_test.py` | Pass |
| `v23_test.py` | Pass |
| `v26_test.py` | Pass |

## Findings

- Previously failing avatar assertion reproduced. Diagnostic showed a valid published ranking and no rendered result because a concurrent sync held the lock. The retry fix passed the original avatar test unchanged, including both ranking views and 48 ranking-avatar and 48 bulletin-avatar boundary combinations.
- Older calendar test selected a permanently mounted recovery dialog and expected the obsolete planner location for events. Assertions now check open dialogs and the actual Home upcoming-events section. Calendar creation/edit/delete and cross-profile visibility passed on rerun.
- Two-profile recovery test confirms isolated local profiles, checkpoints, favorites, planner data, non-mutating inspection, library restoration into a fresh test browser and independent validated Arcade/Study/Planner merge paths. Automatic checkpoint restoration remains unsupported.
- 294 mobile page cases, 126 dialog checks, 112 Arcade viewport/theme cases, 70 dashboard checks, 20 quotes on narrow screens, all 48 PDF prefix variants and a 500-question A4 export passed. Counts are assertions within the above suites, not additional suites.
- Cloud tests use a mocked Firebase-style backend. No live Firestore rules, quotas, production data or deploy operations were exercised. Real installed-PWA upgrade/offline reopening, physical mobile devices and Firestore emulator enforcement remain release acceptance gates. Firestore rules are byte-for-byte identical to RC2/3.3.
- Nickname access is intentionally informal: knowing another nickname can permit access to or edits of that profile's synchronized data. Ranking scores are client-reported and not suitable for formal assessment. Do not use this site for confidential records.
- Recovery bundles contain local personal data; keep private. Remote-only content, shared board, calendar and published presets are not included. Unfinished checkpoints can be extracted but not automatically restored.
- The deployment script has not been executed in PowerShell here; it targets both existing Firebase sites and verifies hosted version markers. No GitHub push or production deployment occurred.

The release is a complete v3.0 build, pending live acceptance, not a claim of zero defects.
