%%%
title = "Delegation Check Extension for the RESTful Provisioning Protocol (RPP)"
abbrev = "RPP Delegation Check"
area = "Applications and Real-Time"
workgroup = "Network Working Group"
submissiontype = "IETF"
keyword = ["RPP", "provisioning", "registry", "extension", "delegation", "DNS"]
TocDepth = 4
date = 2026-12-02

[seriesInfo]
name = "Internet-Draft"
value = "draft-kowalik-rpp-delegation-check-00"
stream = "IETF"
status = "informational"

[[author]]
initials="P."
surname="Kowalik"
fullname="Pawel Kowalik"
organization = "DENIC"

%%%

.# Abstract

This document defines a private extension of the RESTful Provisioning Protocol (RPP) for a server that checks the DNS data of a domain name before it publishes the delegation of the domain name, and that holds a domain name whose check failed without publishing its delegation until a deadline, after which it deletes the domain name. The extension defines a Process Object of the Domain Name Data Object, with which the sponsoring client reads the deadline and asks the server to repeat the check. It also defines message types, which notify the sponsoring client that such domain names will be deleted and that they were deleted.

{mainmatter}

# Introduction {#introduction}

This section states the purpose of the extension, the specifications it builds upon, and the reasons for the extension points it uses.

The RESTful Provisioning Protocol (RPP) is defined by [@!I-D.ietf-rpp-core], [@!I-D.ietf-rpp-data-objects], and [@!I-D.ietf-rpp-json]. This document follows the extension specification format of [@!I-D.wullink-rpp-extension-guidelines, section 9]. It builds on the message components extension [@!RPP-MESSAGES], whose Dated Object Reference Object and Bulk Base Message Object its message types use, and whose rules for the message types of a dependent extension apply to its message types.

A server can check the DNS data of a domain name, such as whether its name servers are reachable and answer authoritatively for it, before it publishes the delegation of the domain name in the DNS. When the check fails, the server can still register the domain name, hold it without publishing its delegation, and delete it at a deadline unless a later check passes. The name servers of the domain name can also become correct without a change of the domain name, for example when their operator configures them, so that a client needs a way to ask the server to check the domain name again. The base specifications define no object for the deadline and no operation that repeats the check: an Update of the domain name [@!I-D.ietf-rpp-data-objects, section 11.3] that changes nothing has no defined effect.

The server informs the sponsoring client before it deletes such a domain name, and when it deleted it, and can name several domain names in one notification. The Expiration Deletion Message Object [@!I-D.ietf-rpp-data-objects, section 9.19.5] names one object, and a Service Notice Message Object carries no structured data.

This extension defines a Process Object for the check and message types for the notifications. How the server checks the DNS data, which operations of the domain name run the check, and the time between a failed check and the deletion are matters of server policy and out of scope of this extension.

## Conventions and Terminology {#terminology}

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT", "SHOULD", "SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED", "MAY", and "OPTIONAL" in this document are to be interpreted as described in BCP 14 [@!RFC2119] [@!RFC8174] when, and only when, they appear in all capitals, as shown here.

Terms of the RPP data model, such as Data Object, Component Object, Process Object, data element, cardinality, mutability, Identifier, Unique Identifier, Reference, Owner Data Object, This Object, and message type, are used as defined in [@!I-D.ietf-rpp-data-objects]. The terms Extension Mapper (`rpp:extends`) and Effective Schema are used as defined in [@!I-D.ietf-rpp-json]. The message components extension is the extension `io.github.pawel-kow.rpp.messages` [@!RPP-MESSAGES], and the term dependent extension is used as defined there.

The following terms are used in this document:

Delegation check
: A check by the server of the DNS data of a domain name, such as its name servers, before the server publishes the delegation of the domain name in the DNS. It is also known as a predelegation check.

Failed delegation
: The state of a domain name whose most recent delegation check failed. The server holds the domain name and does not publish its delegation, and deletes the domain name at its deletion deadline unless a delegation check passes before.

