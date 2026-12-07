# Review contract v1

JSON object, exactly these keys:

- `artifact_sha256`: 64 lowercase hexadecimal characters identifying the reviewed artifact.
- `required_checks`: nonempty list of unique check IDs defining scoped acceptance.
- `checks`: list of objects with exactly `id`, `status`, `evidence`; status is `pass`, `fail`, or `incomplete`, evidence is a nonempty string describing actual observation/source. Exactly one entry per required check; no extra IDs.
- `findings`: list of objects with exactly `id`, `kind`, `severity`, `status`, `claim`, `source`, `location`, `detail`. All strings. kind is `factual`, `identity`, `visual`, `coverage`, or `suggestion`; severity is `blocking` or `advisory`; status is `open`, `resolved`, or `unverified`. Source must be nonempty. If evidence is unavailable, write an explicit unavailable reason and use status unverified; do not fabricate a citation.
- `summary`: string.
- `verdict`: `complete`, `failed`, or `incomplete`; must agree with the computed gate.

Compute: any failed check/open blocking finding → failed; otherwise any incomplete check or unverified finding → incomplete; otherwise complete. Resolved findings require recheck evidence in checks. Completeness is only for listed scope; a validator cannot independently establish the truth of reviewer claims. Pass artifacts must still match the supplied hash.
