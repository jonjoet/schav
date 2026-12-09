// Discovery only: Python re-reads the original text and checks every file cell.
include { failureMessage } from './parameter_contract'

def localSource(value, base) {
    def text = value.toString().trim()
    if (text == '~') text = System.getProperty('user.home')
    if (text.startsWith('~/')) text = System.getProperty('user.home') + text.substring(1)
    if (text.contains('://')) throw new IllegalArgumentException('only regular local files are accepted')
    def path = java.nio.file.Paths.get(text)
    if (!path.isAbsolute() && base == null)
        throw new IllegalArgumentException('relative table paths require --input_base; run.sh supplies the YAML directory')
    return (path.isAbsolute() ? path : base.resolve(path)).toAbsolutePath().normalize()
}

def sourceIdentity(path) {
    try {
        return java.nio.file.Files.getAttribute(path, 'unix:dev').toString() + ':' +
            java.nio.file.Files.getAttribute(path, 'unix:ino').toString()
    } catch (Exception ignored) {
        return path.toRealPath().toString()
    }
}

def discoverInputs(values, launchBase) {
    def columns = [groups: ['reference_fasta', 'reference_gff', 'donor_fasta', 'donor_gff'],
        assignments: ['assembly_fasta', 'assembly_gff'], reads: ['file', 'mate_file']]
    def manifest = [schema_version: 1, tables: [], files: [], bootstrap_errors: []]
    def tables = []
    def inputs = []
    def identities = [:]
    def base = values.input_base ? localSource(values.input_base, launchBase) : null
    columns.each { name, fileColumns ->
        def supplied = values[name]
        if (supplied != null && supplied.toString().trim()) {
            def table = [table: name, spelling: supplied.toString()]
            manifest.tables << table
            try {
                def path = localSource(supplied, base)
                table.source = path.toString()
                if (!java.nio.file.Files.isRegularFile(path) || !java.nio.file.Files.isReadable(path))
                    throw new IllegalArgumentException('table is missing, unreadable or not a regular file')
                if (!(path.fileName.toString().toLowerCase() ==~ /.*\.(csv|tsv)$/))
                    throw new IllegalArgumentException('table extension must be .csv or .tsv')
                tables << file(path.toString(), glob: false)
                table.staged = String.format('tables/%04d/%s', tables.size(), path.fileName.toString())
                table.separator = path.fileName.toString().toLowerCase().endsWith('.tsv') ? '\t' : ','
                def rows = file(path.toString(), glob: false).splitCsv(header: false, sep: table.separator, quote: '"', strip: false)
                    .collect { row -> row.collect { cell -> cell == null ? '' : cell.toString() } }
                    .findAll { row -> row && !(row.size() == 1 && row[0] == '') }
                def header = rows ? rows[0].collect { cell -> cell.replaceFirst(/^\uFEFF/, '') } : []
                rows.drop(1).eachWithIndex { row, index ->
                    header.eachWithIndex { col, colIndex ->
                        if (col in fileColumns && colIndex < row.size() && row[colIndex].trim()) {
                            def entry = [table: name, row: index + 2, column: col, spelling: row[colIndex]]
                            manifest.files << entry
                            try {
                                def source = localSource(row[colIndex], path.parent)
                                entry.source = source.toString()
                                if (!java.nio.file.Files.isRegularFile(source) || !java.nio.file.Files.isReadable(source))
                                    throw new IllegalArgumentException('input is missing, unreadable or not a regular file')
                                def identity = sourceIdentity(source)
                                if (!identities.containsKey(identity)) {
                                    inputs << file(source.toString(), glob: false)
                                    identities[identity] = [id: String.format('f%06d', inputs.size()),
                                        staged: String.format('inputs/%04d/%s', inputs.size(), source.fileName.toString())]
                                }
                                entry.putAll(identities[identity])
                                entry.identity = identity
                                entry.compressed = source.fileName.toString().toLowerCase().endsWith('.gz')
                            } catch (Exception failure) {
                                entry.error = failureMessage(failure)
                            }
                        }
                    }
                }
            } catch (Exception failure) {
                table.error = failureMessage(failure)
            }
        }
    }
    return [manifest: manifest, table_files: tables, input_files: inputs]
}
