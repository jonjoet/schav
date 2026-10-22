#!/usr/bin/awk -f
# MIT License
#
# Copyright (c) 2026 Jonathan Turner
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.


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
