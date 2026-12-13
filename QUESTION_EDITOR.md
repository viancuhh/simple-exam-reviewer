# Reviewer ni vianca XD!!! — Version 1.8C

## Question editor
Open an Exam Set → Overview → Edit questions. Search by number, question text or answer. Select individual questions to edit, copy, move up/down, add or remove choices, and choose the correct option. Select questions for bulk removal or JSON export. The list displays 30 questions per page. Save each edit to the draft, then publish the new edition to save it to the library. Closing an unpublished changed draft requires confirmation; drafts are not persisted across reloads.

## Safe editions
An owner's publication creates an immutable new exam ID and archives the predecessor locally. The original questions, session IDs, progress, and answer mappings remain unchanged. The cloud sync uploads/verifies the successor before archiving the predecessor online. If another user's set is edited, a shared revised copy is created instead; the source stays active. The original importer may replace a set. New reviews use the revised set; old sessions are accessible in My reviews and from Previous edition. Ranks and accuracy are calculated separately for each edition. Personal totals may count questions once per edition, even if their wording did not change. Simultaneous revisions may coexist as separate editions rather than overwriting either version. Online publication uses existing sync and existing cloud size limits. Old editions consume storage to preserve history.

## Deploy (Hosting only)
Export a full library backup and Sync now in the existing application. Download this ZIP to Downloads. In PowerShell:

```powershell
$ErrorActionPreference = 'Stop'
cd "$env:USERPROFILE\Offline-Exam-Reviewer"
$release = Join-Path $env:TEMP ("Reviewer-v1.8C-" + (Get-Date -Format yyyyMMdd-HHmmss))
Expand-Archive -LiteralPath "$env:USERPROFILE\Downloads\Reviewer_ni_vianca_v1.8C.zip" -DestinationPath $release
$backup = ".\baseline\before-v1.8C-$(Get-Date -Format yyyyMMdd-HHmmss)"
New-Item -ItemType Directory -Path $backup -Force | Out-Null
Copy-Item ".\public\index.html" "$backup\index.html"
Copy-Item "$release\public\index.html" ".\public\index.html" -Force
firebase deploy --only hosting --project REVIEWER_PROJECT_ID_PLACEHOLDER
if ($LASTEXITCODE -ne 0) { throw 'Hosting deployment failed.' }
```

Refresh the site on all devices. No Firebase rules or configuration changes are needed. The release carries the prior rules/configuration unchanged for reference. Do not deploy older versions after publishing revised sets unless necessary; export a backup first. Older builds do not display edition links but still understand archived exam records and their stored question content.

## Acceptance
Try a disposable exam first: start a review, edit a question and answer, publish, resume the old session from My reviews, start a fresh review, sync, and check another device. The old session must keep its old correct answer. For a non-owner edit, verify a new shared copy appears and the old set remains. Test import counts, avatar display and PDF export as well.

## Tests and limits
See tests/v18c-*.txt for this release's actual outputs. Chromium tests use simulated browser storage and a mocked Firestore backend. Targeted editor tests (10 local groups and 5 cloud groups) completed with exit code 0, as did the existing local, statistics and PDF suites. Dashboard and avatar suites reported passing assertions. Full simulated cloud suite reported 27 passing assertions; combined process timed out during shutdown. No live Firebase or physical device testing was performed. No live data was modified in this environment.
