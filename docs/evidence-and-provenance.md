# Evidence contents and provenance

Three original frozen archives are retained separately. [Archive provenance](../evidence/archive-provenance.json) records hashes of exact recovered ZIPs and original source/manifest checks. Checksums establish identity, not validity, independent review or publication approval.

- evidence/v0.2: exact compressed frozen manifest, full 204-history metrics, comparison CSV, archived test receipt and result report. Selected scenario histories are provided in traces.zip (compressed event/fixture/ledger/metrics/status). Complete original logs and historical repeated logs remain in original archive.
- evidence/v0.2.1: compressed exact original frozen and metrics inputs, full 480-history extension metrics, economic outputs, receipts, report and selected stale-approval records in traces.zip. Complete original logs separately retained. Derived comparison CSV is a new aggregate, not a rerun.
- evidence/v0.3: exact summary, original results and economics CSV, all 144 original primary histories split into 18 gzip chunks. Concatenate decompressed chunks in order in history-index.json to reconstruct exact original JSONL bytes. Duplicate replay journal not stored separately because archived outputs matched. Original status receipt retained.
- evidence/verification: newly executed test and audit receipts on Python 3.12.16 and v0.3 replay status.
- evidence/payload-sha256.txt: SHA-256 of all included files at assembly, excluding manifest itself. Run verification command locally.

Original v0.2 README and REVIEW files have original hashes in manifest and are deliberately not copied because they include private planning links and stale interim execution text. Public-safe replacement docs are outside original manifest contract. Original v0.2 source and tests byte-identical; strict original freeze CLI compares README/REVIEW hashes and exact Python version, so run it from original ZIP with recorded interpreter. Do not pass a modified manifest to make strict check succeed. v0.2.1 omits its duplicate baseline README with private links, replacing it with repo instructions. All original archives unchanged. No unreviewed pilot or private project record included. The paper should disclose this boundary.

Use commit SHA for private snapshot; release/tag/DOI and licensing pending.
