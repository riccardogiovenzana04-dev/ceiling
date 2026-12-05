# Backend spec readings

The corresponding assertions carry `SPEC-AMBIGUOUS` comments.

| Area | Reading used in the suite |
| --- | --- |
| Demo signature determinism | A month has byte-identical files under a fixed signing key. The signature uses the configured key when `BANK_FEED_KEY` changes. The spec describes both properties without defining how determinism applies across environments. |
| Inspector daily held balance | The collected date is the daily recognition date for each policy's net. The bordereau contains monthly reporting periods and collected dates without a separate per-row reporting date. |
| Inspector file hashes | The inspector reads and hashes each in-scope CSV and email, including the header-only remittance report. A signature sidecar may appear in `files` if the inspector reads it. The spec assigns signature verification to the caller and defines `files` as the hashes of the files read. |
| Inspector finding evidence | A finding about a particular policy or debit cites that CSV's matching 1-based data row with its stated source. The evidence schema also permits whole-file references and leaves the choice of citations to the inspector. |
| Inspector due-date boundary | The due interval comes from the supplied program terms. The boundary test varies that interval and updates the account-current due dates to match, so January's due date lands exactly on February's as-of date for one case. |
| Agent proposal limit | The parser drops non-dict items before retaining the first ten proposals in input order. The cap and discard rule are explicit, and their interaction and the ordering are implicit. |
| Agent prompt arguments | The email input is a list of raw body strings. The spec names the argument and the content to protect without supplying an email schema. |
| Agent prompt boundaries | An `UNTRUSTED` label opens a section, and a recognizable `END UNTRUSTED` or closing tag closes it. An unclosed section can extend to the end of the prompt. The test checks each untrusted sentinel occurs once and follows an opening label. The spec leaves the delimiters unspecified. |
| Unset key view | `public_view(None)` returns `set: false` and null values for `last4` and `fingerprint`. The spec lists those fields and leaves the unset values open. |
| Dashboard proposal records | `/api/state` exposes each proposal as the flat proposal fields with an `id`, `status`, and `decision` containing the gateway response. The spec lists the state field, proposal shape, and gateway shape without defining how the dashboard record combines them. |
| Proposal continuity | February's payee-change finding has a blocked proposal in February and a blocked proposal in the March state because the finding stays in scope. The suite accepts a different proposal ID in March. The spec does not define proposal retention or deduplication across runs. |
| Approval refusals | A refused approval can respond with either a JSON success or a JSON client error. The observable requirement is that all stored proposal statuses stay the same. The spec leaves the refusal status code and payload open. |
| Successful approval | The public status after a successful manual approval is `approved`. Chat may add proposals while preserving all existing proposal statuses and leaving any new entries unapproved. The spec leaves status enumeration and chat proposal persistence open. |
| Chat decision association | The top-level `decisions` array is parallel to `proposals`. The spec names both arrays and requires a decision per proposal without defining the association. |
| Evidence verification reporting | A detected `EVIDENCE_TAMPERED` finding appears in `GET /api/state` after `POST /api/verify-evidence`. The spec does not define the verification response body or where to observe the new finding. |
| `months` and `next_month` in state (resolved) | `months` is `[{key, label}]`. `next_month` is the key, and `next_month_label` is the label. Resolved after the first run; the code wasn't bent to fit. |
