# GitHub publication — Version 3.0

This is a sanitized source archive, separate from the configured deployment ZIP. No repository has been modified. The connected GitHub account did not expose the reviewer repository. The account owner must grant access to the correct repository or publish from their own GitHub CLI session.

## Recommended: existing repository

1. Open the intended reviewer repository on GitHub and confirm its owner, visibility and default branch. Start private unless you explicitly choose public.
2. Clone it to a new folder. Create a release branch from its current default branch (`git switch -c release/v3.0`). Copy the extracted source archive files into that clone without overwriting `.git/`. Review existing files, particularly any previously tracked credentials or backups. `.gitignore` does not untrack files already in Git. Never force-push or rewrite history to hide secrets; rotate any actual leaked credentials.
3. Run `git status`, review the staged diff and check that the source has no active Firebase configuration, backup exports or credentials. Commit the approved files and push the branch:

```powershell
git add .
git diff --cached --stat
git commit -m "Release Reviewer ni vianca XD!!! v3.0"
git push -u origin release/v3.0
```

Open a pull request into the intended default branch, verify the acceptance checklist and merge it. After the actual final commit is on the default branch, tag and publish:

```powershell
git switch main # replace main if the repository uses a different default branch
git pull --ff-only
git tag -a v3.0 -m "Reviewer ni vianca XD!!! v3.0"
git push origin v3.0
gh release create v3.0 --verify-tag --title "Reviewer ni vianca XD!!! v3.0" --notes-file CHANGELOG.md
```

Do not attach the configured private deployment archive to a public GitHub release. GitHub is the source and release history; Firebase Hosting remains the live app.

## New repository

If the project has no repository, create an empty private GitHub repository under the correct account, extract this archive to a new local folder, then `git init -b main`, `git add .`, review staged files, `git commit -m "Release v3.0"`, `git remote add origin <your repository URL>` and `git push -u origin main`. Then tag and create the release as above.

## Before making a repository public

Review the entire history for secrets and private data. The current source snapshot contains placeholders for the Firebase web configuration, but this does not guarantee the safety of any older remote history. Firebase client keys are not service-account credentials; Firestore rules and API restrictions are the security boundary. Nickname-only access and client-reported ranking scores are intentional design limitations. Verify live rule enforcement and PWA behavior before declaring the release fully accepted. Select a license yourself; none is assumed.
