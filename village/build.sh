#!/bin/sh
set -eu

case "${DOGBED:-}" in
    /* | '') ;;
    */*) DOGBED="$PWD/$DOGBED" ;;
esac
cd "$(dirname "$0")"
: "${DOGBED:=dogbed}"

if [ -L site ] || { [ -e site ] && [ ! -d site ]; }; then
    echo "village: site must be a directory, not a file or symbolic link" >&2
    exit 1
fi

stage=""
backup=""
cleanup() {
    status=$?
    trap - EXIT INT TERM
    if [ -n "$backup" ] && [ -d "$backup" ]; then
        if [ -e site ]; then
            rm -rf "$backup"
        elif ! mv "$backup" site; then
            echo "village: restore the previous output from $backup" >&2
            status=1
        fi
    fi
    if [ -n "$stage" ] && [ -d "$stage" ]; then rm -rf "$stage"; fi
    exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

stage="$(mktemp -d .site-stage.XXXXXX)"
mkdir "$stage/assets" "$stage/game"
cp assets/*.css assets/*.svg "$stage/assets/"
cp game/index.html "$stage/game/index.html"

tab="$(printf '\t')"
count=0
while IFS="$tab" read -r route title || [ -n "$route" ]; do
    case "$route" in
        '' | '#'*) continue ;;
        index | classification | inventory | payload | routing) ;;
        *) echo "village: unknown route: $route" >&2; exit 1 ;;
    esac
    case "$title" in
        '' | *"$tab"*) echo "village: each route needs one tab-separated title" >&2; exit 1 ;;
    esac
    set -- --title "$title" --css assets/style.css --lang en \
        --head '<meta name="viewport" content="width=device-width, initial-scale=1">'
    if [ "$route" != index ]; then
        set -- "$@" --css "assets/$route.css"
    fi
    if "$DOGBED" render "src/$route.knap" -d "data/$route.json" "$@" > "$stage/$route.html"
    then
        count=$((count + 1))
    else
        status=$?
        echo "village: render failed for $route (exit $status); previous site is unchanged" >&2
        exit "$status"
    fi
done < routes.txt

if [ "$count" -ne 5 ]; then
    echo "village: expected exactly five routes, got $count" >&2
    exit 1
fi
python3 verify.py "$stage"

# Publish only a complete, verified generation. The trap restores a moved
# previous generation if the second rename fails or the process is interrupted.
if [ -d site ]; then
    backup="$stage.previous"
    mv site "$backup"
fi
mv "$stage" site
stage=""
echo "rendered: index classification inventory payload routing"