Deletion deadline
: The date and time at which the server deletes a domain name with a failed delegation.

## Choice of Extension Points {#choice}

This section is non-normative.

The failed delegation of a domain name is defined as a new Process Object of the Domain Name Data Object, the Delegation Check Process Object (#delegation-check-process), and not as a data element of the domain name. It exists only while the delegation of the domain name has failed, it has a deadline, and the repetition of the check is an action of the server and not a change of the data of the domain name. Its Read returns the deadline, and its Create repeats the check, as the uniform interface operations of a Process Object [@!I-D.ietf-rpp-core, section 16.1.4] do for other processes.

The Delegation Check Process Object has a Result, although a Read always returns the Result `failed`: the same object is the output of the Create, whose Result is `passed`, because a Create whose check fails is refused (#delegation-check-process-create).

The status of the domain name shows the failed delegation as well (#domain-name-data-elements), so that a client that reads the domain name learns of it without a Read of the Process Object.

The notifications are defined as message types that extend the Bulk Base Message Object of the message components extension [@!RPP-MESSAGES], because a server notifies the sponsoring client of several domain names at once. Each domain name is a Dated Object Reference Object, whose Date is its deletion deadline, so that the notification of several domain names with different deadlines is one message. The Expiration Deletion Message Object [@!I-D.ietf-rpp-data-objects, section 9.19.5] reports the deletion of one object after the expiry of its registration period, which is a different event.

The extension is a dependent extension of the message components extension, which states how its message types become part of the Message Data Object and of the `data` property of its JSON representation.

# Extension Overview {#overview}

This section identifies the extension.

| Field                | Value |
| -------------------- | ----- |
| Name                 | RPP Delegation Check |
| Identifier           | `io.github.pawel-kow.rpp.delegation-check` |
| Version              | 0.1.0 |
| RPP version          | [@!I-D.ietf-rpp-core], [@!I-D.ietf-rpp-data-objects], [@!I-D.ietf-rpp-json] |
| Schema `$id`         | <https://github.com/pawel-kow/ietf-rpp-api-epp-proxy-python/blob/main/.spec/delegation-check-extension.schema.json> |
| Changed base objects | `domainName`, `processes`, `message` |
| New objects          | `delegationCheckProcess`, `domainExpiryWarningMessage`, `domainExpiryMessage` |
Table: Extension Overview

A server that offers a preset with this extension MUST offer the message components extension `io.github.pawel-kow.rpp.messages` [@!RPP-MESSAGES] in the same preset, in version 0.1.0 or a later version with the same major version. The message types of (#message-types) refer to its Component Objects.

# External Data Types {#external-data-types}

None.

# Result Codes {#result-codes}

None. The extension uses the result codes of [@!I-D.ietf-rpp-core, section 18].

# Problem Details {#problem-details}

None.

# HTTP Headers {#http-headers}

None.

# Discovery Document {#discovery}

A server that supports the extension lists it in the `extensions` of its Discovery document with the values of (#overview), in each preset that contains it. It lists no object in `objects`.

# Updated Data Objects {#updated-data-objects}

This section states the additions of the extension to the Domain Name Data Object, the Processes Object, and the Message Data Object.

## Domain Name Data Object {#domain-name}

* Identifier: domainName

### Data Elements {#domain-name-data-elements}

None. The extension adds no data element to the Domain Name Data Object.

While a domain name has a failed delegation, a server that supports the extension MUST include the status value `inactive` in its Status (`status`) [@!I-D.ietf-rpp-data-objects, section 9.3], with the Deletion Deadline (#delegation-check-process-data-elements) as its Due (`due`) when the Delegation Check Process Object has one.

### Operations {#domain-name-operations}

None.

### Processes {#domain-name-processes}

The Domain Name Data Object supports, in addition to the Process Objects of [@!I-D.ietf-rpp-data-objects, section 11.4], the Process Object of (#new-process-objects).

## Processes Object {#processes}

* Identifier: processes

### Data Elements {#processes-data-elements}

The following data element is added to the Processes Object [@!I-D.ietf-rpp-data-objects, section 9.16], as it requires for the Process Objects that an extension defines.

* Delegation Check Processes
  * Identifier: delegationCheckProcess
  * Cardinality: 0+
  * Mutability: read-only
  * Data Type: Aggregation[Delegation Check Process Object]
  * Direct Access: true
  * Description: The delegation check processes of the owning domain name.
  * Constraints: (None)

This data element appears only in the Processes Object of a Domain Name Data Object.

## Message Data Object {#message}

* Identifier: message

The message types of (#message-types) are message types of a dependent extension. The Data of a message, the values of the Message Type parameter (`type`) of the Query operation, and the Read and Delete operations follow the rules of the message components extension for them [@!RPP-MESSAGES]. A server that supports the extension sends the notification of an event that a message type of (#message-types) describes as a message of that type.

# New Data Objects {#new-data-objects}

This section defines the message types of the extension. A server uses each of them as the Data (`data`) of a Message Data Object [@!I-D.ietf-rpp-data-objects, section 15].

## Message Types {#message-types}

| Identifier | Extends | Objects |
| ---------- | ------- | ------- |
| `domainExpiryWarningMessage` | `bulkBaseMessage` | several domain names |
| `domainExpiryMessage` | `bulkBaseMessage` | several domain names |
Table: Message Types of the Extension

`bulkBaseMessage` is the Bulk Base Message Object of the message components extension [@!RPP-MESSAGES].

### Domain Expiry Warning Message Object {#domain-expiry-warning-message}

* Name: Domain Expiry Warning Message Object
* Identifier: domainExpiryWarningMessage
* Extends: Bulk Base Message Object [@!RPP-MESSAGES]
* Description: Notification for the sponsoring client that domain names with a failed delegation will expire and be deleted on the given dates.
* Data Elements:
  * Objects
    * Identifier: objects
    * Cardinality: 1+
    * Mutability: read-only
    * Data Type: Dated Object Reference Object [@!RPP-MESSAGES]
    * Description: The domain names that will expire, each with the date and time of its expiry.
    * Constraints:
      * The Object Type of each entry MUST be `domainName`.

The date and time of the expiry of a domain name is its deletion deadline, the Deletion Deadline (`deletionDeadline`) of its Delegation Check Process Object. The server sends the message before the deletion deadline, at a time of its policy.

### Domain Expiry Message Object {#domain-expiry-message}

* Name: Domain Expiry Message Object
* Identifier: domainExpiryMessage
* Extends: Bulk Base Message Object [@!RPP-MESSAGES]
* Description: Notification for the sponsoring client that domain names with a failed delegation expired and were deleted.
* Data Elements:
  * Objects
    * Identifier: objects
    * Cardinality: 1+
    * Mutability: read-only
    * Data Type: Dated Object Reference Object [@!RPP-MESSAGES]
    * Description: The domain names that expired, each with the date and time of its expiry.
    * Constraints:
      * The Object Type of each entry MUST be `domainName`.

# Updated Process Objects {#updated-process-objects}

None.

# New Process Objects {#new-process-objects}

This section defines the Process Object that the extension introduces. Its Owner Data Object is the Domain Name Data Object.

## Delegation Check Process Object {#delegation-check-process}

* Name: Delegation Check Process Object
* Identifier: delegationCheckProcess
* Unique Identifier: processId
* Extends: Base Process Object
* Description: Represents the delegation check of a domain name with a failed delegation, with its deletion deadline. Reading this object returns the deadline, and creating it repeats the delegation check.

### Data Elements {#delegation-check-process-data-elements}

* Result
  * Identifier: result
  * Cardinality: 1
  * Mutability: read-only
  * Data Type: String
  * Description: The result of the most recent delegation check of the domain name.
  * Constraints:
    * The value MUST be `failed` or `passed`.
* Deletion Deadline
  * Identifier: deletionDeadline
  * Cardinality: 0-1
  * Mutability: read-only
  * Data Type: Timestamp
  * Description: The date and time at which the server deletes the domain name unless a delegation check passes before.
  * Constraints:
    * The value MUST NOT be present when the Result is `passed`.

A domain name has at most one Delegation Check Process Object, which exists while the domain name has a failed delegation. A delegation check that passes ends the failed delegation, and with it the Delegation Check Process Object. The server MUST NOT delete the domain name at the deletion deadline of a failed delegation that ended.

When the domain name has a failed delegation and the server deletes it at a deadline, the Read output MUST contain the Deletion Deadline. Before the deletion deadline, the server informs the sponsoring client with a message whose Data is a Domain Expiry Warning Message Object (#domain-expiry-warning-message), and when it deleted the domain name, with a Domain Expiry Message Object (#domain-expiry-message).

### Operations {#delegation-check-process-operations}

The server MUST reject a Create or a Read of a client other than the sponsoring client with HTTP status code 403 (Forbidden) and RPP result code 02201 [@!I-D.ietf-rpp-core, section 18], whether or not the domain name has a failed delegation.

#### Create {#delegation-check-process-create}

* Identifier: create

The Create operation repeats the delegation check of a domain name with a failed delegation, with the DNS data that the domain name has.

* Input:
  * Reference: Owner Data Object
  * Object: Delegation Check Process Object
* Output:
  * Object: Delegation Check Process Object
* Authorisation:
  * Only the sponsoring client is authorised to perform this operation.

The server MUST reject a Create for a domain name without a failed delegation with HTTP status code 409 (Conflict) and RPP result code 02304 [@!I-D.ietf-rpp-core, section 18], and MUST NOT run a delegation check or change the domain name.

When the delegation check passes, the server ends the failed delegation, and publishes the delegation of the domain name when no other process of the server, such as a risk assessment, holds it back. The output contains the Result `passed` and no Deletion Deadline.

When the delegation check fails, the server MUST reject the Create with HTTP status code 422 (Unprocessable Content) and RPP result code 02306 [@!I-D.ietf-rpp-core, section 18], and MUST NOT change the data of the domain name other than its Provisioning Metadata (`provMetadata`), nor its deletion deadline. The problem details [@!I-D.ietf-rpp-core] can state why the check failed.

A client that changes the DNS data of the domain name, for example its name servers, uses the Update operation of the Domain Name Data Object [@!I-D.ietf-rpp-data-objects, section 11.3]. Whether that Update runs a delegation check is a matter of server policy.

#### Read {#delegation-check-process-read}

* Identifier: read

The Read operation returns the result of the most recent delegation check of a domain name with a failed delegation, and its deletion deadline.

* Input:
  * Reference: This Object
* Output:
  * Object: Delegation Check Process Object
* Authorisation:
  * Only the sponsoring client is authorised to perform this operation.

The output contains the Result `failed`. The server MUST respond to a Read for a domain name without a failed delegation as for a Process Object that does not exist, with HTTP status code 404 (Not Found) and RPP result code 02303 [@!I-D.ietf-rpp-core, section 18].

The Update and Delete operations are not supported.

# Endpoints {#endpoints}

This section lists the endpoints that result from the new Process Object, derived by the rules of [@!I-D.ietf-rpp-core, section 16.1]. The `plural()` function applied to the Identifier `delegationCheckProcess` gives the path segment `delegationCheckProcesses`. This section is non-normative.

| Operation                                      | HTTP Method | URL path                                                     |
| ---------------------------------------------- | ----------- | ------------------------------------------------------------ |
| Delegation Check: create                       | POST        | /domainNames/{id}/processes/delegationCheckProcesses         |
| Delegation Check: read                         | GET         | /domainNames/{id}/processes/delegationCheckProcesses/latest  |
Table: Endpoints of the Process Object

A server that assigns no Process ID exposes no process resource. It responds to a Create of the Delegation Check Process Object with HTTP status code 200 (OK) and without a `Location` header field [@!I-D.ietf-rpp-core, section 16.1.4], and serves the Read of a Delegation Check Process Object at `latest` only.

The message types of the extension add no endpoints: a client retrieves them at the messages endpoint [@!I-D.ietf-rpp-core, section 16.10] and selects them with the `type` query parameter.

Example Delegation Check read request:

```http
GET /domainNames/foo.example/processes/delegationCheckProcesses/latest HTTP/1.1
Host: rpp.example
Authorization: Bearer <token>
Accept: application/rpp+json
RPP-Cltrid: ABC-12360
```

Example Delegation Check create request:

```http
POST /domainNames/foo.example/processes/delegationCheckProcesses HTTP/1.1
Host: rpp.example
Authorization: Bearer <token>
Accept: application/rpp+json
Content-Type: application/rpp+json
RPP-Cltrid: ABC-12361
Content-Length: 42
```

Example Delegation Check create response for a check that passed:

```http
HTTP/1.1 200 OK
Date: Wed, 02 Dec 2026 12:00:00 GMT
Content-Type: application/rpp+json
RPP-Svtrid: XYZ-12361
RPP-Cltrid: ABC-12361
RPP-Code: 01000
```

Example Delegation Check create response for a check that failed:

```http
HTTP/1.1 422 Unprocessable Content
Date: Wed, 02 Dec 2026 12:00:00 GMT
Content-Type: application/problem+json
RPP-Svtrid: XYZ-12362
RPP-Cltrid: ABC-12362
RPP-Code: 02306
```

Example request for the oldest message about the expiry of domain names with a failed delegation:

```http
GET /messages?type=domainExpiryWarningMessage&type=domainExpiryMessage HTTP/1.1
Host: rpp.example
Authorization: Bearer <token>
Accept: application/rpp+json
RPP-Cltrid: ABC-12363
```

# JSON Schema {#json-schema}

This section defines the JSON representation of the new and updated objects, following the rules of [@!I-D.ietf-rpp-json, section 4] and the Extension Framework of [@!I-D.ietf-rpp-json, section 7].

The extension defines one JSON Schema document, <https://github.com/pawel-kow/ietf-rpp-api-epp-proxy-python/blob/main/.spec/delegation-check-extension.schema.json>. Every definition of the extension has the prefix `ext.delegationCheck.`. It refers to the Dated Object Reference Object of the message components extension by its name, `#/$defs/ext.messages.datedObjectReference.read` [@!RPP-MESSAGES].

## Extension Mapping {#extension-mapping}

The Extension Mapper maps the base definition of the Processes Object to the definition of the extension:

```json
{
  "rpp:extends": {
    "#/$defs/processes.read": "#/$defs/ext.delegationCheck.processes.read"
  }
}
```

The key of the Extension Mapper and the `$ref` values refer to the base definitions by their keys in the shared `$defs` object [@!I-D.ietf-rpp-json, section 4.10], because the JSON Schema document of the base specifications has no `$id` yet.

The schema document states the Name, Identifier, and Version of (#overview) in the property `rpp:extension`. The New objects are a Process Object and message types, and `objects` names only Data Objects:

```json
{
  "rpp:extension": {
    "name": "RPP Delegation Check",
    "id": "io.github.pawel-kow.rpp.delegation-check",
    "version": "0.1.0",
    "objects": []
  }
}
```

## Message Type Mapping {#message-type-mapping}

The schema document maps the Identifier of each message type of the extension to its definition in the member `rpp:messages`, as the message components extension defines for a dependent extension [@!RPP-MESSAGES]:

```json
{
  "rpp:messages": {
    "domainExpiryWarningMessage": "#/$defs/ext.delegationCheck.domainExpiryWarningMessage.read",
    "domainExpiryMessage": "#/$defs/ext.delegationCheck.domainExpiryMessage.read"
  }
}
```

## Processes Object {#json-processes}

Read response schema:

<!-- definition ext.delegationCheck.processes.read -->
```json
{
  "$defs": {
    "ext.delegationCheck.processes.read": {
      "type": "object",
      "properties": {
        "delegationCheckProcess": {
          "type": "array",
          "items": { "$ref": "#/$defs/ext.delegationCheck.delegationCheckProcess.reference" },
          "readOnly": true
        }
      }
    }
  }
}
```

## Delegation Check Process Object {#json-delegation-check-process}

### Create

Create request schema:

<!-- definition ext.delegationCheck.delegationCheckProcess.create -->
```json
{
  "$defs": {
    "ext.delegationCheck.delegationCheckProcess.create": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "delegationCheckProcess" }
      },
      "required": ["@type"]
    }
  }
}
```

### Read

Response schema of the Read and Create operations:

<!-- definition ext.delegationCheck.delegationCheckProcess.read -->
```json
{
  "$defs": {
    "ext.delegationCheck.delegationCheckProcess.read": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "delegationCheckProcess", "readOnly": true },
        "processId": { "type": "string", "readOnly": true },
        "result": { "type": "string", "enum": ["failed", "passed"], "readOnly": true },
        "deletionDeadline": { "type": "string", "format": "date-time", "readOnly": true }
      },
      "required": ["@type", "result"]
    }
  }
}
```

The rule that a Delegation Check Process Object with the Result `passed` has no Deletion Deadline, and that a Read returns the Result `failed`, is not expressed in this schema (#delegation-check-process-data-elements).

### Reference

<!-- definition ext.delegationCheck.delegationCheckProcess.reference -->
```json
{
  "$defs": {
    "ext.delegationCheck.delegationCheckProcess.reference": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "delegationCheckProcess" },
        "processId": { "type": "string", "readOnly": true }
      },
      "required": ["@type", "processId"]
    }
  }
}
```

## Message Types {#json-message-types}

Each message type repeats the data elements that it inherits as top-level properties [@!I-D.ietf-rpp-json, section 6.2.16]. A message type that extends the Bulk Base Message Object [@!RPP-MESSAGES] does not declare `objectType` and `objectId`. The value of `objectType` of a referenced object is constrained with `allOf`.

Domain Expiry Warning Message Object:

<!-- definition ext.delegationCheck.domainExpiryWarningMessage.read -->
```json
{
  "$defs": {
    "ext.delegationCheck.domainExpiryWarningMessage.read": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "domainExpiryWarningMessage", "readOnly": true },
        "objects": { "type": "array", "minItems": 1, "items": { "allOf": [{ "$ref": "#/$defs/ext.messages.datedObjectReference.read" }, { "properties": { "objectType": { "const": "domainName" } } }] }, "readOnly": true }
      },
      "required": ["@type", "objects"]
    }
  }
}
```

Domain Expiry Message Object:

<!-- definition ext.delegationCheck.domainExpiryMessage.read -->
```json
{
  "$defs": {
    "ext.delegationCheck.domainExpiryMessage.read": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "domainExpiryMessage", "readOnly": true },
        "objects": { "type": "array", "minItems": 1, "items": { "allOf": [{ "$ref": "#/$defs/ext.messages.datedObjectReference.read" }, { "properties": { "objectType": { "const": "domainName" } } }] }, "readOnly": true }
      },
      "required": ["@type", "objects"]
    }
  }
}
```

# Examples {#examples}

This section is non-normative.

## Delegation Check {#examples-delegation-check}

Example delegation check read response for a domain name with a failed delegation:

<!-- example valid delegationCheckProcess.read -->
```json
{
    "@type": "delegationCheckProcess",
    "result": "failed",
    "deletionDeadline": "2026-12-31T10:15:00Z"
}
```

Example delegation check create request:

<!-- example valid delegationCheckProcess.create -->
```json
{
    "@type": "delegationCheckProcess"
}
```

Example delegation check create response for a check that passed:

<!-- example valid delegationCheckProcess.read -->
```json
{
    "@type": "delegationCheckProcess",
    "result": "passed"
}
```

Example domain name read response, in part, for a domain name with a failed delegation:

```json
{
    "@type": "domainName",
    "name": "foo.example",
    "status": [
        { "@type": "domainStatus", "label": "inactive", "due": "2026-12-31T10:15:00Z" }
    ]
}
```

## Messages {#examples-messages}

Example message read response with a Domain Expiry Warning Message Object about two domain names:

<!-- example valid message.read -->
```json
{
    "@type": "message",
    "id": "02699380-9c7a-11de-8188-9ff72af94906",
    "creationDate": "2026-11-12T00:00:00Z",
    "status": "queued",
    "data": {
        "@type": "domainExpiryWarningMessage",
        "objects": [
            { "@type": "datedObjectReference", "objectType": "domainName", "objectId": "foo.example", "date": "2026-11-19T00:00:00Z" },
            { "@type": "datedObjectReference", "objectType": "domainName", "objectId": "bar.example", "date": "2026-11-19T00:00:00Z" }
        ]
    }
}
```

Example message read response with a Domain Expiry Message Object:

<!-- example valid message.read -->
```json
{
    "@type": "message",
    "id": "02699380-9c7a-11de-8188-9ff72af94908",
    "creationDate": "2026-11-19T00:00:00Z",
    "status": "queued",
    "data": {
        "@type": "domainExpiryMessage",
        "objects": [
            { "@type": "datedObjectReference", "objectType": "domainName", "objectId": "foo.example", "date": "2026-11-19T00:00:00Z" }
        ]
    }
}
```

## Invalid Examples {#examples-invalid}

Example delegation check create request with a Result, which only the server sets:

<!-- example invalid delegationCheckProcess.create -->
```json
{
    "@type": "delegationCheckProcess",
    "result": "passed"
}
```

Example delegation check read response with a Result other than `failed` or `passed`:

<!-- example invalid delegationCheckProcess.read -->
```json
{
    "@type": "delegationCheckProcess",
    "result": "pending",
    "deletionDeadline": "2026-12-31T10:15:00Z"
}
```

Example message read response with a Domain Expiry Message Object that refers to a contact:

<!-- example invalid message.read -->
```json
{
    "@type": "message",
    "id": "02699380-9c7a-11de-8188-9ff72af94907",
    "creationDate": "2026-11-12T00:00:00Z",
    "status": "queued",
    "data": {
        "@type": "domainExpiryMessage",
        "objects": [
            { "@type": "datedObjectReference", "objectType": "contact", "objectId": "DENIC-1000022-HOLDER", "date": "2026-11-12T00:00:00Z" }
        ]
    }
}
```

# IANA Considerations {#iana}

This document has no IANA actions. The extension is a private extension [@!I-D.wullink-rpp-extension-guidelines, section 10], and its Identifier is formed by reverse domain name notation [@!I-D.wullink-rpp-extension-guidelines, section 7] under the domain `pawel-kow.github.io`.

For a standardised version of the extension, the following entries would be registered in the RPP Data Object Registry [@!I-D.ietf-rpp-data-objects].

Object: processes (additions)

Data Elements

| Element Identifier     | Element Name               | Card. | Mutability | Data Type                                    | Description                                             |
| ---------------------- | -------------------------- | ----- | ---------- | -------------------------------------------- | ------------------------------------------------------- |
| delegationCheckProcess | Delegation Check Processes | 0+    | read-only  | Aggregation[Delegation Check Process Object] | The delegation check processes of the owning domain name. |

Object: delegationCheckProcess

Object Name: Delegation Check Process Object

Object Type: Process

Extends: baseProcess

Description: Represents the delegation check of a domain name with a failed delegation, with its deletion deadline.

Reference: [This-ID]

Data Elements

| Element Identifier | Element Name      | Card. | Mutability | Data Type | Description |
| ------------------ | ----------------- | ----- | ---------- | --------- | ----------- |
| result             | Result            | 1     | read-only  | String    | The result of the most recent delegation check of the domain name. |
| deletionDeadline   | Deletion Deadline | 0-1   | read-only  | Timestamp | The date and time at which the server deletes the domain name unless a delegation check passes before. |

Operations: create, read. Input Data Elements: (None). Parameters: (None).

Object: domainExpiryWarningMessage

Object Name: Domain Expiry Warning Message Object

Object Type: Component

Extends: bulkBaseMessage

Description: Notification for the sponsoring client that domain names with a failed delegation will expire and be deleted on the given dates.

Reference: [This-ID]

Data Elements

| Element Identifier | Element Name | Card. | Mutability | Data Type | Description |
| ------------------ | ------------ | ----- | ---------- | --------- | ----------- |
| objects | Objects | 1+ | read-only | Dated Object Reference Object | The domain names that will expire, each with the date and time of its expiry. |

Object: domainExpiryMessage

Object Name: Domain Expiry Message Object

Object Type: Component

Extends: bulkBaseMessage

Description: Notification for the sponsoring client that domain names with a failed delegation expired and were deleted.

Reference: [This-ID]

Data Elements

| Element Identifier | Element Name | Card. | Mutability | Data Type | Description |
| ------------------ | ------------ | ----- | ---------- | --------- | ----------- |
| objects | Objects | 1+ | read-only | Dated Object Reference Object | The domain names that expired, each with the date and time of its expiry. |

Object: message (additions)

Operation: query

Parameters: the values of `type` (Message Type) include the identifiers of the message types above.

# Security Considerations {#security}

The extension inherits the authentication and authorisation services of the objects it extends [@!I-D.wullink-rpp-extension-guidelines, section 12]. Only the sponsoring client reads the Delegation Check Process Object of a domain name or repeats its delegation check, and a server queues the message types of the extension for the sponsoring client of the domain names only. A server refuses another client whether or not the domain name has a failed delegation (#delegation-check-process-operations), so that the refusal does not disclose the state of the domain name beyond what a Read of the domain name discloses.

Each Create makes the server query the name servers of the domain name, which are operated by third parties. A server can limit the number of delegation checks of a domain name or of a client by its policy. A Create with unchanged DNS data has the same result as the previous check, unless the name servers changed in the meantime.

A domain name with a failed delegation does not resolve. A client that does not fix the DNS data or the name servers before the deletion deadline loses the domain name.

# Privacy Considerations {#privacy}

The Delegation Check Process Object carries no personal data. The message types of the extension name domain names and carry no contact information.

# Internationalisation Considerations {#i18n}

None.

{removeInRFC="true"}
{toc="exclude"}
# Changes History

{toc="exclude"}
{numbered="false"}
## 0.1.0

* initial version: the delegation check process object and its data element of the processes object, which read the deletion deadline of a domain name with a failed delegation and repeat its delegation check, and the domain expiry warning and domain expiry message types, moved from the extension de.denic.rpp.rri 0.3.0 and restricted to domain names with a failed delegation, and a failed check that changes no data of the domain name other than its provisioning metadata #265

{backmatter}

<reference anchor="RPP-MESSAGES" target="https://github.com/pawel-kow/ietf-rpp-api-epp-proxy-python/blob/main/docs/extensions/messages-extension.md">
  <front>
    <title>Message Components Extension for the RESTful Provisioning Protocol (RPP)</title>
    <author initials="P." surname="Kowalik" fullname="Pawel Kowalik"/>
    <date year="2026" month="November"/>
  </front>
</reference>
