# Project overview

An RPP (Registration Protocol Proxy) server that exposes a REST/JSON API (the IETF
RPP draft) and translates each request into classic EPP (RFC 5730/5731 etc.)
commands sent over TCP to a backend EPP registry server. It is a stateless-by-default
protocol bridge: RPP JSON in → EPP XML out → EPP XML back → RPP JSON out.

A deployment can speak DENIC RRI 5.0 (XML over TCP) to the registry instead of EPP (`rpp_backend: rri`). The RPP
API is the same, with the `de.denic.rpp.rri` extension ([rri-extension.md](../rri/rri-extension.md), `src/extensions/rri/`, which `config/backends/rri.yaml` registers) for what RRI
holds and RPP has no place for; what RRI lacks answers 501. The messages of the registry are in generic extensions of the tree
`io.github.pawel-kow.rpp.<name>` ([docs/extensions/](../extensions/), `src/extensions/messages/`, `domain_lock/`, `registry_changes/`, `authinfo/`, `release/`, `verification/`, `delegation_check/`):
the Component Objects of the message types (`messages`), and the types for the lock of a domain name (`domain-lock`) and the changes
the registry made to objects (`registry-changes`), and the authorisation information of a domain name (`authinfo`: the two Process Objects `authInfoProcess` and `authInfoDirectToRegistrantProcess` and their message types), the release of a domain name (`release`: the Process Object `releaseProcess` and `domainReleaseMessage`, to which rri adds `keepNameservers`), and the verification of contacts and domain names (`verification`: the member `verifications` of a contact, the Process Object `verificationProcess` and `domainStatusMessage`, `contactVerificationMessage`, whose DENIC lists the rri profile constrains), and the delegation check of a domain name (`delegation-check`: the Process Object `delegationCheckProcess`, which reads the deletion deadline of a failed domain and repeats the check, and `domainExpiryWarningMessage`, `domainExpiryMessage`), which the `rri` preset offers with the rri extension. The design and the RRI facts are in [docs/rri/](../rri/).

A third backend, `rpp_backend: sqlite`, is a test bed for protocol features: bare RPP over a SQLite database, with no
registry behind it and none of the drafts' data objects. Its objects are the planets and satellites of a demo extension
(`org.example.rpp.extension.planets`, [docs/demo/planets-extension.md](../demo/planets-extension.md)), which a
deployment registers by its configuration (`rpp_extensions`); see
[architecture.project.md](architecture.project.md#registered-extensions).

The stack is Connexion 3 (ASGI) on Flask and Starlette middleware, served by
uvicorn.

Protocol notes and open design questions are in
[RPP_IMPLEMENTATION_NOTES.md](../../RPP_IMPLEMENTATION_NOTES.md).
