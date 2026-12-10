# Container locks

Third-party tags from the approved plan were resolved on 2026-10-22. The pinned
digests and observed versions are in [software_versions.yml](../../assets/software_versions.yml).
Third-party processes use those digests. Every inspected image contains `/bin/bash`.
Docker runs as the caller's UID/GID; Conda and Singularity are disabled.

The mapper image contains minimap2 2.30-r1287 and samtools 1.22.1 **linked to
HTSlib 1.23.1**. This is an observed transitive version, not the separately pinned
HTSlib 1.22.1 track-indexing image. NucDiff 2.0.3 bundles nucmer 3.1.

Build the local images sequentially from the SCHAV repo root.

```bash
docker build -t schav/utils:0.1.0 containers/schav-utils
docker build -t schav/browser-test:4.3.0 containers/schav-browser-test
```

The utils Dockerfile records the exact Python base digest. The only added
package is Debian procps `2:4.0.2-3`. Scripts are mounted from the checkout.
The browser-test recipe pins Playwright 1.55.0, JBrowse CLI/Web 4.3.0 and the
base digest. Rebuilding against changed apt/npm repositories can yield a new
image ID.

`run.sh` resolves the local utils build tag once. Utils tasks run by the full
image ID with `--pull=never`. Keep `docker.registry` empty or unset so Nextflow
uses the bare ID. A custom config that replaces a container or its pull
policy can bypass these settings. Test wrappers resolve only their own local
build tag once and record its full ID in `RUN.txt`.

JBrowse bundles embed the checked-in software versions file with the static
build tags and Dockerfile paths. The run copy in
`pipeline_info/software_versions.yml` includes the actual `utils_image_id`.
The historical local references were
`schav/utils@sha256:1a382fede064855a39ead32a269e0406490632c590fa7128b3383e8e0091b4fc`
and `schav/browser-test@sha256:af4db8267645556f47b841ad0ffcf568716fba7a5960afdcfd494ed3541b5276`.

The resource implementation was adapted from cc_gcev `ff07be6`; its MIT notice
is retained in [THIRD_PARTY_LICENSES.txt](../../THIRD_PARTY_LICENSES.txt).
The unchanged proposed [cc-resource-v1 source document](../interfaces/cc-resource-v1.md)
has SHA-256 `2a00165b10f57ba9812aac12debb47abb35c2c716b10d48858ad4b3c194ff398`.
SCHAV follows this recorded revision; adopt any approved revision with a reviewed
code/hash update. SCHAV's v2-only parser ruling supersedes the source document's
fallback restrictions. Other resource names, diagnostics and tier semantics are
unchanged. Defaults detect launch-host resources and do not promise worker or
cgroup capacity.

## M2 source-confirmed pins (phase 1)

The following full repository/tag/digest strings were confirmed from local Git
objects on 2026-10-28. They are recorded under `read_tool_sources` in
[software_versions.yml](../../assets/software_versions.yml). Phase 1 did not pull
or execute these four images; runtime availability and linked library versions
remain to be checked with the phase 2 mandatory native-tool tests. M1 pins above
stay in use for M1 and original/rotated FASTA indexing.

Phase 2's handcrafted-SAM native checks establish composition samtools **1.22.1
linked to HTSlib 1.22.1**, and mosdepth **0.3.14**. This composition image's linked
HTSlib differs from the M1 mapper image. The new read mapper remains source-pinned;
no mapping is run before phase 4. Conversion/indexing tool checks use the existing
HTSlib lock and UCSC pin below; they do not read BigWig values through another tool.

| Work | Local source | Exact image |
| --- | --- | --- |
| Read mapping/sort/index | quickalign `7e66592af3f8e4d2b56799f0a3e3e93622888437`, `modules/local/minimap2/align/main.nf` | `quay.io/biocontainers/mulled-v2-66534bcbb7031a148b13e2ad42583020b9cd25c4:b411340b52d82a9c276d87c7a3dcffc880be762f-0@sha256:966a1318a02cc3cda1785ccf62a4db2390e88dd48f303befa6c4a0a89a241a49` |
| Coverage | quickalign `7e66592af3f8e4d2b56799f0a3e3e93622888437`, `modules/local/mosdepth/main.nf` | `quay.io/biocontainers/mosdepth:0.3.14--h87be163_2@sha256:63f50e21185f5ce50fb0b6c6d3b3d4b7e50ab19356096f1045ca2538b739793c` |
| Composition pileup | PR17 `426a4fd8e8a72556868fd9bb67f3999ab9c55cdb`, `modules/local/samtools/composition_pileup/main.nf` | `quay.io/biocontainers/samtools:1.22.1--h96c455f_0@sha256:23dc2c29f457a448a0d341fb97b2632a2c8004925214cb6420562a5b12adf8a2` |
| BigWig conversion | PR17 `426a4fd8e8a72556868fd9bb67f3999ab9c55cdb`, `modules/local/ucsc/composition_bigwig/main.nf` | `quay.io/biocontainers/ucsc-bedgraphtobigwig:482--hdc0a859_0@sha256:40ace9b457123ecd48fc58497b3bf1a1e7c39938f36752bcc8d4bf7a488ec31a` |

Reuse existing SCHAV HTSlib and JBrowse pins and the local utils recipe. The infrastructure baseline
remains gcev `ff07be697a62591c2368c833efcd3036fe28b955`, not gcev main.

## JBrowse native scale source check (phase 3)

The browser-test image used for the historical phase 3 source check had digest
`af4db8267645556f47b841ad0ffcf568716fba7a5960afdcfd494ed3541b5276`
and contained Web `version.txt=4.3.0`. `6514.48beaae4.chunk.js.map` retains original
`plugins/wiggle/src/shared/SharedWiggleConfigSchema.ts`, `SharedWiggleMixin.ts`,
`MultiLinearWiggleDisplay/model.ts` and `configSchema.ts`: linear default, linear/log
options, native menu/actions and mixin inheritance. `MultiWiggleAdapter` retains
source labels/colors. The menu button is defined in
`plugins/linear-genome-view/src/LinearGenomeView/components/TrackLabelMenu.tsx`.
Phase 3 inspected this local source without opening a browser. Loading, rendering
and toggle acceptance remain phase 4 work.
