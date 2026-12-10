#!/usr/bin/env bash
# Shared provenance initializer for preserved test and probe artifacts.

source "$(dirname "${BASH_SOURCE[0]}")/../../bin/schav_local_image.sh"

schav_resolve_and_record_image() {
    local tag="$1"
    local id
    id=$(schav_local_image_id "$tag") || return
    printf 'image_tag: %s\nimage_id: %s\n' "$tag" "$id" >> "$SCHAV_RUN_DIR/RUN.txt" || return
    printf '%s\n' "$id"
}

schav_init_run() {
    local slug="$1"
    local purpose="$2"
    local repo_root base stamp commit dirty

    repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd -P)"
    base="${SCHAV_RUN_BASE:?Export an absolute SCHAV_RUN_BASE outside product checkouts}"
    [[ "$base" = /* ]] || { echo 'ERROR: SCHAV_RUN_BASE must be absolute' >&2; return 2; }
    base="$(realpath -m "$base")"
    local product_root
    product_root="$(dirname "$(git -C "$repo_root" rev-parse --path-format=absolute --git-common-dir)")"
    case "$base/" in "$repo_root/"*|"$product_root/"*)
        echo 'ERROR: SCHAV_RUN_BASE must be outside product checkouts' >&2; return 2;;
    esac
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    SCHAV_RUN_DIR="${SCHAV_RUN_DIR:-${base}/${slug}-${stamp}-$$}"
    [[ "$SCHAV_RUN_DIR" = /* ]] || { echo 'ERROR: run directory must be absolute' >&2; return 2; }
    SCHAV_RUN_DIR="$(realpath -m "$SCHAV_RUN_DIR")"
    case "$SCHAV_RUN_DIR/" in "$base/"*) ;; *)
        echo 'ERROR: run directory must be within SCHAV_RUN_BASE' >&2; return 2;;
    esac

    if [[ -e "$SCHAV_RUN_DIR" ]]; then
        echo "ERROR: preserved run directory already exists: $SCHAV_RUN_DIR" >&2
        return 2
    fi
    mkdir -p "$SCHAV_RUN_DIR"

    commit="$(git -C "$repo_root" rev-parse HEAD)"
    dirty=no
    if [[ -n "$(git -C "$repo_root" status --porcelain)" ]]; then
        dirty=yes
    fi
    {
        printf 'commit:  %s   dirty: %s\n' "$commit" "$dirty"
        printf 'started: %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
        printf 'purpose: %s\n' "$purpose"
    } > "$SCHAV_RUN_DIR/RUN.txt"
    printf 'base: %s\nparser: %s\nengine: %s\n' \
        "$(git -C "$repo_root" rev-parse HEAD)" "${NXF_SYNTAX_PARSER-unset}" \
        "${SCHAV_NXF_VERSION:-26.04.6}" >> "$SCHAV_RUN_DIR/RUN.txt"
    git -C "$repo_root" diff --binary HEAD > "$SCHAV_RUN_DIR/source.diff"
    local added
    while IFS= read -r -d '' added; do
        git -C "$repo_root" diff --no-index --binary -- /dev/null "$repo_root/$added" \
            >> "$SCHAV_RUN_DIR/source.diff" || [[ $? = 1 ]] || return
    done < <(git -C "$repo_root" ls-files --others --exclude-standard -z)
    sha256sum "$SCHAV_RUN_DIR/source.diff" > "$SCHAV_RUN_DIR/snapshot.sha256"
    printf 'snapshot: %s/snapshot.sha256\n' "$SCHAV_RUN_DIR" >> "$SCHAV_RUN_DIR/RUN.txt"
    sha256sum "$repo_root/docs/plans/2026-10-22-milestone-1-plan.md" \
        "$repo_root/docs/interfaces/cc-resource-v1.md" \
        "$repo_root/subworkflows/local/parameter_contract.nf" \
        "$repo_root/nextflow.config" "$repo_root/conf/base.config" \
        "$repo_root/tests/fixtures/make_fixtures.py" > "$SCHAV_RUN_DIR/contract-fixture.sha256"
    export SCHAV_RUN_DIR
}

# Trace requested time (milliseconds), not runtime, in every real task gate.
schav_trace_config() {
    local case_root="$1"
    printf "trace.enabled = true\ntrace.raw = true\ntrace.file = '%s/trace.tsv'\ntrace.fields = 'task_id,hash,name,status,exit,cpus,memory,time'\n" \
        "$case_root" > "$case_root/trace-resources.config"
}

# Reuse only an exact-snapshot gate with its original artifacts.
schav_reuse_run() {
    local old="$1" current="$2"
    [[ -f "$old/RUN.txt" && -f "$old/snapshot.sha256" ]] || return 1
    cmp "$old/source.diff" "$current/source.diff"
    [[ "$(sed -n '1p' "$old/RUN.txt")" == "$(sed -n '1p' "$current/RUN.txt")" ]]
}
