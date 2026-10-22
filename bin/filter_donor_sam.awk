#!/usr/bin/awk -f
# Adapted from cc_gcev ff07be6 (MIT; see THIRD_PARTY_LICENSES.txt).


BEGIN {
    FS = OFS = "\t"
    expected_header = "donor_id\tsam_flag\tcontig\tsam_pos\tcigar\tplacement_id\tchain_id"
    wanted_count = 0
    selected_count = 0
}

function fail(message) {
    print "ERROR: " message > "/dev/stderr"
    failed = 1
    exit 2
}

{
    sub(/\r$/, "", $0)
}

NR == 1 {
    if ($0 != expected_header) {
        fail("focused donor key TSV header is malformed")
    }
    next
}

NR == FNR {
    if (NF != 7) {
        fail("focused donor key TSV row has " NF " fields instead of 7")
    }
    key = $1 FS $2 FS $3 FS $4 FS $5
    if (key in wanted) {
        fail("duplicate focused donor key for placement " $6)
    }
    wanted[key] = $6
    wanted_count++
    next
}

/^@/ {
    print
    next
}

{
    if (NF < 11) {
        fail("SAM record has fewer than 11 fields")
    }
    key = $1 FS $2 FS $3 FS $4 FS $6
    if (key in wanted) {
        observed[key]++
        if (observed[key] != 1) {
            fail("focused donor key matched multiple SAM records: " wanted[key])
        }
        print
        selected_count++
    }
}

END {
    if (failed) {
        exit 2
    }
    for (key in wanted) {
        if (observed[key] != 1) {
            print "ERROR: focused donor key did not match one SAM record: " \
                wanted[key] > "/dev/stderr"
            missing = 1
        }
    }
    if (missing) {
        exit 2
    }
    print "filter_donor_sam: selected " selected_count " of " wanted_count \
        " requested records" > "/dev/stderr"
}
