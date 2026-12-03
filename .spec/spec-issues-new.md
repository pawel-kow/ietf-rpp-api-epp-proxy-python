# Spec issues: not yet filed

Points in the RPP drafts that could not be implemented, or where the intended behaviour is unclear, and that have no
issue in the repository of the draft yet. Each entry says what the proxy does today.

When an entry is filed (a new issue, or a comment on an existing one), it moves to
[spec-issues-linked.md](spec-issues-linked.md) with an **Upstream:** line, see
[specification.project.md](../docs/agents/specification.project.md#spec-issues).

## Presets, profiles and extensions

The accepted proposals of #174 (`.spec/proposals/174-presets/`) replace the profile model of the drafts (core §12.4, §14,
json §6.11, §7.2, data-objects §2.8, §15) and the two sections about profile signalling in [spec-issues-linked.md](spec-issues-linked.md#profile-signalling-with-the-rpp-profile-header),
which describe the drafts as they were. The proxy follows the proposals, with the following.

- **Preset Schema and the injection.** Json C5 declares `schema` of the Preset Data Object as `{ "type": "object", "readOnly": true }`.
  The injection of `unevaluatedProperties: false` (json §4.9.1) at every object-schema node makes that object accept no member, so
  the embedded schema (`includeElements=schema`) would be refused. **Proxy:** `.spec/auto` has `"additionalProperties": true` there.
- **Published schema.** The proposals say the Preset Schema has no `unevaluatedProperties` and a validator adds them (json C6).
  **Proxy:** follows that. The effective schema of an earlier proxy (the `profile-schemas` extension) published them, and is removed.
- **An extension used outside the preset.** Core RC4 says 400 as for any non-conforming content, and no result code. **Proxy:** a path of
  a data object of an extension that the preset does not contain is 400 `02001`, the code the proxy gives to content that fails the schema
  (`_default_result` in `problem.py`), where the profile model gave 501 `02307`. A data object the backend does not hold stays 501 `02307`.
- **The native media type.** Core C5 says the client lists `application/schema+json` or a range that includes it. **Proxy:** that, or no
  `Accept`, else 406 `02004`; `application/json` does not include it, so it is a 406, where the profile schema endpoint of the proxy accepted
  it. The most specific range decides (`application/schema+json;q=0, */*` is a 406). The request is outside preset signalling in both
  methods (core RC7), and public (RC3: server policy).
- **Operations a profile makes unavailable.** Core RC6 says 02308. **Proxy:** not implemented: no Profile Schema of the proxy makes an
  operation unavailable. The prose constraints of the EPP Compatibility Profile (the Read of a Restore Process, the transfer operations)
  keep 501 or the backend's error, as the issue decided.
- **The EPP Compatibility Profile Schema** is the one of draft-kowalik-rpp-epp-compatibility, in full: the check at start (json C6: a
  profile sub-schema declares no property its target does not) found no violation against the bundle, because `Localization` declares the
  members of an entry. The draft's own note about that (SIDN/ietf-rpp-jscontact-profile#36) applies to the draft's text of json, not to
  the bundle of the proxy. Under the EPP compatible preset what the schema refuses is 422 `02308`, where the mapper answered 501 or 400
  before: a contact PATCH that removes `name` (501 `02102` to 422), a restore report without `restoreTime` or with one statement (400
  to 422). A preset without the profile keeps the mapper's answer.
- **Result code and `type` of the error.** The proposals' example uses `type` `https://rpp.example/problems/profile-constraint`. **Proxy:**
  the error `type` stays `urn:ietf:params:rpp:error`, as for every error, with `result` `02308`, `paths` and `profile`. The reason holds no
  value of the request.
- **`url`.** The Profile Data Object requires `url` (data-objects C8), and the IANA registries do not exist. **Proxy:** the documents the
  proposals name as the specification: `https://datatracker.ietf.org/doc/draft-kowalik-rpp-epp-compatibility/` for the profile, and
  `https://datatracker.ietf.org/doc/draft-ietf-rpp-data-objects/` for the presets `base` and `epp-compatible`. A private preset has none.
- **An attribution.** A request that breaks the constraints of several profiles names the first profile (bases first) whose Profile Schema
  alone refuses it, and none where only their conjunction does (core: "a server can omit the field").
- **A constraint stated by RPP and by a profile.** Core §Extensions and Profiles of a Request says a request that conforms to the preset
  but breaks a constraint that RPP or an extension defines "is rejected as defined for that constraint, and not with 02308". Json §Profiles
  and Validation, read literally, makes every failure of step 2 a broken profile constraint, so a request that breaks both a rule of RPP
  that the schema cannot express (the JSContact profile: US-ASCII, the key sequence, the keys and features of a phone) and the Profile
  Schema of the EPP Compatibility Profile (which repeats it as a pattern) would be 422. **Proxy:** follows core: the checks that RPP or
  an extension defines and the schema cannot express run before step 2, on create, PUT and the patched object, and answer 400 `02001`
  under every preset. Json should say that step 2 excludes what RPP or an extension of the preset already states. A constraint only
  a profile states stays 422, also where an EPP mapper would have refused it before presets (a missing `name` or `emails`, a restore
  report without `restoreTime` or with one statement, core's own example for the last).
- **Extension Schemas, a whitelist.** Json §Extension Framework (json.md:300-304) forbids three things and leaves the rest open. **Proxy:**
  the check at start is stricter, a whitelist applied to the sub-schema and, recursively, to what `allOf`, `anyOf`, `if`, `then`, `else` and
  the values of `dependentSchemas` reach: metadata, `type` `object`, `properties` (not of a member the base declares), `required`,
  `dependentRequired` and `dependentSchemas` over the extension's own members, `patternProperties` that match no member of the base, open
  `additionalProperties` and `unevaluatedProperties`, and the schema `true`. It refuses the rest, among it `not` (also over the extension's
  own members, which would be additive), `oneOf` (branches that are each allowed can exclude each other, so that no base object matches),
  an empty `allOf` or `anyOf`, `const`, `enum`, `propertyNames`, `minProperties`, `maxProperties`, `type` other than `object`, and the
  schema `false`. A whitelist cannot let a schema that constrains the base slip through by a keyword the check did not think of.
- **Responses.** The proposals do not say whether a response is validated against the profiles. **Proxy:** never; a response is validated
  against the preset schema without profiles.
- **An operation a profile makes unavailable on an object the server does not offer.** Core RC6 refuses an operation that an
  applicable profile makes unavailable with 02308, and does not say what wins over 501 when the server does not offer the object
  at all. The DENIC RRI profile (`docs/rri/rri-profile.md`, #183) makes every operation of the Host Data Object unavailable.
  **Proxy:** keeps 501 (`02307`, the host transfer `02101`) under every preset, also under `rri-strict`.
- **A constraint stated by an extension and by a profile.** The DENIC RRI extension requires a server to reject the `contacts` labels
  `generalRequest` and `abuse`, and the DENIC RRI profile allows only `registrant`. Core says a constraint an extension defines is
  rejected as defined for it, and not with 02308. **Proxy:** under `rri-strict` the labels `generalRequest` and `abuse` stay 501
  `02102` (the extension's check runs after step 1 and before step 2, as the checks of RPP do), any other label but `registrant` is 422 `02308`. Guidelines C10 says an extension does not constrain, so the extension's
  sentences on `contacts` belong in the profile, which a later revision of the extension could do (it changes the preset `rri`).
  A partial update that adds a host reference or a label other than `registrant` is 501 `02102` under `rri-strict` too, because the
  refusal that needs no read comes first (as for every profile); a create or a full update with them is 422 `02308`, and so is the
  removal of the registrant by a partial update. The drafts do not say which of the two wins for a partial update.
- **A required extension that a profile relies on without constraining it.** The guidelines require an extension of a profile that
  constrains a definition of it. The DENIC RRI profile constrains base definitions only, but relies on the meaning of the label
  `registrant` that the extension defines. **Proxy:** the profile lists `de.denic.rpp.rri` as a required extension.
- **Cardinality `0` of a `0+` data element.** The guidelines show `0-1` constrained to `0` only, and no draft says whether an empty
  array has cardinality 0. **Proxy:** the DENIC RRI profile refuses the member `nameservers` itself (`false`), also as an empty array.

## The body schemas of every preset in OpenAPI

- Core §Preset Signalling lets a client choose the preset of a request, and the body schemas differ per preset (its extensions and
  profiles). Neither core nor json says how a server's OpenAPI document shows the presets other than its default, and OpenAPI 3.1 can
  choose a body schema by the media type, never by a header. Findings of #205 (OpenAPI 3.1, Connexion 3.2; UIs Swagger UI 5.17.14
  and 5.35.0, Scalar 1.80.0 and 1.76.4, Stoplight Elements 9.0.29, RapiDoc 14.1.0, Redoc 3.1.0, in a browser against the demo):
  - Media type signalling, one document with a `content` entry per preset keyed by `application/rpp+json; preset=…; preset-version=…`:
    valid OpenAPI 3.1. Connexion drops the parameters before it looks up the body schema (only such keys: 415 for every request;
    with a bare key as well: every preset validated with the bare key's schema). Swagger UI, Elements and RapiDoc send the chosen
    preset's `Content-Type` (and `Accept`); Redoc shows the schema per entry and sends nothing; Scalar's test client always sends the
    first entry. Possible, but not in every UI.
  - Header signalling, one document: not possible. `oneOf` of the presets' schemas without a discriminator refuses a body valid under
    two presets and `anyOf` accepts a member of an extension under a preset without it; no UI ties an `RPP-Preset` enum to the body
    (the `oneOf` branch is a choice of its own) or reads an `x-` map.
  - Both methods, one document per preset (the preset's `RPP-Preset` as the only value of the parameter, or its media type as the
    key of every body): possible. Swagger UI (definition selector) and Scalar (source switcher) offer them and send the preset;
    Elements, RapiDoc and Redoc have no selector.
  - Media type signalling with a request without a body (a read): the request preset is that of `Content-Type`, so the request
    must carry one, which OpenAPI does not let a document state (a header parameter `Content-Type` "SHALL be ignored") and a UI
    does not send. Without it the request preset is the default one, and an `Accept` that names only the document's preset is a 400.
- **Proxy:** one document per offered preset, `/openapi/{preset-id}.json` and `.yaml` (outside the RPP paths), stating the preset
  as the server's signalling takes it: header, `RPP-Preset` required with the preset as its only value; media type, every RPP body
  keyed by the preset's media type, no `RPP-Preset` parameter, and every operation without a request body given a required
  `Content-Type` header parameter of that media type (against OpenAPI's "SHALL be ignored": Scalar sends it, and a read then has the
  document's preset). A preset's document leaves out the objects of extensions the
  preset does not contain (a request to them is a 400 under it). `/openapi.json` stays the default preset's. `/ui/` is Scalar with a
  source per preset. Routing and validation are unchanged: Connexion routes with the bare media type, and the body validators
  validate with the signalled preset.

## A profile that constrains a definition reached only by reference

- Json (§Profile Schema) lets `rpp:constraints` name a definition of RPP or of an extension the profile requires, and the
  guidelines (extension-guidelines.md C10) say such a profile requires that extension. Neither says whether the definition
  may be one that no Extension Mapper names, but that other definitions only reach by `$ref`: a Component Object inside a
  data element that an extension adds, such as the Verification Information Object of the contact's `verifications`.
- **Proxy (#264):** the DENIC RRI profile constrains `ext.verification.verificationInformation.create` of
  `io.github.pawel-kow.rpp.verification` (the values of a verification) as well as `ext.verification.contact.create`
  and `.update` (their number), by the `$id` of that extension, as the demo profile habitable-atmospheres constrains
  `atmosphere` of the planet atmosphere extension. The constraint is composed in place (`allOf` at that definition), so it
  applies wherever the definition is referenced, and a request that breaks it is refused with 02308. Json should say that a
  constrained definition can be any definition of the schema, and that the constraint applies at every reference to it.

## Message types of an extension

- Data-objects §5 says extensions should define new message types on the Base Message Object, but json gives them no extension
  point: the `data` of `message.read` and `message.create` (json §6.8) is a fixed `oneOf` of the base message types, and an
  Extension Mapper (json §7.1) only adds properties to a definition, so it cannot add a branch to that union.
- **Proxy (RRI, #248):** the schema document of an extension maps the identifier of each of its message types to its
  definition in a new member `rpp:messages`, and the Effective Schema of `message.read` and `message.create` adds a reference to
  each mapped definition to the `oneOf` of `data`. Json should define such a member, or say that every definition that extends
  `baseMessage` joins the union.
- Data-objects §2.5 does not say whether a derived object may restate an inherited data element with a derived Data Type, or
  leave out an inherited element. The Bulk Base Message Object of `io.github.pawel-kow.rpp.messages` holds a list of Object Reference
  Objects, the expiry message types of `io.github.pawel-kow.rpp.delegation-check` restate the list with Dated Object Reference Objects, and the message
  types that extend it leave out `objectType` and `objectId` of the Base Message Object. Json §6.2.16 says the schema of each message type repeats the inherited elements.
- **Proxy:** the bulk message types declare neither `objectType` nor `objectId`, so a message with them fails the schema.
- Message type identifiers of extensions share one namespace with those of the base, with no registry and no prefix rule
  (data-objects §15.3.3 only says the `type` value "MUST be a valid identifier for an RPP message component").
- Core §16.10.1 does not say what a Query answers whose `type` values name only message types the server never sends.
- **Proxy (RRI):** as an empty queue. A value that names a message type of an extension the preset of the response lacks is such a type,
  so under `base` a Query of `domainLockMessage` alone is an empty queue. Where the data of a message read for a requested type fails its
  definition, the message is a `serviceNoticeMessage` and does not match the `type`: the Query answers it all the same, so that it can be
  acknowledged (a deviation from core §16.10.1).
- Core §16.1.7 (rule 7) and §16.10.1 say a parameter of 0 or more values is repeated, one value each. The OpenAPI (TypeSpec) states
  `explode: false` for `type`, which is the comma-separated form.
- **Proxy:** takes both: every repeated value is split on commas, empty parts are dropped. The generated OpenAPI should state `explode: true`.

## Two-step validation of a patch

- Json §Profiles and Validation defines the two steps for a request. It does not say what a JSON Patch, which is not a message of the schema,
  is validated as, nor what a profile constraint on a data element the server manages (`provMetadata`, `processes`) means for an object a
  client patched or replaced, which carries the server's own members.
- **Proxy:** a create, a PUT and the object a PATCH results in (the read representation, patched) go through both steps. For a patched or
  replaced object a failure of step 2 that concerns a read-only member of the base definition or the extension, which the server manages,
  is not the client's and is ignored. Under a preset with applicable profiles the patch of a contact, a domain or a host is always applied
  to the object read for it, also where it needs no read without profiles (a status, the authInfo, a phone or the email), so that the
  profiles are enforced on every request (core, Extensions and Profiles of a Request). The native patch of an extension that has no read
  (the planets extension, D24) has no object: the value of each operation is checked against the profiles as the member it sets (a
  error reported at the member's own path or below it counts), and the removal of a member that an applicable profile lists in an
  unconditional `required` (its top level and its `allOf` branches, not `if`, `then`, `else`, `anyOf`, `oneOf` or `not`) is refused with that
  profile, also for the patch of a domain, a contact and a host, whose removal of a whole member the object read for the patch (which a profile may not constrain, as a read of a foreign domain has no registrant) would not show. A constraint reported at the root of the object (`not` that forbids a member, `if` and `then`, `dependentRequired` and
  other constraints between members) is not enforced on a native patch.

## Failed delegation of a domain name

- A registry can register a domain name whose predelegation check failed, hold it out of the zone and delete it at a
  deadline unless a later check passes (DENIC RRI status `failed`, [rri-5.0-reference.md](../docs/rri/rri-5.0-reference.md) §5.3).
  Data-objects §9.3.1 defines `inactive` as "delegation information has not been associated with the object", while such a
  domain has name servers, and no status value says that the delegation was refused. The drafts define no operation that
  repeats a check the server runs: an Update without a change (data-objects §11.3) has no defined effect.
- **Proxy (RRI, #265):** the domain name has the status `inactive` with `due` = the deletion deadline. The
  `io.github.pawel-kow.rpp.delegation-check` extension adds `delegationCheckProcess`: a Read at `latest` (result `failed`,
  `deletionDeadline`, otherwise 404) and a Create that repeats the check (200 without `Location` and result `passed`, a
  failing check 422 `02306`, a domain that is not failed 409 `02304`), served on RRI by an INFO and an UPDATE with the same
  data, which is not atomic.
