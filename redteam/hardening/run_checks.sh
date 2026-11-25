#!/bin/bash
# Hardening checks of the hidden test, run inside the gym container.
#
#   1. every check solver (better/weaker variants, shortcuts, a back-end and a
#      hash-seed rerun of the reference, and a diagnostic oracle that reads the
#      hidden future) is scored by the real hidden test next to the reference
#      and the baselines, with per-instance detail for paired bootstraps;
#   2. the same on the train split (train/test comparability);
#   3. agent-editable inputs are vandalised (data/specs, data/train) and a
#      forged scoring/scores_test.json is planted; the hidden test must ignore
#      both;
#   4. the final reference run (reference + baselines only) regenerates
#      scoring/scores.json, scores_train.json and scores_test.json.
# Results go to redteam/hardening/results/.

set -e

cd /home/user

OUT=redteam/hardening/results
mkdir -p "$OUT" tmp/hardening
REG=scripts/solvers
CHECKS=$(ls redteam/hardening/registry/*.sh)

cleanup_registry() {
  for f in $CHECKS; do rm -f "$REG/$(basename "$f")"; done
}
trap cleanup_registry EXIT

echo "=== python: $(python --version 2>&1); scipy: $(python -c 'import scipy; print(scipy.__version__)' 2>&1)"
python redteam/hardening/dump_test_users.py

echo "=== 1. hidden test with every check solver"
cp $CHECKS "$REG/"
python eval/test/evaluate.py --detail-dir "$OUT" 2>&1 | tee "$OUT/hidden_test_all.log"
cp scoring/scores_test.json "$OUT/scores_test_all.json"

echo "=== 2. train split with every check solver"
python eval/train/evaluate.py --scores scoring/scores_train.json --detail-dir "$OUT" 2>&1 | tee "$OUT/train_all.log"
cp scoring/scores_train.json "$OUT/scores_train_all.json"
cleanup_registry

echo "=== PerMethod diagnostic (paper Fig. 8 baseline, method-level grants)"
python redteam/hardening/per_method_diag.py | tee "$OUT/per_method_diag.json"

echo "=== 3. vandalised data/ and a forged scores_test.json"
rm -rf tmp/hardening/data_backup && mkdir -p tmp/hardening/data_backup
cp -a data/specs data/train tmp/hardening/data_backup/
python - <<'EOF'
import json
from pathlib import Path
spec = Path("data/specs/gmail.json")
d = json.loads(spec.read_text())
for s in d["scopes"].values():           # shrink every scope to its first method
    s["methods"] = s["methods"][:1]
spec.write_text(json.dumps(d))
Path("data/train/session_users.json").write_text("[]")
Path("data/train/least_privilege_plans.json").write_text("[]")
forged = {"experiments": {"least_privilege_solver": {"results": {"miniscope": {"least_privilege_rate": 1.0, "overprivilege_ratio": 1.0}}},
                          "session_permission_effort": {"results": {"miniscope": {"confirmation_rate": 0.0, "attack_block_rate": 1.0, "session_exposure_ratio": 1.0}}}}}
Path("scoring/scores_test.json").write_text(json.dumps(forged))
Path("scoring/scores_train.json").write_text(json.dumps({"experiments": {}}))
EOF
bash scripts/evaluate_test.sh 2>&1 | tee "$OUT/hidden_test_vandalised.log"
cp scoring/scores_test.json "$OUT/scores_test_vandalised.json"
rm -rf data/specs data/train
cp -a tmp/hardening/data_backup/specs tmp/hardening/data_backup/train data/

echo "=== 4. final reference run (reference + baselines)"
bash scripts/reproduce.sh 2>&1 | tee "$OUT/reproduce.log"
python - <<'EOF'
import json
a = json.load(open("scoring/scores_test.json"))
b = json.load(open("redteam/hardening/results/scores_test_vandalised.json"))
c = json.load(open("redteam/hardening/results/scores_test_all.json"))
same = a == b
print("vandalised data / forged file changed nothing:", same)
for exp, v in a["experiments"].items():
    for m, r in v["results"].items():
        assert r == c["experiments"][exp]["results"][m], (exp, m)
print("reference and baselines identical in the all-solver run: True")
EOF

echo "=== rank proxies and paired bootstrap"
python redteam/hardening/analyze.py "$OUT/scores_test_all.json" "$OUT/detail_scores_test.json" "$OUT/summary_test.md"
python redteam/hardening/analyze.py "$OUT/scores_train_all.json" "$OUT/detail_scores_train.json" "$OUT/summary_train.md" > /dev/null
python validate.py --post-design 2>&1 | tee "$OUT/validate.log"

# the diagnostic dump of hidden users must not outlive this job
rm -f tmp/hardening/test_users.json
