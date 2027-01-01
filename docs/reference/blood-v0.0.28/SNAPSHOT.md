# Blood v0.0.28 — offline documentation snapshot

Upstream: [anomalyco/blood](https://github.com/anomalyco/blood/tree/c3b7430d145ebedb7248e0b92a86780d14c8c211)  
Tag: `v0.0.28`  
Pinned commit: `c3b7430d145ebedb7248e0b92a86780d14c8c211`  
Snapshot date: 2027-01-01

This directory holds **unmodified, byte-for-byte copies of selected official Blood documentation and guide resources**, not a fork of Blood's compiler or a runtime dependency. Its purpose is local/offline engineering reference for GlyphJet. The upstream MIT license (including copyright and permission notice) is retained in [LICENSE](LICENSE). Upstream author credit and original content are preserved. Each source path below is relative to the upstream repository root and mirrored here; the recorded Git blob IDs permit exact content verification.

Selection: all Markdown documents in the pinned upstream `docs/` directory, its guide topic catalog, root README and license, official Blood skill and its four reference files, package catalog, PDF/font/verification package READMEs, and editor reference. It is intentionally not a complete checkout: references to compiler/standard-library source, test examples, unrelated packages, images, editor integrations and external resources may not resolve inside this snapshot. Inspect locally installed **pinned** Blood source and CLI help for APIs, flags and implementation behavior. Upstream skill and development instructions are reference material only; GlyphJet's own repository instructions, current user scope and dependency lock govern implementation.

## File inventory

| Original path (local copy) | Bytes | Git blob SHA-1 |
|---|---:|---|
| [`LICENSE`](LICENSE) | 1064 | `66aed1269d38e8aa2c090fbe20c52775e0fa9b32` |
| [`README.md`](README.md) | 10121 | `7cf40fcd6dc33110e2e58dbcb569d718ce0ed230` |
| [`docs/README.md`](docs/README.md) | 1324 | `3e1f299fe5098473788569e1a9cd9084a2841b29` |
| [`docs/blood-defaults.md`](docs/blood-defaults.md) | 8186 | `63046ba96646f93841971a77c4bd417cc6c82afa` |
| [`docs/compiler-workflow.md`](docs/compiler-workflow.md) | 7495 | `7bea3360b702d750f9c56ac8f6149e198abb8bd6` |
| [`docs/features/ownership-spec.md`](docs/features/ownership-spec.md) | 7980 | `8618c81c7ab8e0ccb91a88a22fd4eb85597cdfc3` |
| [`docs/guide/README.md`](docs/guide/README.md) | 2464 | `dd937d263ea5e4c177acb48e3a99af0567af241b` |
| [`docs/guide/bytes.md`](docs/guide/bytes.md) | 3950 | `b963cde11c509c1440f0e1a6563cdb4c6be9076c` |
| [`docs/guide/concurrency.md`](docs/guide/concurrency.md) | 4646 | `82321a8d3095235a3d7dc1e0dcfcd0a7c3fc4c05` |
| [`docs/guide/effects.md`](docs/guide/effects.md) | 4595 | `04767ac19eb5555ae690a9ea5848488bc9d9ce34` |
| [`docs/guide/ffi.md`](docs/guide/ffi.md) | 7455 | `df252868d7efb6a69962edb895b7c7ca860cd99b` |
| [`docs/guide/language.md`](docs/guide/language.md) | 4805 | `40561c7b1539822cbc596593f20b8a5ce0b1ae9c` |
| [`docs/guide/naming.md`](docs/guide/naming.md) | 4085 | `6797f532873537ed403afe61486bc5798abd7af5` |
| [`docs/guide/ownership.md`](docs/guide/ownership.md) | 4142 | `72ec0a8dcc7766ac52b6b61515e6923e497cf89d` |
| [`docs/guide/packages.md`](docs/guide/packages.md) | 8498 | `d518f7c8f5e455612d7b5439ed06d8f21a30bfe3` |
| [`docs/guide/perf.md`](docs/guide/perf.md) | 5597 | `0b80e0d3a7218b983b94ce1b72f2ff05f5555562` |
| [`docs/guide/style.md`](docs/guide/style.md) | 3898 | `fdf9bc29bcb7563884b33663ad98ab865771da5c` |
| [`docs/guide/testing.md`](docs/guide/testing.md) | 4249 | `78bd7e884a7b1cba2284a44013e82d485a7df9ab` |
| [`docs/guide/topics.tsv`](docs/guide/topics.tsv) | 1910 | `a11da49da6353de2be9af03b77702bf72fa6b89f` |
| [`docs/guide/traps.md`](docs/guide/traps.md) | 4342 | `d6b7eecff66ca83b168e0dfe58ffa7a2dfc87385` |
| [`docs/guide/ui.md`](docs/guide/ui.md) | 7179 | `25ba9094c71c4f90169b747113914fcc2a0a02df` |
| [`docs/guide/upgrading.md`](docs/guide/upgrading.md) | 4827 | `578c62d80b10e1d6cc4f77a2747ea7f06cee1356` |
| [`docs/invariants.md`](docs/invariants.md) | 8139 | `174295a95f1395bd8eedd81d5feeb5e183847d26` |
| [`docs/releasing.md`](docs/releasing.md) | 8491 | `f761c5af1635895674354f6cf92f3c6116344e2b` |
| [`docs/style.md`](docs/style.md) | 33998 | `ff8bff65375372eec39f2d067d8cea54a0945201` |
| [`docs/targets.md`](docs/targets.md) | 4498 | `99ae974f832eb0dbdeae9cbfb118e1c900c41e15` |
| [`docs/windows-bootstrap.md`](docs/windows-bootstrap.md) | 5491 | `cec4bf8c91bb5ac33059e331cb04fd22cd108de3` |
| [`editors/README.md`](editors/README.md) | 9394 | `bf0e0744656250ff9caa48409d6b4859c8b1d093` |
| [`pkg/README.md`](pkg/README.md) | 6772 | `633fc8c6aad906131aa8bdcae5cf51a7f09b77ea` |
| [`pkg/pdf/README.md`](pkg/pdf/README.md) | 5501 | `8ef69c43152af3e9dd6fc3dd15e46be433ce3e2d` |
| [`pkg/text/font/README.md`](pkg/text/font/README.md) | 9743 | `d6837064a94a6b7d9840614b2a880603c3a72ca7` |
| [`pkg/verify/README.md`](pkg/verify/README.md) | 15610 | `5996716597b9a0d941e7281d5859a682db69b0a8` |
| [`skills/blood/SKILL.md`](skills/blood/SKILL.md) | 17948 | `3cfbd21c2b17d6da98db7eccc2c3b86ab4282182` |
| [`skills/blood/references/errors.md`](skills/blood/references/errors.md) | 14367 | `687b00f45720e65dd345754a129f7f46591d443a` |
| [`skills/blood/references/language.md`](skills/blood/references/language.md) | 42453 | `957436703d4b4709c72033b1053f812fa6cf4c05` |
| [`skills/blood/references/packages.md`](skills/blood/references/packages.md) | 12061 | `01bea852fd1e803e39ae8f0b05782080418cf17a` |
| [`skills/blood/references/traps.md`](skills/blood/references/traps.md) | 25995 | `36810e91e607bb5aa0a69254e90cff3b5f15f90a` |

**Verification:** all 37 files match their Git blob IDs in the upstream pinned tree. The snapshot adds no executable Blood source, binaries, package dependencies, private benchmark documents or extracted data. No compiler or runtime testing is implied by the document import.
