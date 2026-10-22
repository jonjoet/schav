#!/usr/bin/env bash
# Container-only test launcher. Source and task paths retain their host identity.
set -euo pipefail
SOURCE="$(cd "$(dirname "$0")/../.." && pwd -P)"
source "$SOURCE/tests/lib/provenance.sh"
: "${SCHAV_RUN_BASE:?Export external SCHAV_RUN_BASE}"
mode="${SCHAV_NXF_DOCKER_MODE:-metadata}"
batch=false
if [[ "${1:-}" == --metadata-batch ]]; then batch=true; shift; fi
case "$mode" in metadata|tasks) ;; *) echo "ERROR: unknown Docker launcher mode $mode" >&2; exit 2;; esac
for arg in "$@"; do
    case "$arg" in -preview|config|lint|-version|-v) mode=metadata;; esac
done
# Every invocation receives an isolated home, launch directory and provenance.
unset SCHAV_RUN_DIR
purpose=probe
if [[ "$mode" == tasks ]]; then purpose=capstone; fi
schav_init_run nextflow "$purpose"
printf 'verification: Nextflow %s invocation\n' "$mode" >> "$SCHAV_RUN_DIR/RUN.txt"
case_dir="$SCHAV_RUN_DIR"
trap 'printf "%s\n" "$?" > "$case_dir/exit-code.txt"' EXIT
version="${SCHAV_NXF_VERSION:-26.04.6}"
case "$version" in 26.04.6) ;; *) echo "ERROR: unpinned test engine $version" >&2; exit 2;; esac
image="nextflow/nextflow:$version"
if [[ "$version" == 26.04.6 ]]; then
    image='nextflow/nextflow@sha256:83bbf3dd9e84ecd4d53a86620d08fe0259bca00a8f59f6f31664eb90033f460f'
fi
# Resolve once: even the floor-version tag must not change identity mid-launch.
image_id=$(docker image inspect --format '{{.Id}}' "$image")
[[ "$image_id" =~ ^sha256:[0-9a-f]{64}$ ]] || exit 2
docker image inspect "$image_id" > "$case_dir/image.json"
mkdir -p "$case_dir"/{home,cache,tmp,nxf}
key="$version-${image_id#sha256:}"
shared="$SCHAV_RUN_BASE/nextflow-dist-$key"
jar_name="nextflow-$version-one.jar"
packaged="/.nextflow/framework/$version/$jar_name"
# Verify against the pinned container on every use, not a writable cache manifest.
# The pinned image's /.nextflow is root-only. These two read-only image checks
# have no host mounts; the actual Nextflow runtime below uses the caller's UID/GID.
check=(docker run --rm --network none --cpus 2 --memory 2g --entrypoint /usr/bin/sha256sum "$image_id" "$packaged")
printf '%q ' "${check[@]}" > "$case_dir/jar-check-command.txt"
printf '\n' >> "$case_dir/jar-check-command.txt"
"${check[@]}" > "$case_dir/pinned-jar.sha256"
read -r expected_digest packaged_path < "$case_dir/pinned-jar.sha256"
[[ "$expected_digest" =~ ^[0-9a-f]{64}$ ]] || exit 2
set +e
(
    set -e
    # flock releases on failure/interruption; unpublished partial directories stay
    # inspectable and are never selected by readers or subsequent initializers.
    flock -x 9
    if [[ ! -e "$shared" && ! -L "$shared" ]]; then
        stage=$(mktemp -d "$SCHAV_RUN_BASE/.nextflow-dist-$key.partial.XXXXXX")
        cp "$case_dir/RUN.txt" "$stage/RUN.txt"
        printf 'purpose_shared: pinned Nextflow distribution\nimage_id: %s\nengine: %s\n' "$image_id" "$version" >> "$stage/RUN.txt"
        cp "$case_dir/image.json" "$stage/image.json"
        printf '%s\n' "$image_id" > "$stage/image.id"
        mkdir -p "$stage/framework/$version"
        printf '%q ' docker run --rm --network none --cpus 2 --memory 2g --entrypoint /bin/cat "$image_id" "$packaged" > "$stage/extract-command.txt"
        printf '\n' >> "$stage/extract-command.txt"
        docker run --rm --network none --cpus 2 --memory 2g --entrypoint /bin/cat "$image_id" "$packaged" > "$stage/framework/$version/$jar_name"
        printf '%s  framework/%s/%s\n' "$expected_digest" "$version" "$jar_name" > "$stage/jar.sha256"
        (cd "$stage" && sha256sum --check jar.sha256)
        chmod 444 "$stage/framework/$version/$jar_name"
        mv -T "$stage" "$shared"
        printf 'initialized: %s\n' "$shared"
    else
        printf 'reuse: %s\n' "$shared"
    fi
    [[ -d "$shared" && ! -L "$shared" && -f "$shared/RUN.txt" &&
       -f "$shared/image.id" && "$(cat "$shared/image.id")" == "$image_id" &&
       -f "$shared/framework/$version/$jar_name" && ! -L "$shared/framework/$version/$jar_name" ]] || exit 2
    printf '%s  %s\n' "$expected_digest" "$shared/framework/$version/$jar_name" | sha256sum --check -
) 9> "$SCHAV_RUN_BASE/.nextflow-dist-$key.lock" > "$case_dir/jar-prepare.log" 2>&1
prepare_result=$?
set -e
if (( prepare_result != 0 )); then
    cat "$case_dir/jar-prepare.log" >&2
    echo 'ERROR: shared Nextflow material failed verification; retain it and use a fresh SCHAV_RUN_BASE.' >&2
    exit 2
