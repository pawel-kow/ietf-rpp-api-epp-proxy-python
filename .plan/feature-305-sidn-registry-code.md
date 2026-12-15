# feature/305-sidn-registry-code

Issue: #305 — SIDN Ext: return the Fury `ciraCode` in RPP error responses.

## Decisions (issue comments and maintainer)
- Namespace `urn:ietf:params:xml:ns:fury-2.1`. Reworked on request: the code is a separate error object `{type: urn:nl:sidn:rpp:error, result: <int ciraCode>, reason}`; the core error is unchanged (no `registryCode`/`registryReason`).
- `<extValue><reason>` does not replace `<msg>`; one `extValue` per result.
- The extra error object is returned only when `nl.sidn.rpp.epp` is active for the request.
- No code-list link in discovery for now.

## Tasks
- [x] Core: `ErrorResponse.extension_data` (keyed by extension id)
- [x] EPP: read `extValue` through an `ERROR_DATA` hook of the part
- [x] RPP: append the SIDN error object to `errors` when the extension is active
- [x] Fix: `ScopeExtensionsMiddleware` — under uvicorn the scope has no `extensions`, so error responses lost the preset and the extension looked inactive; regression test added
- [x] Debug logging in the part, the reader registry and `problem.py`
- [x] Schema (both copies), extension doc, architecture doc
- [x] Unit tests (`tests/unit/test_sidn_epp_error_data.py`)
- [~] Checks: lint-imports 48 kept; new unit tests pass; 5 failures and the openapi collection errors also occur on main (local .env/venv); smoke and MTEST pending (no live backends here)
- [x] Draft PR #306

## Findings
- Generic error parsing names no extension: a part registers `ERROR_DATA(result)` (`epp_extensions/error_data.py`); `problem.py` renders the error object for active extensions only.
- The bundle has no error-object definition to extend, so the schema gets a standalone `ext.sidn-epp.error` definition.
- Wire contract: a second error object (`type` `urn:nl:sidn:rpp:error`, integer `result`, `reason`), only with the extension active; `reason` falls back to the first error's reason.
