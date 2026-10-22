# Milestone 1 container lock

Tags from the approved plan were resolved on 2026-10-22. The full identities and
observed versions are in [software_versions.yml](../../assets/software_versions.yml).
Process references use those digests. Every inspected image contains `/bin/bash`.
Docker runs as the caller's UID/GID; Conda and Singularity are disabled.

The mapper image contains minimap2 2.30-r1287 and samtools 1.22.1 **linked to
HTSlib 1.23.1**. This is an observed transitive version, not the separately pinned
HTSlib 1.22.1 track-indexing image. NucDiff 2.0.3 bundles nucmer 3.1.

Build the local images sequentially from the checked-in recipes:

```bash
docker build -t schav/utils:0.1.0 containers/schav-utils
docker build -t schav/browser-test:4.3.0 containers/schav-browser-test
```

The frozen utils image ID is
`sha256:1a382fede064855a39ead32a269e0406490632c590fa7128b3383e8e0091b4fc`;
its exact Python base digest is in its Dockerfile. The only added package is
Debian procps `2:4.0.2-3`. Scripts mount from the checkout, not into the image.
The frozen browser image ID is
`sha256:af4db8267645556f47b841ad0ffcf568716fba7a5960afdcfd494ed3541b5276`;
its recipe pins Playwright 1.55.0, JBrowse CLI/Web 4.3.0 and the base digest.
Rebuilding against changed apt/npm repositories can yield a new image ID;
record and deliberately update the lock and process/test references together.
No runtime installs or mutable latest tags are used.

The resource implementation was adapted from cc_gcev `ff07be6`; its MIT notice
is retained in [THIRD_PARTY_LICENSES.txt](../../THIRD_PARTY_LICENSES.txt).
The unchanged proposed [cc-resource-v1 source document](../interfaces/cc-resource-v1.md)
has SHA-256 `2a00165b10f57ba9812aac12debb47abb35c2c716b10d48858ad4b3c194ff398`.
SCHAV follows this recorded revision; adopt any approved revision with a reviewed
code/hash update. SCHAV's v2-only parser ruling supersedes the source document's
fallback restrictions. Other resource names, diagnostics and tier semantics are
unchanged. Defaults detect launch-host resources and do not promise worker or
cgroup capacity.
