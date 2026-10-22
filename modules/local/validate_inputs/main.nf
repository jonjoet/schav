process VALIDATE_INPUTS {
    label 'process_single'

    input:
    val staging_json
    val options_json
    path table_files, stageAs: 'tables/????/*'
    path input_files, stageAs: 'inputs/????/*'

    output:
    tuple path('inputs.normalized.json'), path('validation.json'), path('selection.tsv'), emit: reports

    script:
    // base64 keeps user paths and JSON out of shell syntax and heredoc delimiters.
    def staging = staging_json.bytes.encodeBase64().toString()
    def options = options_json.bytes.encodeBase64().toString()
    """
    printf '%s' '${staging}' | base64 -d > staging.json
    printf '%s' '${options}' | base64 -d > options.json
    python3 "${projectDir}/bin/validate_inputs.py" --manifest staging.json --options options.json
    """
}
