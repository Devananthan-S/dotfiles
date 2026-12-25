# PATH (idempotent)
test -d "$HOME/.local/bin"; and fish_add_path -p "$HOME/.local/bin"
test -d "$HOME/.spicetify"; and fish_add_path -a "$HOME/.spicetify"

# Environment
set -gx EDITOR nvim
set -gx VISUAL nvim
set -gx MANPAGER "nvim +Man!"

if status is-interactive
    set -g fish_greeting

    # Prompt & navigation integrations
    command -q starship; and starship init fish | source
    command -q zoxide; and zoxide init fish | source
    command -q fzf; and fzf --fish | source

    # System & navigation
    alias wifi="nmcli -p device wifi list"
    command -q zoxide; and alias cd="z"
    command -q eza; and alias ls="eza"
    alias t="tree"
    alias c="clear"
    alias ll="ls -lah"
    alias la="ls -A"
    alias ..="cd .."
    alias ...="cd ../.."
    alias ....="cd ../../.."
    alias h="history"
    alias ports="ss -tulnp"

    # Web launchers
    alias cg="d firefox https://chatgpt.com; exit"
    alias mt="d firefox https://monkeytype.com; exit"

    # Pacman
    alias U="sudo pacman -Syu"
    alias I="sudo pacman -S"
    alias R="sudo pacman -Rns"
    alias S="pacman -Ss"
    alias F="pacman -Q"
    alias po="pacman -Qtdq"
    alias pc="sudo pacman -Sc"

    # Yay
    alias u="yay -Syu"
    alias i="yay -S"
    alias r="yay -Rns"
    alias s="yay -Ss"
    alias f="yay -Q"
    alias yo="yay -Qtdq"
    alias yc="yay -Sc"

    # System monitoring
    alias mem="free -h"
    alias disk="df -h"
    command -q btop; and alias cpu="btop"
    command -q nvtop; and alias gpu="nvtop"
    alias psg="ps aux | grep"
    alias sysinfo="python3 ~/.config/fastfetch/animate.py"
    alias afetch="python3 ~/.config/fastfetch/animate.py"

    # Git
    alias gs="git status"
    alias ga="git add"
    alias gc="git commit"
    alias gp="git push"
    alias gl="git log --oneline --graph"
    alias gd="git diff"

    # Media
    alias music="mpv --no-video"
    alias yt="ytv"

    # Detach a GUI/background command cleanly
    function d --description "Launch command detached from terminal"
        if test (count $argv) -eq 0
            echo "Usage: d <command> [args...]"
            return 1
        end
        command $argv >/dev/null 2>&1 &
        disown
    end

    # Convert video to DNxHR SQ for DaVinci Resolve
    function resolve-convert --description "Transcode video to DNxHR SQ .mov for Resolve"
        if test (count $argv) -ne 1
            echo "Usage: resolve-convert input.mkv"
            return 1
        end
        if not command -q ffmpeg
            echo "Error: ffmpeg is not installed" >&2
            return 1
        end

        set -l input "$argv[1]"
        set -l output (string replace -r '\.[^.]+$' '' -- "$input")_resolve.mov

        ffmpeg -i "$input" \
            -c:v dnxhd -profile:v dnxhr_sq \
            -pix_fmt yuv422p \
            -c:a pcm_s16le "$output"
    end
end

# ESP-IDF helper (only defined when installed)
if test -f "$HOME/.espressif/tools/activate_idf_v6.1.1.fish"
    alias get_idf="source $HOME/.espressif/tools/activate_idf_v6.1.1.fish"
end
