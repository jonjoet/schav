// Pure file I/O; copies complete synchronously before any decision can escape.
def publishAndDecide(normalized, validation, selection, normalizedDestination, validationDestination, selectionDestination) {
    [[normalized, normalizedDestination], [validation, validationDestination], [selection, selectionDestination]].each { pair ->
        def source = java.nio.file.Paths.get(pair[0].toString())
        def destination = java.nio.file.Paths.get(pair[1].toString())
        java.nio.file.Files.createDirectories(destination.toAbsolutePath().parent)
        java.nio.file.Files.copy(source, destination, java.nio.file.StandardCopyOption.REPLACE_EXISTING)
    }
    def parser = new groovy.json.JsonSlurperClassic()
    def data = parser.parse(new File(normalized.toString()))
    def report = parser.parse(new File(validation.toString()))
    if (data.schema_version != 1 || report.schema_version != 1 ||
        data.valid != report.valid || data.runnable != report.runnable ||
        !(data.valid instanceof Boolean) || !(data.runnable instanceof Boolean) ||
        (data.runnable && (!data.valid || data.plan == null))) {
        throw new IllegalArgumentException('inconsistent validation status files')
    }
    return [valid: data.valid, runnable: data.runnable, plan: data.plan, report: report]
}

def requireFreshDestination(outdir) {
    def finals = new File(outdir.toString(), 'final_outputs')
    if (finals.exists() && (!finals.isDirectory() || finals.list().length > 0))
        throw new IllegalArgumentException('ERROR: populated final_outputs destination: ' + finals)
}
