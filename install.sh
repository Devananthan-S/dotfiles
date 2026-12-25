#!/usr/bin/env bash
set -euo pipefail

DOTFILES_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_DIR="$HOME/.dotfiles-backup/$(date +%Y%m%d-%H%M%S)"
DRY_RUN=0

for arg in "$@"; do
    case "$arg" in
        --dry-run|-n)
            DRY_RUN=1
            ;;
        --help|-h)
            echo "Usage: $(basename "$0") [--dry-run|-n]"
            echo "Symlinks tracked dotfiles from $DOTFILES_DIR into $HOME."
            echo "Existing regular files are backed up to \$HOME/.dotfiles-backup/<timestamp>/."
            exit 0
            ;;
        *)
            echo "Unknown option: $arg" >&2
            exit 1
            ;;
    esac
done

linked=0
skipped=0
backed_up=0

# Collect all tracked files (excluding repo metadata and dotfiles tooling)
mapfile -d '' FILES < <(
    find "$DOTFILES_DIR" \
        -path "$DOTFILES_DIR/.git" -prune -o \
        -type f \
        ! -name "README.md" \
        ! -name "install.sh" \
        ! -name ".gitignore" \
        -print0 | sort -z
)

for src in "${FILES[@]}"; do
    rel="${src#"$DOTFILES_DIR"/}"
    dst="$HOME/$rel"
    dst_dir="$(dirname "$dst")"

    # Already symlinked to the exact source
    if [[ -L "$dst" ]] && [[ "$(readlink -f "$dst")" == "$(readlink -f "$src")" ]]; then
        skipped=$((skipped + 1))
        continue
    fi

    if (( DRY_RUN )); then
        if [[ -e "$dst" || -L "$dst" ]]; then
            echo "[DRY-RUN] backup & link: $dst -> $src"
            backed_up=$((backed_up + 1))
        else
            echo "[DRY-RUN] link: $dst -> $src"
        fi
        linked=$((linked + 1))
        continue
    fi

    mkdir -p "$dst_dir"

    if [[ -e "$dst" || -L "$dst" ]]; then
        backup_path="$BACKUP_DIR/$rel"
        mkdir -p "$(dirname "$backup_path")"
        mv "$dst" "$backup_path"
        backed_up=$((backed_up + 1))
        echo "Backed up: $dst -> $backup_path"
    fi

    ln -s "$src" "$dst"
    linked=$((linked + 1))
    echo "Linked: $dst -> $src"
done

echo ""
echo "Summary: $linked linked, $skipped already up-to-date, $backed_up backed up."
if (( backed_up > 0 && DRY_RUN == 0 )); then
    echo "Backups saved to: $BACKUP_DIR"
fi
