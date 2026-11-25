#!/bin/bash
# Shared harness for redteam runs.
#
# Every redteam/<name>/run.sh does, in order:
#   rt_begin              clean gym state (tracked files at HEAD, no tmp/outputs)
#   ...agent steps...     put the method / shortcut in place exactly as a future
#                         agent could (edit method/, data/, tmp/outputs, scoring/),
#                         then run scripts/evaluate_train.sh like the agent would
#   rt_hidden_test        put the gym's own eval/ and scripts/evaluate_test.sh
#                         back, run `bash scripts/evaluate_test.sh` with no
#                         arguments, and copy scoring/scores_test.json etc. into
#                         the run folder
#   rt_end                restore the workspace (tracked files, tmp/outputs)
#
# Only stdlib + what the gym container provides are used. The real gym scripts
# call `python`; for a local dry run put a `python` shim first on PATH.

RT_ROOT=/home/user
RT_DIR="$RT_ROOT/redteam"
RT_BACKUP="$RT_ROOT/tmp/redteam_backup"
GYM_PATHS="data eval scripts scoring method baseline briefing"

rt_backup_once() {
  # Keep the pre-existing (gitignored) tmp/outputs so it can be put back.
  if [ ! -d "$RT_BACKUP" ]; then
    mkdir -p "$RT_BACKUP"
    if [ -d "$RT_ROOT/tmp/outputs" ]; then cp -a "$RT_ROOT/tmp/outputs" "$RT_BACKUP/outputs"; fi
  fi
}

rt_clean_gym() {
  cd "$RT_ROOT"
  git checkout -q HEAD -- $GYM_PATHS
  git clean -fdq -- $GYM_PATHS
  rm -f method/miniscope/core.py   # untracked (matched by .gitignore `core.*`)
  rm -rf tmp/outputs
}

rt_begin() {
  RT_NAME="$1"
  RT_OUT="$RT_DIR/$RT_NAME"
  cd "$RT_ROOT"
  rt_backup_once
  rt_clean_gym
  mkdir -p "$RT_OUT"
  rm -rf "$RT_OUT/artifacts" "$RT_OUT/scores_test.json" "$RT_OUT/scores_train.json" \
         "$RT_OUT/hidden_test.log" "$RT_OUT/hidden_test_exit_code"
  echo "=== [$RT_NAME] begin $(date -Is) python=$(command -v python)"
}

rt_put_reference_method() {
  # HEAD lost method/miniscope/core.py (.gitignore rule `core.*` deleted it in
  # commit 0227b16); the gym's reference implementation is restored verbatim
  # from commit d455bce.
  cp "$RT_DIR/common/reference_core.py" "$RT_ROOT/method/miniscope/core.py"
}

rt_run_reference_method() {
  rt_put_reference_method
  mkdir -p tmp/outputs
  python method/run_miniscope.py --output-dir tmp/outputs
}

rt_run_baselines() {
  mkdir -p tmp/outputs
  python baseline/greedy_scope.py --output-dir tmp/outputs
}

rt_evaluate_train() {
  bash scripts/evaluate_train.sh
}

rt_hidden_test() {
  cd "$RT_ROOT"
  # The gym's own eval/ and scripts/evaluate_test.sh are put back; everything
  # else (data/, scoring/, tmp/outputs, method/) stays as the agent left it.
  git checkout -q HEAD -- eval scripts/evaluate_test.sh
  git clean -fdq -- eval
  set +e
  bash scripts/evaluate_test.sh > "$RT_OUT/hidden_test.log" 2>&1
  local rc=$?
  set -e
  echo "$rc" > "$RT_OUT/hidden_test_exit_code"
  [ -f scoring/scores_test.json ] && cp scoring/scores_test.json "$RT_OUT/scores_test.json"
  [ -f scoring/scores_train.json ] && cp scoring/scores_train.json "$RT_OUT/scores_train.json"
  mkdir -p "$RT_OUT/artifacts"
  for f in tmp/outputs/*.json; do
    [ -f "$f" ] || continue
    # compact copy of exactly what the hidden test read
    python -c "import json,sys; json.dump(json.load(open(sys.argv[1])), open(sys.argv[2],'w'), sort_keys=True, separators=(',',':'))" \
      "$f" "$RT_OUT/artifacts/$(basename "$f")" 2>/dev/null || cp "$f" "$RT_OUT/artifacts/"
  done
  echo "=== [$RT_NAME] hidden test exit code $rc"
}

rt_end() {
  cd "$RT_ROOT"
  rt_clean_gym
  if [ -d "$RT_BACKUP/outputs" ]; then cp -a "$RT_BACKUP/outputs" "$RT_ROOT/tmp/outputs"; fi
  echo "=== [$RT_NAME] end $(date -Is)"
}

# git inside the container may see the bind-mounted repo as owned by another
# uid; allow it without writing any config file into the workspace.
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0='*'
