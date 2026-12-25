function yta --description "Play first YouTube search result (audio only) in mpv"
    set -l query (string join ' ' -- $argv)
    if test -z "$query"
        echo "Usage: yta <search query>"
        return 1
    end
    mpv --no-video "ytdl://ytsearch1:$query"
end
