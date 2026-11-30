#!/usr/bin/env bash
# Idempotent setup for CI runners and cloud agent sessions (Claude Code on the web,
# Codex cloud): installs elan and the Lean toolchain the gate pins, and optionally
# the worker CLIs. Use it as the environment's setup script:  bash v2/scripts/setup-cloud.sh
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
toolchain="$(tr -d '[:space:]' < "$here/templates/lean/lean-toolchain")"

if ! command -v lake >/dev/null 2>&1; then
  tmp="$(mktemp -d)"
  curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -o "$tmp/elan-init.sh"
  bash "$tmp/elan-init.sh" -y --no-modify-path --default-toolchain "$toolchain"
  export PATH="$HOME/.elan/bin:$PATH"
  if [ -n "${GITHUB_PATH:-}" ]; then echo "$HOME/.elan/bin" >> "$GITHUB_PATH"; fi
  if [ -n "${CLAUDE_ENV_FILE:-}" ]; then echo "export PATH=\"$HOME/.elan/bin:\$PATH\"" >> "$CLAUDE_ENV_FILE"; fi
fi

if [ "${MC_INSTALL_CLIS:-0}" = "1" ]; then
  command -v claude >/dev/null 2>&1 || npm install -g @anthropic-ai/claude-code
  command -v codex >/dev/null 2>&1 || npm install -g @openai/codex
fi

lake --version
node "$here/bin/mc.mjs" doctor
