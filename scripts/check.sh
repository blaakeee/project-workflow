#!/bin/sh
# The kit's own gate. CI runs exactly this (.github/workflows/check.yml).
set -e
cd "$(dirname "$0")/.."
fail() { echo "check: $*" >&2; exit 1; }

echo "check: guard tests"
python3 -m unittest discover -s tests -q
# The guard must also run on macOS's system Python, which is what hooks often get (L-010).
if [ -x /usr/bin/python3 ] && [ "$(command -v python3)" != /usr/bin/python3 ]; then
  /usr/bin/python3 -m unittest discover -s tests -q
fi

echo "check: JSON parses"
find . -name '*.json' -not -path './.git/*' | while read -r f; do
  python3 -c "import json,sys; json.load(open(sys.argv[1]))" "$f" || fail "bad JSON: $f"
done

echo "check: shell scripts parse"
find . -name '*.sh' -not -path './.git/*' -o -name 'pre-push' -not -path './.git/*' | while read -r f; do
  sh -n "$f" || fail "bad shell: $f"
done

echo "check: workflows pin actions to SHAs and set token permissions"
for f in .github/workflows/*.yml templates/.github/workflows/*.yml; do
  if grep -nE '^\s*-?\s*uses:' "$f" | grep -vE 'uses:\s*[^@[:space:]]+@[0-9a-f]{40}(\s|$)'; then
    fail "$f: action not pinned to a full commit SHA"
  fi
  grep -qE '^permissions:' "$f" || fail "$f: no top-level permissions block"
done

echo "check: versions agree"
v_plugin=$(python3 -c "import json; print(json.load(open('.claude-plugin/plugin.json'))['version'])")
v_market=$(python3 -c "import json; print(json.load(open('.claude-plugin/marketplace.json'))['plugins'][0]['version'])")
v_agents=$(sed -n 's/.*project-workflow v\([0-9]*\.[0-9]*\.[0-9]*\).*/\1/p' templates/AGENTS.md | head -1)
[ "$v_plugin" = "$v_market" ] && [ "$v_plugin" = "$v_agents" ] \
  || fail "versions differ: plugin $v_plugin, marketplace $v_market, templates/AGENTS.md $v_agents"

echo "check: every template placeholder is documented in the setup skill"
for p in $(grep -rhoE '\{\{[A-Z_]+\}\}' templates | sort -u); do
  grep -qF "\`$p\`" skills/project-workflow/SKILL.md || fail "$p is used in templates/ but not documented"
done

echo "check: no email addresses (this repo is public)"
if grep -rnE '[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}' --exclude-dir=.git . | grep -v 'noreply@anthropic.com'; then
  fail "email address found"
fi

echo "check: ok (v$v_plugin)"