fi
printf 'image_id: %s\nengine: %s\njar: %s\nsha256: %s\n' "$image_id" "$version" \
    "$shared/framework/$version/$jar_name" "$expected_digest" > "$case_dir/jar-source.txt"
options=(--rm --user "$(id -u):$(id -g)" --cpus 4 --memory 2g
    -v "$SOURCE:$SOURCE:ro" -v "$SCHAV_RUN_BASE:$SCHAV_RUN_BASE"
    -v "$shared:$shared:ro"
    -w "$case_dir"
    -e "HOME=$case_dir/home" -e "TMPDIR=$case_dir/tmp"
    -e "NXF_TEMP=$case_dir/tmp" -e "NXF_HOME=$case_dir/nxf"
    -e "NXF_DIST=$shared/framework"
    -e "NXF_CACHE_DIR=$case_dir/cache"
    -e "NXF_OPTS=${NXF_OPTS:--Xmx768m}" -e "NXF_VER=$version"
    -e NXF_OFFLINE=true -e NXF_DISABLE_CHECK_LATEST=true)
if [[ "${NXF_SYNTAX_PARSER+x}" ]]; then options+=(-e "NXF_SYNTAX_PARSER=$NXF_SYNTAX_PARSER"); fi
if [[ "$mode" == tasks ]]; then
    options+=(-v /var/run/docker.sock:/var/run/docker.sock
        --group-add "$(stat -c %g /var/run/docker.sock)")
fi
if [[ -n "${SCHAV_NXF_ARCHIVE:-}" ]]; then
    options+=(-v "$SCHAV_NXF_ARCHIVE:$SCHAV_NXF_ARCHIVE:ro")
    printf 'source_commit: %s\nsource_archive: %s\n' "$SCHAV_NXF_SOURCE_SHA" "$SCHAV_NXF_ARCHIVE" >> "$case_dir/RUN.txt"
fi
# NF options and paths are passed as argv, never re-evaluated by a shell.
entrypoint=(--entrypoint nextflow "$image_id" "$@")
if [[ "$batch" == true ]]; then
    entrypoint=(--entrypoint /bin/bash "$image_id" "$SOURCE/tests/metadata/check.sh" "$SOURCE")
fi
printf '%q ' docker run "${options[@]}" "${entrypoint[@]}" > "$case_dir/command.txt"
printf '\n' >> "$case_dir/command.txt"
printf 'nextflow_artifacts: %s\n' "$case_dir" >&2
set +e
docker run "${options[@]}" "${entrypoint[@]}" 2>&1 | tee "$case_dir/output.log"
result=${PIPESTATUS[0]}
set -e
printf '%s\n' "$result" > "$case_dir/exit-code.txt"
exit "$result"
