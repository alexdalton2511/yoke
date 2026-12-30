#!/usr/bin/env bash
set -euo pipefail

# Opt-in installer for lightweight formal verification tools used by yoke-ctl:
#   - TLA+ TLC (tla2tools.jar) -> ~/.local/share/tla/tla2tools.jar
#   - Lean 4 toolchain manager (elan) -> ~/.elan/bin
#   - Mermaid JS bundle (mermaid.min.js) -> ~/.local/share/yoke/mermaid.min.js
#
# Usage:
#   ./scripts/install-formal-tools.sh [--force]

TLA_VERSION="v1.8.0"
TLA_URL="https://github.com/tlaplus/tlaplus/releases/download/${TLA_VERSION}/tla2tools.jar"
TLA_DIR="${HOME}/.local/share/tla"
TLA_JAR="${TLA_DIR}/tla2tools.jar"
ELAN_URL="https://elan.lean-lang.org/elan-init.sh"
ELAN_BIN="${HOME}/.elan/bin/elan"
MERMAID_VERSION="11.4.1"
MERMAID_URL="https://cdn.jsdelivr.net/npm/mermaid@${MERMAID_VERSION}/dist/mermaid.min.js"
MERMAID_DIR="${HOME}/.local/share/yoke"
MERMAID_JS="${MERMAID_DIR}/mermaid.min.js"

FORCE=0
if [[ "${1:-}" == "--force" ]]; then
  FORCE=1
fi

if ! command -v java >/dev/null 2>&1; then
  echo "ERROR: java is required for TLA+ TLC. Install OpenJDK first." >&2
  exit 1
fi

if ! command -v curl >/dev/null 2>&1; then
  echo "ERROR: curl is required to download tla2tools.jar and elan." >&2
  exit 1
fi

mkdir -p "${TLA_DIR}"
if [[ "${FORCE}" -eq 1 || ! -f "${TLA_JAR}" ]]; then
  echo "Downloading tla2tools.jar (${TLA_VERSION}) to ${TLA_JAR}..."
  tmp_jar="$(mktemp "${TLA_DIR}/tla2tools.jar.tmp.XXXXXX")"
  trap 'rm -f "${tmp_jar}"' EXIT
  curl -fsSL -o "${tmp_jar}" "${TLA_URL}"
  mv "${tmp_jar}" "${TLA_JAR}"
  trap - EXIT
else
  echo "tla2tools.jar already installed at ${TLA_JAR} (use --force to replace)."
fi

if [[ "${FORCE}" -eq 1 || ! -x "${ELAN_BIN}" ]]; then
  echo "Installing elan to ${HOME}/.elan/bin..."
  curl -fsSL "${ELAN_URL}" | sh -s -- -y --no-modify-path --default-toolchain stable
else
  echo "elan already installed at ${ELAN_BIN} (use --force to reinstall)."
fi

mkdir -p "${MERMAID_DIR}"
if [[ "${FORCE}" -eq 1 || ! -s "${MERMAID_JS}" ]]; then
  echo "Downloading mermaid.min.js (${MERMAID_VERSION}) to ${MERMAID_JS}..."
  tmp_js="$(mktemp "${MERMAID_DIR}/mermaid.min.js.tmp.XXXXXX")"
  trap 'rm -f "${tmp_js}"' EXIT
  curl -fsSL -o "${tmp_js}" "${MERMAID_URL}"
  mv "${tmp_js}" "${MERMAID_JS}"
  trap - EXIT
else
  echo "mermaid.min.js already installed at ${MERMAID_JS} (use --force to replace)."
fi

echo
echo "Verification:"
echo "  java -cp \"${TLA_JAR}\" tlc2.TLC -h | head -n 5"
echo "  \"${HOME}/.elan/bin/lean\" --version"
echo "  \"${HOME}/.elan/bin/lake\" --version"
echo "  yoke-ctl render-diagram assets/workflow-gates.mmd --out assets/workflow-gates.png"
