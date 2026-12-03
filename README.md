# GirGit
Intelligent CI risk assistant for GitHub. Trained on actual public GitHub Actions outcomes, using only previous completed runs and pre-build event/branch features. Risk is advisory; all mandatory tests run regardless. Insufficient history triggers extra tests rather than a fake percentage.
## Open-source foundation
Adapted the pre-build RandomForest approach from https://github.com/lnm8910/build-prediction-ci-cd (MIT; authors Amit Rangari, Lalit Narayan Mishra, Sandesh Nagrare, Saroj Kumar Nayak). Upstream is cloned separately; retained license in UPSTREAM-LICENSE. Our feature extraction, extension and CI integration are new. We do not claim the upstream accuracy or dataset.
## Run
collect.py fetches public GitHub history (GitHub CLI authenticated normally); train.py trains chronological split, records MLflow, exports model/card; pytest checks model and shopping cart. Browser extension reads actual status for public repos only; private repository check is local. GitHub workflow uses trained model to recommend extra regression tests, with mandatory tests always blocking faulty release. Hosted demo is separate from RetainOps.
