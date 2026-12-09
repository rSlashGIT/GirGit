# GirGit — ML-assisted CI/CD
GirGit predicts build risk from historical GitHub Actions outcomes and recommends additional regression testing. It does not replace code tests or reviewer approval. The Chrome extension displays risk directly on public pull requests. The cloud application is designed for GitHub Pages, with browser inference using the same trained Random Forest as Python CI; no PC, tunnel, API token, or paid inference service is needed at runtime.

## Workflow
```
feature/* -> pull request -> dev -> approved pull request -> main
    CI: pre-build risk -> mandatory code/ML tests -> adaptive regression
    CD: exact approved main commit -> tested site artifact -> GitHub Pages
```
The CI job also builds and smoke-tests an isolated Docker shopping-cart sample. That Docker job is **not** production hosting: the production application is the ML dashboard, deployed by GitHub Actions. The release JSON identifies the exact build commit. Direct or unapproved pushes cannot pass the release guard.

## Local build and test
Python 3.12 and Node.js 22+ are required.
```sh
python -m pip install -r requirements.txt
python -m pytest -q
node --test shared/risk.test.mjs
python scripts/build_site.py
python -m http.server 8000 --directory dist
```
Open http://localhost:8000/ and load `dist/extension` as an unpacked Chrome extension. Public GitHub API rate limits apply. Never send private repository data, code or credentials to GirGit. The older FastAPI demonstration code is retained for provenance but is not required for cloud delivery.

## MLOps evidence
2,097 raw public runs from 8 repositories; 1,796 labelled rows; chronological 60/20/20 split. The tracked model card documents held-out performance, model hash, data hash, feature importance and MLflow run. The validation suite recalculates held-out metrics and compares exported browser tree predictions to the original Python model across the 360 test rows. The model score is uncalibrated and advisory; failure recall and precision are reported alongside accuracy. Current and future CI outcomes are excluded from prediction inputs. Less than 3 prior completed runs triggers extra tests.

The training scripts and DVC metadata are retained. The training environment additionally needs pandas and MLflow, and the raw data is retrieved with collect.py; training is not necessary during every PR.

## Open-source foundation
Adapted the pre-build RandomForest approach from https://github.com/lnm8910/build-prediction-ci-cd (MIT; Amit Rangari, Lalit Narayan Mishra, Sandesh Nagrare, Saroj Kumar Nayak). See UPSTREAM-LICENSE. Our feature extraction, training dataset, extension, CI integration and browser model export are new. We do not claim the upstream accuracy or dataset.
