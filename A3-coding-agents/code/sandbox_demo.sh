#!/bin/sh
# What a coding-agent sandbox allows. Needs the Codex CLI (npm i -g @openai/codex), Linux or macOS.
# No sign-in is needed: this runs a plain shell command inside Codex's sandbox, with no model involved.
TEST='echo hi > inside.txt && echo wrote-inside;
      (echo x > "$HOME/outside.txt" && echo wrote-outside) 2>&1;
      (curl -s -m 5 https://pypi.org >/dev/null && echo net-ok) || echo net-blocked'
mkdir -p sandbox-test && cd sandbox-test
echo "== default profile (read-only)";  codex sandbox -- sh -c "$TEST"
echo "== :workspace profile";           codex sandbox -P :workspace -- sh -c "$TEST"
