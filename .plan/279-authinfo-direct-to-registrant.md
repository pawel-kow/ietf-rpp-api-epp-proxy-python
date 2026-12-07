# #279 authInfoDirectToRegistrantProcess and its Read

Spec: commit ac85c93 (normative). Versions unchanged: authinfo 0.1.0, rri 0.4.0, presets 1.0.

## Decisions (maintainer / orchestrator)
1. Rename authInfoIssueProcess -> authInfoDirectToRegistrantProcess (path authInfoDirectToRegistrantProcesses, defs
   ext.authinfo.authInfoDirectToRegistrantProcess.*), in code, tests, integration cases test8-*, test9-*.
2. Rename authInfoIssueMessage -> authInfoDirectToRegistrantMessage incl. the `type` filter value.
3. New Read at `latest`: expiryDate (last valid day) from RRI domain INFO authInfo2. Only the sponsor (403 02201 checked
   before 404); 404 02303 without AuthInfo2; plain domain INFO as the authInfoProcess Read (no #278); easy to share
   later. Profile operations are NOT gated (round 1, M2 option b): the leaf is read by the test selectors only, as for authInfoProcess; a preset without the extension answers 400 02001, Update/Delete answer 501 02101 as no handler serves them.
4. Versions unchanged.
5. docs/agents/architecture.project.md code names updated.
6. Failures in test_debug_log.py in the parallel run: check on main; if pre-existing, report for an issue, not fixed here.

## Approach
Renames (git mv + sed): auth_info_issue* -> auth_info_direct_to_registrant* (modules, classes
AuthInfoDirectToRegistrantGateway, RriAuthInfoDirectToRegistrantGateway, RPPAuthInfoDirectToRegistrantProcess, handler
domainNameAuthInfoDirectToRegistrantProcesses_create/_read, gateways field auth_info_direct_to_registrants, enum
AuthInfoMessageKind.ISSUED -> DIRECT_TO_REGISTRANT, rri commands dir auth_info_direct_to_registrant/).
New: gateway `info(name)` -> AuthInfoProcess (sponsor_id, exists, expiry_date) from InfoData.auth_info2, reusing
`last_valid_day` (info.py of auth_info_process); flow `read_auth_info_direct_to_registrant` (403 before 404, like
read_auth_info_process); handler `_read`; mapping `model_to_rpp(process)` with expiryDate; profile layer ops
["create","read"]; schema read def already has expiryDate. Tests: update names, add unit tests (wire, flow, 403 before 404, 404,
presets) and integration cases (read after create, 404, other RegAcc 403).

## Structural changes
No new modules; renames only, plus one new RRI command module (commands/auth_info_direct_to_registrant/info.py).
Wire: path/@type/message type renames and the new Read, all as ac85c93 specifies. No spec change needed so far.

## Tasks
- [x] Plan approved
- [x] Renames in src, tests, case files, architecture.project.md (ee5c7ea)
- [x] Read: command, gateway, flow, handler, mapping, profile; last_valid_day moved to
      registry_adapter/rri/extensions/authinfo/expiry.py (737bb12)
- [x] Unit tests (wire: read 200/404/403-before-404; preset without the extension 400 02001) and integration cases test8 (501 step removed), test10 (new)
- [x] Checks: lint-imports 48 kept; unit 4 failed (all test_debug_log.py, timestamp prefix; other session), 3720 passed;
      MTEST reachable (passed); smoke "255 passed, 609 skipped in 787.31s", no failures; test8, test9, test10 of
      authinfo_process pass against rri-mtest (3 passed).
- [~] Draft PR

## Notes
- MTEST ran (smoke covers it, and test8/9/10 explicitly).
- The worktree .claude/worktrees/fix-main and branch fix-main-debug-log-wire belong to another session: untouched, never
  committed (explicit paths with git add). test_debug_log failures are investigated there.

## Open questions
- Message-kind enum member name DIRECT_TO_REGISTRANT (recommended).

## Approved (orchestrator)
- Enum member DIRECT_TO_REGISTRANT. Reuse AuthInfoProcess for info(). Gateway field auth_info_direct_to_registrants.
- If importing last_valid_day across command modules is awkward, move it to a shared module of the RRI authinfo
  extension; lint-imports must pass.
- 403 integration case on another RegAcc, following delegation_check/test4-another_registrar_is_refused.json.
- The 7 unit failures came from ac85c93; check only the 4 test_debug_log.py failures on main.
- PR description states the wire contract change (path, @type, message type value, new Read).

## Review round 1 (PR #302), orchestrator
M1 test10 200 step: fields expiryDate not_null (done). M2 no operations gating, docs/plan/PR corrected (done).
L1 404 on authInfo1-only INFO, both-dates test (done). L2 unreadable authInfo2 tests (done). L3 shared helper
sponsor_only_existing in auth_info_process_flows.py (done). L4 DTO docstring (done). L5 architecture/testing docs (done).
Then: full checks on the final commit, PR body updated, checkpoint 2.
Round 1 results on 954626b: lint-imports 48 kept; unit 4 failed (test_debug_log.py, other session), 3724 passed; smoke 255 passed,
609 skipped in 956.09s; test8/9/10 on rri-mtest 3 passed.
