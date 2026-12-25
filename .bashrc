#
# ~/.bashrc
#

# If not running interactively, don't do anything
[[ $- != *i* ]] && return

# History
HISTCONTROL=ignoreboth:erasedups
HISTSIZE=10000
HISTFILESIZE=20000
shopt -s histappend checkwinsize

# Editor & pager
export EDITOR='nvim'
export VISUAL='nvim'
export MANPAGER='nvim +Man!'

# PATH helper (prepend without duplicates)
path_prepend() {
    case ":$PATH:" in
        *":$1:"*) ;;
        *) [[ -d "$1" ]] && PATH="$1:$PATH" ;;
    esac
}
path_append() {
    case ":$PATH:" in
        *":$1:"*) ;;
        *) [[ -d "$1" ]] && PATH="$PATH:$1" ;;
    esac
}

path_prepend "$HOME/.local/bin"
path_append "$HOME/.spicetify"
export PATH

# Aliases
alias ls='ls --color=auto'
alias grep='grep --color=auto'
alias ll='ls -lah'
alias la='ls -A'

# Prompt
if command -v starship >/dev/null 2>&1; then
    eval "$(starship init bash)"
else
    PS1='[\u@\h \W]\$ '
fi
