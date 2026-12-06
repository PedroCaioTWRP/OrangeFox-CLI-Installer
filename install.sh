#!/data/data/com.termux/files/usr/bin/bash
set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
BIN_DIR="${PREFIX:-$HOME/.local}/bin"
BASHRC="$HOME/.bashrc"

mkdir -p "$BIN_DIR"

if ! command -v python >/dev/null 2>&1; then
    echo "ERRO: Python não encontrado."
    exit 1
fi

printf '#!/data/data/com.termux/files/usr/bin/bash\nPROJECT_DIR=%q\nexec python "$PROJECT_DIR/orangefox.py" "$@"\n' "$PROJECT_DIR" > "$BIN_DIR/orangefox"

chmod +x "$BIN_DIR/orangefox"

if ! grep -qF '# >>> ORANGE FOX CLI >>>' "$BASHRC" 2>/dev/null; then
cat >> "$BASHRC" <<'FUNCTION'

# >>> ORANGE FOX CLI >>>
ORANGE() {
    if [[ "${1-}" == "FOX" ]]; then
        shift
        command orangefox "$@"
    else
        echo "Use: ORANGE FOX"
        return 2
    fi
}
# <<< ORANGE FOX CLI <<<
FUNCTION
fi

echo "OrangeFox CLI instalado!"
echo "Reabra o Termux ou execute: source ~/.bashrc"
echo "Depois digite: ORANGE FOX"
