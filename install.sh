#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

REPO="https://github.com/PedroCaioTWRP/OrangeFox-CLI-Installer.git"
INSTALL_DIR="$HOME/.local/share/orangefox-cli"
BIN_DIR="${PREFIX:-$HOME/.local}/bin"
BASHRC="$HOME/.bashrc"

echo "================================"
echo "       ORANGEFOX CLI"
echo "       INSTALLER 1.1.0"
echo "================================"

for app in git python; do
    if ! command -v "$app" >/dev/null 2>&1; then
        echo "ERRO: $app não encontrado."
        echo "Execute: pkg install git python"
        exit 1
    fi
done

mkdir -p "$(dirname "$INSTALL_DIR")" "$BIN_DIR"

if [ -d "$INSTALL_DIR/.git" ]; then
    echo "[UPDATE] Atualizando OrangeFox CLI..."
    git -C "$INSTALL_DIR" pull --ff-only
elif [ -e "$INSTALL_DIR" ]; then
    echo "ERRO: diretório existente não é um repositório Git:"
    echo "$INSTALL_DIR"
    exit 1
else
    echo "[DOWNLOAD] Baixando OrangeFox CLI..."
    git clone --depth 1 "$REPO" "$INSTALL_DIR"
fi

echo "[DEPENDENCIES] Instalando dependências..."
python -m pip install -r "$INSTALL_DIR/requirements.txt"

echo "[COMMAND] Configurando comando orangefox..."

printf '#!/data/data/com.termux/files/usr/bin/bash\nexec python %q "$@"\n' \
    "$INSTALL_DIR/orangefox.py" > "$BIN_DIR/orangefox"

chmod +x "$BIN_DIR/orangefox"

# Remove o alias inválido antigo, se existir.
sed -i '/alias "ORANGE FOX"/d' "$BASHRC"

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

echo
echo "OrangeFox CLI instalado com sucesso!"
echo "Versão: $(cat "$INSTALL_DIR/VERSION")"
echo
echo "Execute: source ~/.bashrc"
echo "Depois: ORANGE FOX"
