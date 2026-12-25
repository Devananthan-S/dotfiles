function ytv --description "Play first YouTube search result (video) in mpv"
    set -l query (string join ' ' -- $argv)
    if test -z "$query"
        echo "Usage: ytv <search query>"
        return 1
    end
    mpv "ytdl://ytsearch1:$query"
end
