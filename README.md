# Reviewer ni vianca XD!!! (⌐⊙_⊙)

*those who know...*

A retro academic, mobile-friendly exam reviewer and study space for a small study group. Version 3.0 consolidates all accepted releases through RC2/3.3, plus the ranking refresh fix. No Spotify integration.

## Features

- Shared Exam Sets, validated imports with exact issue locations and case-sensitive choices, edition-aware editing and question search.
- Personal nickname profiles, multiple resumable academic reviews, optional timers, percentage batches, remediation and mastery.
- Compact A4 PDF export: one/two columns, adjustable typography, answer blanks, shuffled answer keys and preview.
- Favorites, custom practice, mistake notebook, swipe flashcards and spaced repetition.
- Seven Arcade games: Survival, Streak Rush, Speed Trial, Boss Battle, Memory Match, Word Guess and Study Fishing. Custom question counts, saved games, XP, achievements, friend and daily challenges and separate rankings.
- Shared calendar, upcoming exams and deadlines, personal planner, leaderboard podiums and bulletin board.
- Fourteen themes, custom colors, square controls, shared appearance presets, kaomoji avatars and twenty daily wisdom quotes.
- Offline-first local storage and optional Firebase synchronization; PWA shell caching.

## Safety and data

This is an informal nickname-based study group, not secure personal authentication or formal exam software. Anyone knowing a nickname may be able to act as that profile. Do not store sensitive records. Back up your data and keep exports private. Arcade scores and academic scores are separate.

## Documentation

See `SETUP_v3.0.md`, `RELEASE_QA.md`, `CHANGELOG.md`, and `DAILY_WISDOM_SOURCES.md`.

## Local use

Serve `public/` at the root of a local HTTP server (Python: `python -m http.server 8000 --directory public`) and visit `http://localhost:8000`. Local review works without Firebase. This source snapshot intentionally has no active Firebase project configuration. The default share-link host is a placeholder until configured.

For your own Firebase project, create a web app and enable the required authentication and Firestore services (see historical setup in the private deployment package). Save the web-app config JSON locally as `firebase-config.local.json` (not a service account). Run `python scripts/build.py --config firebase-config.local.json --site-url https://YOUR-SITE.web.app`. The generated build includes the Hosting config and rules. Review the rules and use an isolated Firebase project for testing. Do not deploy this template over an existing live project without checking its configuration.

For the current live reviewer, use the separate configured deployment ZIP.

## Tests

Linux Chromium at `/usr/bin/chromium`, Python and Node are required. `python -m pip install -r tests/requirements.txt`, then `python tests/run_final.py`. The private deployment package contains raw final execution logs. The clean repository's test fixtures are redacted. `node tests/sw-unit-test.cjs` checks worker lifecycle; `python tests/pwa_test.py` requires localhost browser access. Cloud suites simulate the backend; emulator tests require Firebase Emulator Suite and appropriate dependencies.

## Screenshots

![Home](screenshots/home-desktop.png)

![Mobile review](screenshots/review-390.png)

## Publication

See `PUBLISH_GITHUB.md`. No open-source license has been selected; choose one only if you intend to grant reuse rights.
