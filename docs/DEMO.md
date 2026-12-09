# Classroom demo
1. Open the live deployment and compare its commit to the main branch.
2. Show feature/*, dev and main in GitHub.
3. Open GirGit's Chrome extension on a public PR; compare the risk signal with the actual CI result. Do not claim that risk prediction detects the code bug itself.
4. Show the failing discount regression in an isolated feature PR (never merge it).
5. Open a passing feature PR, review, merge into dev, and open dev -> main. A real team collaborator reviews the exact main PR commit.
6. Merge the approved release; GitHub Actions runs validation, checks approval, deploys Pages and verifies release.json. Refresh to show new SHA.
7. Explain model version, test-set ROC-AUC, recall, false positives, chronology, and why mandatory tests always run.

Final submission must include repository and verified public live URL. Do not describe local or preview builds as production deployments.

## Branch synchronization
Before the next release, synchronize main's merge history into dev using an ordinary reviewed feature PR. This keeps strict required checks enabled; never force-push or bypass protections. The intentional regression is PR #5; the tested checkout improvement is PR #6. Both target dev.
