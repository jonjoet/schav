#!/usr/bin/env bash

schav_local_image_id() {
    local tag="$1"
    local recipe id
    case "$tag" in
        schav/utils:0.1.0) recipe=containers/schav-utils ;;
        schav/browser-test:4.3.0) recipe=containers/schav-browser-test ;;
        *) printf 'ERROR: unknown SCHAV build tag: %s\n' "$tag" >&2; return 2 ;;
    esac

    if id=$(docker image inspect --format '{{.Id}}' "$tag" 2>/dev/null) &&
        [[ "$id" =~ ^sha256:[0-9a-f]{64}$ ]]; then
        printf '%s\n' "$id"
    else
        printf 'ERROR: cannot resolve local Docker image %s. Run from the SCHAV repo root:\n  docker build -t %s %s\n' \
            "$tag" "$tag" "$recipe" >&2
        return 1
    fi
}
