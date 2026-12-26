---
title: "Users and Nodes Authentication — Implementation"
description: How to implement AnyLog's built-in authentication options — user authentication, node/key-based authentication, and certificate-based (SSL) authentication
layout: page
source_path: "01- Authentication.md"
---

<!--
## Changelog
- (original) Created as "Users and nodes Authentication, making the data secure" under
              03- Installation & Deployment/01- Authentication.md
- 2026-07-14 | Moved to 06- Networking & Security/Built-in Authentication/01- Authentication.md, alongside a new
              worked-example sub-file (Policy-Based Users and Keys — Example.md). Updated cross-references
              accordingly. For a general overview of all of AnyLog's security options (this document plus TPM
              and overlay networking), see Securing the Network.
-  2026-07-31 | Massimiliano | remote sign via certificate_authority (Master/Operator) | 2.0.2606 |
-  2026-08-14 | Massimiliano | Restored remote sign / output_name options dropped in reorg | 2.0.2606 |
-  2026-12-24 | Roy | User authentication moved to the top of the page and rewritten for local password, users, REST/MCP
              Basic authentication, CLI lock, and restart. Private/public key authentication moved down and marked
              as beta (available, not ready). TPM-based security marked as beta; user authentication recommended.
-->

# Users and Nodes Authentication — Implementation

This document covers how to implement each of AnyLog's built-in authentication options: the commands, their
options, and what each one does. User authentication is the recommended path for current deployments.
For a general overview of how this fits alongside TPM and overlay networking,
see [Securing the Network](../../03-%20Securing%20the%20Network.md). For a full
worked example — assigning keys, building permission and assignment policies, and running an operator demo end
to end — see [Policy-Based Users and Keys — Example](02-%20Authentication-policies.md).

> **Note:** TPM-based security is in beta. We expect this to be available in Q2 or 2027. It is available to test, but please consult the AnyLog team if wanting to use it in production. 
> For now, please use [user authentication](#user-authentication).

The network provides three layers of authentication:

1) **User Authentication** — processes that authenticate users and applications that are *not* members of the
   network (for example, a Grafana dashboard or a cURL request issuing a REST request to a node). See
   [REST requests](../../../07-%20CLI/02-%20Background%20Processes.md#rest-requests) for details on REST
   handling. Authentication here is based on one of:
   - Usernames and passwords kept on the destination node — see [below](#user-authentication).
   - Client certificates validated against policies that define authorized functionality — see
     [below](#using-ssl-certificates).
   
2) **Built to operate entirely within your secure infrastructure and network** — AnyLog requires no external connectivity, cloud services, or third-party access to operate. All data collection, storage, processing, and querying can take place entirely within the customer’s security perimeter, ensuring the customer retains full control over their data and infrastructure.
    <br>Unlike SaaS or cloud-dependent solutions, AnyLog has no access to or visibility into the customer’s data, infrastructure, or operations unless explicitly granted by the customer. This architecture minimizes the external attack surface, eliminates the need to expose operational data or systems to external services, and strengthens data sovereignty, privacy, and operational resilience.

3) **Node Authentication** — processes that authenticate users and processes delivering messages from one node
   to another, and that authenticate policies registered on the blockchain. These messages are authenticated
   using the TCP server processes and related calls (see the
   [TCP Server process](../../../07-%20CLI/02-%20Background%20Processes.md#the-tcp-server-process) section).
   Message authentication is based on issuing a private key and a public key to nodes and users. Messages are
   signed by the private key of the sender (a user or a node), and the destination node validates the sender
   using their public key and the policies that describe the sender's authorized functionality. Policies
   themselves are authenticated by validating the author's permission to create them.

# User Authentication

A blank node starts with node authentication off, user authentication off, and the CLI enabled. REST and MCP are
open. Setting a local password turns user authentication on. The password itself is never written to disk.

## Local password

`set local password` is a local CLI command. Typed characters are shown as `*`.

The first time, the CLI asks for the password twice. If a password already exists, it asks for the current
password, then the new password twice. The two new entries must match.

REST can set the first local password only while none exists:

```bash
curl -sS -X POST \
  -H "User-Agent: AnyLog/1.23" \
  -H "command: set local password" \
  -H "password: local-secret" \
  http://<node-rest-ip>:<rest-port>
```

After that, REST rejects `set local password`. Changing it has to be done from the CLI.

The verifier is stored at `!id_dir/frame.id`. `file delete` and `file write` cannot remove or overwrite
`frame.id`, `users.id`, `state.id`, or their `.old` and `.new` copies. `set anylog home` drops the password from
memory so it is not reused against a different identity directory.

## Users

Type the user command first, then enter the password when the CLI asks for it. The password is not part of the
command text. Typed characters are shown as `*`.

```anylog
id add user where name = noa
id add user where name = tempuser and expiration = 2 minutes
id remove user where name = noa
id update user password where name = noa
get users
get users where format = json
```

After `id add user`, the CLI asks for the local password, then the new user password twice. After
`id remove user`, it asks for the local password once. After `id update user password`, it asks for the local
password, then the new user password twice.

`expiration` is a duration from the moment the user is added. The unit is `seconds`, `minutes`, `hours`, or
`days`. Omit it and the user does not expire. `get users` shows `Unlimited`, `Expired`, or the expiration
timestamp.

JSON output does not include passwords:

```json
[{"name": "noa", "type": "user", "time_limit": "Unlimited"}]
```

```bash
curl -sS -u noa:123 \
  -H "User-Agent: AnyLog/1.23" \
  -H "command: get users where format = json" \
  http://<node-rest-ip>:<rest-port>
```

REST can add or remove a user only with username `root` and the local password. The new user password goes in
the `password` header:

```bash
curl -sS -u root:local-secret -X POST \
  -H "User-Agent: AnyLog/1.23" \
  -H "command: id add user where name = guiuser and expiration = 2 minutes" \
  -H "password: 456" \
  http://<node-rest-ip>:<rest-port>

curl -sS -u root:local-secret -X POST \
  -H "User-Agent: AnyLog/1.23" \
  -H "command: id remove user where name = guiuser" \
  http://<node-rest-ip>:<rest-port>
```

A normal REST user cannot add or remove users. Updating a user password stays on the CLI.

## REST and MCP authentication

When user authentication is on, REST and MCP use HTTP Basic authentication. The header is
`Authorization: Basic <base64(username:password)>`.

```bash
printf '%s' 'noa:123' | base64
curl -sS -u noa:123 \
  -H "User-Agent: AnyLog/1.23" \
  -H "command: get status" \
  http://<node-rest-ip>:<rest-port>
```

Without credentials, the node returns `401`. A wrong password or an expired user also returns `401`.

`/mcp` and `/mcp/sse` use the same check for GET, POST, and DELETE. OPTIONS stays open. MCP clients should send
that Basic header. `MCP_BEARER_TOKEN` is not an AnyLog setting.

For a Claude Desktop example that sends this header through `mcp-proxy`, including how to generate the Base64
token on macOS, Linux, and Windows, see
[Authenticated Claude Desktop config](../../../11-%20Extended%20Services/04-%20mcpAI.md#authenticated-claude-desktop-config).

### Enabling Basic Authentication in Grafana

On the Data Source connection page:
1. In the *Auth* section, enable *Basic Auth*.
2. In the *Basic Auth Details* section, add the username and password.

### Enabling Basic Authentication in Postman

In the Authorization tab: select *Basic Auth*, then update username and password.

## Commands REST users cannot run

When user authentication is on, REST can run `system`, `file delete`, and `file remove` only as `root` with the
local password. The local CLI can still run those commands with no extra password prompt.

```bash
curl -sS -u root:local-secret -X POST \
  -H "User-Agent: AnyLog/1.23" \
  -H "command: system ls" \
  http://<node-rest-ip>:<rest-port>
```

`system` prints its output on the node console. The REST reply is `200` with an empty body.

More prefixes can be added to `_LOCAL_PASSWORD_PREFIXES` in `anylog_enterprise/cmd/enterprise_cmd.py`.

## Authentication switches

```anylog
set authentication on
set authentication off
set user authentication on
set user authentication off
set node authentication on
set node authentication off
get authentication
```

Each of these prompts for the local password. `set authentication on` turns on both user and node
authentication. `set authentication off` turns both off. Node authentication off is the normal setting for REST
Basic authentication. With node authentication on, an unsigned REST command returns `400`.

## CLI lock

```anylog
disable cli
enable cli
```

`disable cli` asks for the local password. After that, the only accepted CLI command is `enable cli`, which asks
for the local password again. Boot scripts still run. A blank node does not start locked.

## Persistence after AnyLog node restart

User authentication, node authentication, and the CLI lock are saved in an encrypted `state.id` and restored
after a restart. A node that already has a local password starts with user authentication on, REST and MCP
closed, and the CLI locked until the password is loaded:

```text
Node is locked. Use 'enable cli' and enter the local password.
```

A launcher can load the password without writing it to disk:

```bash
ANYLOG_LOCAL_PASSWORD='local-secret' <node start command>
```

The node reads that value once after boot and removes it from the environment. If it matches `frame.id`, REST
and MCP can authenticate users. The CLI stays disabled until `enable cli`. A wrong value leaves the node locked.

# Node Authentication

> **Note:** Private/public key authentication is in beta. It is available, but not ready. TPM-based key management is also in beta. Use [user authentication](#user-authentication) for current deployments.

The commands in this section facilitate a framework that provides the following:

* Authenticates messages sent from nodes to peer nodes.
* Authenticates messages sent from nodes to peers with privileges assigned to users.
* Determines permissions for network processes and the data maintained by nodes in the network.
* Validates policies by authenticating their authors and their assigned permissions (see
   [Adding policies to the blockchain](#adding-policies-to-the-blockchain) below).
* Encrypts and decrypts commands and data transferred in the network.

Members participating in the network are assigned a public and a private key. The public key uniquely identifies
the member and its privileges; the private key signs outgoing messages so the sender can be authenticated by the
receiving node.

Enable/disable node authentication:

```anylog
set node authentication on
set node authentication off
```

## Encrypting network messages

AnyLog provides mechanisms to encrypt messages transferred over the network. Messages are encrypted using the
public key of the receiver and decrypted by the receiver with their private key. These processes are detailed
[below](#encrypt-and-decrypt-messages).

## Passwords

Private keys and other sensitive information can be kept outside the node and supplied when needed, or protected
with a password so they can be kept on the node itself. Each node can be assigned two types of passwords:

1. A **local password** — enables encryption and decryption of sensitive data stored on the local file system.
   See [Local password](#local-password).
2. The **private key password** — enables use of the private key to sign policies and authenticate as a member.

### The private password

Protects the node's private key. Set with `set private password`, and can optionally be stored in a local file,
itself protected by the node's [local password](#local-password).

Usage:

```anylog
set private password = [password] [in file]
```

`in file` is optional. If provided, the password protecting the node's private key is stored locally and the
private key becomes available to all processes that need it (assuming the node's local password is available).
If specified, the password only needs to be provided once; otherwise, `set private password` must be called
again every time the node starts.

## Creating private and public keys

A private key and a public key are issued for each node that is a member of the network. The public key is
assigned privileges (see [Permission Group](#permission-group) below) that determine whether a command sent from
the node to a peer can be executed on that peer. Users can also be issued their own private/public key pair —
this lets an individual user's privileges (rather than the node's) determine whether their commands are
processed on a peer, which is useful for an administrator who needs elevated access beyond what the node itself
is permitted.

### Creating keys for a node in the network

```anylog
id create keys for node where password = [password]
```

Creates a private and a public key; the private key is encrypted using the given password and kept on the node.
The public key uniquely identifies the node; the private key signs messages sent from it. Retrieve the public
key with:

```anylog
get node id
```

Policies added to the blockchain include the author's public key and a signature. Before executing a policy, a
node validates that the policy was signed with the private key of the holder of the public key it contains, and
that the author has permission to create that policy.

Notes:
- Keys for a given node only need to be created once — a second call to `id create keys for node` returns an
  error.
- Both the public key and the encrypted private key are stored in a file called `node_id.pem`.

### Creating keys for users in the network

Users issuing commands on the AnyLog CLI can be assigned their own private/public key pair, letting them:

a) Send messages to nodes in the network.
b) Sign policies they add to the blockchain.

Command:

```anylog
id create keys for node where password = [password] and keys_file = [file path and name]
```

`keys_file` is optional. Examples:

```anylog
id create keys for node where password = my_password
id create keys for node where password = my_password and keys_file = !usb_path/my_keys
```

If a file name is given, the keys are stored there (which can be on removable media, letting the user physically
secure them). If not given, the keys are printed to the screen and the user is responsible for storing them
securely. If only a file name (no path) is given, the file is written to the AnyLog keys directory — find its
location with `!id_dir`.

### Retrieving the keys

```anylog
get private key
get public key
```

Without headers/newlines:

```anylog
get private string
get public string
```

From a specific PEM file:

```anylog
get private key where keys_file = [path and file name]
get public key where keys_file = [path and file name]
```

Notes:
- If no path is given, `!id_dir` is assumed.
- If no file type is given, `.pem` is assumed and appended to the file name.

Examples:

```anylog
get private key where keys_file = roy
get public key where keys_file = !pem_dir/server-acme-inc-public-key
```

Without headers/newlines, from a file:

```anylog
get private string where keys_file = [path and file name]
get public string where keys_file = [path and file name]
```

## Adding policies to the blockchain

When a policy is added to the blockchain, the author's public key is attached to it. When the policy is
processed, this allows validation of:

1. That the policy was signed by the user associated with the public key.
2. That the user associated with the public key is authorized to sign that policy.

## Permission Group

A node or user's public key can be associated with a permission group, declared via a permission policy that
sets a list of permitted operations (e.g. which databases can be queried). Show one or more permission policies:

```anylog
get permissions where [attribute name] = [attribute value]
```

Examples:

```anylog
get permissions
get permissions where name = "application basic permissions"
```

When a message needs processing, the receiving node authenticates the sender via their public key, then
determines the authorization granted by whatever permission group that public key is assigned to.

`get member permissions` returns the permissions of a specific member (node or user). Without a `where`
condition, it returns permissions for the current node.

```anylog
get member permissions
get member permissions where [attribute name] = [attribute value]
```

Examples:

```anylog
get member permissions
get member permissions where public_key = !public_key
get member permissions where name = value
```

Notes:
- The `where` condition is applied against the member policy; the permissions returned are whatever's assigned
  to that member via an assignment policy.
- If a [signatory](#setting-the-signatory) is assigned to the node, `get member permissions` (no `where`)
  returns the signatory's permissions instead of the node's own.

## Signing a policy

If authentication is enabled, policies published by users and nodes are signed with `id sign`, which updates the
policy with the publisher's public key and signature so the publisher can be authenticated and their
authorization validated.

```anylog
id sign [JSON Policy] where key = [private key] and password = [password]
id sign [JSON Policy] where password = [password]
```

If assigned to a variable, that variable holds the signed policy; otherwise the source variable is updated in
place.

Examples:

```anylog
id sign !json_script where key = !my_key and password = my_password
id sign !json_script where password = my_password
```

## Authenticate signature

Validate that a policy was signed using the private key associated with its public key:

```anylog
id authenticate [JSON Policy]
```

Example:

```anylog
id authenticate !json_script
```

# Validate permitted command

When a node receives a command from a peer, it uses the peer's public key to validate authorization against
`permissions` policies — confirming the public key is represented in a permission policy signed by an authorized
member.

```anylog
id validate where key = [public_key] and command = [command text] and table = [table name] and dbms = [dbms name]
```

`table` and `dbms` are optional and used with SQL commands.

Examples:

```anylog
id validate where key = !public_key and command = copy
id validate where key = !public_key and command = sql and dbms = lsl_demo and table = ping_sensor
```

# Setting the signatory

If node authentication is enabled, messages and policies are signed with the node's private key and identified
by its public key. Users can substitute a different private key to sign as themselves instead — useful for
letting a higher-privileged user leverage their own permissions on a node.

## Assign a signatory

```anylog
set signatory where key = [private key] and password = [password] and name = [signatory name]
```

`key` — the encrypted private key of the signatory. `password` — the private key's password. `name` — any
string except `node` (reserved for the node's own signatory identity).

## Revert to the node as the signatory

```anylog
reset signatory
```

## Get the signatory name

```anylog
get signatory name
```

Returns `"node"` if the node itself is the signatory, or the message "No signatory assigned" if none is set.

# Encrypt and Decrypt messages

Senders can encrypt a message with the receiver's public key; the receiver decrypts it with their private key.

## Encrypting a message

```anylog
id encrypt !message !public_key
```

## Decrypting a message

```anylog
id decrypt [message text] where key = [private key] and password = [password]
```

If `key` is omitted, the node's own private key is used.

Examples:

```anylog
id decrypt !message where key = !private_key and password = !my_password
id decrypt !message where password = !my_password
```

# Using SSL Certificates

Nodes that aren't network members ("servers" below) can be authenticated using certificates. An example is
Grafana using a <a href="https://grafana.com/docs/grafana/latest/administration/configuration/#client_cert_path" target="_blank">Client Certificate</a>
delivered with its query requests. Network member nodes can also be issued Signed Certificate Requests, so a
non-member server can authenticate them using the Certificate Authority's public key.

The process follows the <a href="https://en.wikipedia.org/wiki/X.509#Structure_of_a_certificate" target="_blank">X.509</a> standard:
- The root user (or a designated user) acts as the Certificate Authority (CA).
- A server (non-member node) is issued a Certificate Request (CR).
- The AnyLog CA validates the server's identity and, if valid, signs the CR — giving the server a signed
  certificate and a private key to sign messages sent to the AnyLog node.

Notes:
1. Certificate commands write their output files to the location assigned to `pem_dir` (by default
   `AnyLog-Network/data/pem`). View it with `!pem_dir` on the CLI.
2. `[org]` in generated file names is derived from the `org` value passed to the command, with spaces replaced
   by hyphens.

## Setup the CA

The root user creates the CA's private key and public certificate, used to authenticate requests and encrypt
REST traffic:

```anylog
id generate certificate authority where [command options]
```

| Option | Explanation |
|---|---|
| password | Protects the CA private key. |
| country | <a href="https://en.wikipedia.org/wiki/ISO_3166-1_alpha-2" target="_blank">Two-letter ISO code</a> for the organization's country. |
| locality | Province, region, county, or state. |
| state | Town, city, village. |
| org | Organization name. |
| hostname | The URL representing the CA. |
| output_name | Optional. PEM stem for the CA files. With `output_name = anylogca`, creates `anylogca.crt` / `anylogca.key` (case preserved). Without it, legacy `ca-[org]-*` naming is used. |
| expiration_days | Optional. Validity of the CA certificate in days (default 30). |

Example:

```anylog
id generate certificate authority where country = US and state = CA and locality = "Redwood City" and org = AnyLog and hostname =  anylog.co
```

Optional `output_name` and `expiration_days`:

```anylog
id generate certificate authority where country = US and state = CA and locality = "Redwood City" and org = AnyLog and output_name = anylogca and expiration_days = 3650
```

Generates two files:

| Type        | Name  | Explanation |
| ------------- | ------------| ---- |
| .key  | ca-[org]-private_key or `{output_name}.key` | The Private Key for the CA |
| .crt  | ca-[org]-public_key or `{output_name}.crt` | The Public Key for the CA. It will be provided to every AnyLog node that authenticates non-member nodes with CR signed by the AnyLog CA |

## Generating a certificate request

A non-member server is represented by a Certificate Request (CR) and a private key:

```anylog
id generate certificate request where [command options]
```

| Option | Explanation |
|---|---|
| password | Protects the generated private key. |
| country | Two-letter ISO country code. |
| locality | Province, region, county, or state. |
| state | Town, city, village. |
| org | Organization name. |
| alt_name | One or more IPs — additional host names for a single SSL certificate. |
| hostname | The URL of the node issuing the CR. |
| ip | The IP of the node issuing the CR. |
| output_name | Optional. PEM stem for the server files. With `output_name = acme-inc`, creates `acme-inc.csr` / `.key` / `.pem` (case preserved). Without it, legacy `server-[org]-*` naming is used. |

Example:

```anylog
id generate certificate request where country = US and state = CA and locality = "Redwood City" and org = "Acme Inc" and alt_name =  24.5.219.50 and hostname =  acme.co and ip = "192.56.76.4"
```

Optional `output_name`:

```anylog
id generate certificate request where country = US and state = CA and locality = "Redwood City" and org = "Acme Inc" and alt_name = 24.5.219.50 and hostname = acme.co and ip = "192.56.76.4" and output_name = acme-inc
```

Generates three files:

| Type        | Name  | Explanation |
| ------------- | ------------| ---- |
| .key  | server-[org]-private_key or `{output_name}.key` | The Private Key for the requesting server. |
| .csr  | server-[org]-csr or `{output_name}.csr` | A CR representing the server. |
| .pem  | server-[org]-public_key or `{output_name}.pem` | The Public Key for the requesting server. This key is updated in the shared metadata layer to determine permissions.|

## Signing a certificate request

The CA signs the CR so an AnyLog node can authenticate the server:

```anylog
id sign certificate request where [command options]
```

| Option | Explanation |
|---|---|
| ca_org | The CA's organization name. |
| server_org | The organization name of the server associated with the CR. |
| output_name | Optional. PEM stem for the server files. With `output_name = acme-inc`, uses `acme-inc.csr` / `acme-inc.crt`. Without it, legacy `server-[org]-*` naming is used. |
| ca_output_name | Optional. PEM stem for the CA files. With `ca_output_name = anylogca`, uses `anylogca.crt` / `anylogca.key`. Without it, legacy `ca-[org]-*` naming is used. |
| expiration_days | Optional. Validity of the signed certificate in days (default 30). |
| certificate_authority | Optional. Remote CA node as `ip:port` (or a param such as `!master_node`). If set, the CSR is signed on that node and the signed certificate is written to the local `!pem_dir`. Local signing (no remote master) remains the default. |

Example (local sign — CA key available on this node):

```anylog
id sign certificate request where ca_org = AnyLog and server_org = "Acme Inc"
```

Optional naming and expiration:

```anylog
id sign certificate request where ca_org = AnyLog and ca_output_name = anylogca and server_org = "Acme Inc" and output_name = acme-inc and expiration_days = 825
```

Generates one file:

| Type | Name | Explanation |
|---|---|---|
| .crt  | server-[org]-public-key or `{output_name}.crt` | The Signed Certificate Request. |

## Generating and signing a certificate request for the AnyLog node itself

```anylog
id generate certificate request where country = US and state = CA and locality = "Palo Alto" and org = "Node 128" and alt_name = 10.0.0.78 and hostname = anylog.co and ip = "192.38.78.8"
```

```anylog
id sign certificate request where ca_org = AnyLog and server_org = "Node 128"
```

Optional naming and expiration:

```anylog
id generate certificate request where country = US and state = CA and locality = "Palo Alto" and org = "Node 128" and alt_name = 10.0.0.78 and hostname = anylog.co and ip = "192.38.78.8" and output_name = node-128
id sign certificate request where ca_org = AnyLog and ca_output_name = anylogca and server_org = "Node 128" and output_name = node-128 and expiration_days = 825
```

## Optional: remote signing with a master (`certificate_authority`)

Remote signing is **not required**. Use it only when the CA private key should stay on another node (typically the Master) and Operators must not hold that key.

When `certificate_authority = ip:port` (or a param such as `!master_node`) is set on `id sign certificate request`, the local node:

1. Sends the local CSR to the CA node
2. Runs `id sign certificate request` on the CA
3. Writes the signed `.crt` to the local `!pem_dir`

`ca_org` / `ca_output_name` must match the CA files on the **Master**.  
`server_org` / `output_name` must match the CSR on the **Operator**.

### Master (CA)

Create the CA once. The private key stays on the Master:

```anylog
id generate certificate authority where country = US and state = CA and locality = "Redwood City" and org = AnyLogCA and output_name = anylogca and expiration_days = 3650
```

Expected files under `!pem_dir`:

| Type | Name | Explanation |
| ---- | ---- | ----------- |
| .crt | anylogca.crt | The public key of the CA |
| .key | anylogca.key | The private key of the CA |

### Operator (CSR + remote sign)

**1. Generate the certificate request** (private key stays on the Operator):

```anylog
id generate certificate request where org = AnyLog and output_name = my_cert1 and hostname = my_cert1
```

Expected files under `!pem_dir`:

| Type | Name | Explanation |
| ---- | ---- | ----------- |
| .csr | my_cert1.csr | The certificate request |
| .key | my_cert1.key | The private key of the Operator |
| .pem | my_cert1.pem | The public key of the Operator |

**2. Sign remotely via the Master** (optional alternative to local `id sign`):

```anylog
set master_node = 192.168.1.88:32048
id sign certificate request where ca_org = AnyLogCA and ca_output_name = anylogca and server_org = AnyLog and output_name = my_cert1 and expiration_days = 825 and certificate_authority = !master_node
```

Expected result on the Operator: `my_cert1.crt` under `!pem_dir` (alongside the existing `.csr` / `.key` / `.pem`).

| Type | Name | Explanation |
| ---- | ---- | ----------- |
| .crt | my_cert1.crt | The signed certificate |

## Summary of files from the examples above

| File Name        | Explanation  |
| ------------- | ------------|
| ca-anylog-private-key.key  | The private key of the CA. |
| ca-anylog-public-key.crt  | The public key of the CA. |
| server-acme-inc-csr.csr  | The non-signed CR of the server (Acme Inc). |
| server-acme-inc-private-key.key  | The private key key of the server (Acme Inc). |
| server-acme-inc-public-key.crt  | The signed certificate request of the server (Acme Inc). |
| server-acme-inc-public-key.pem  | The public key of the server (Acme Inc). It is represented in the metadata to determine the permissions. |
| server-node-128-csr.csr  | The non-signed CR of the AnyLog node (Node 128). |
| server-node-128-private-key.key  | The private key key of the AnyLog node (Node 128). |
| server-node-128-public-key.pem  | The public key associated with the private key (Node 128). |
| server-node-128-public-key.crt  | The signed certificate request of the AnyLog node (Node 128). |

## Setup the AnyLog Node and the connecting Server

### Setup the AnyLog node

Make the following files available in the _pem_ directory:
1) The Public Key of the CA: ca-[org]-public_key.crt (using the example files: ca-anylog-public-key.crt)
2) The Private Key of the AnyLog Node: server-[org]-csr.csr  (using the example files: server-node-128-private-key.key)
3) The Signed CR of the AnyLog Node: server-[org]-public-key.crt  (using the example files: server-node-128-public-key.crt)

Deploy with SSL enabled:

```anylog
run rest server where internal_ip = !ip and internal_port = 7849 and timeout = 0 and threads = 6 and ssl = true and ca_org = AnyLog and server_org = "Node 128"
```

Check the REST server configuration:

```anylog
get rest server info
```

### Setup the Server (Client Side)

Configure the client with:
The client is configured using the following files:
1) The Public Key of the CA: ca-[org]-public_key.crt (using the example files: ca-anylog-public-key.crt)
2) The Private Key of the server: server-[org]-csr.csr  (using the example files: server-acme-inc-private-key.key)
3) The Signed CR of the server: server-[org]-public-key.crt  (using the example files: server-acme-inc-public-key.crt)

An example Postman configuration is available at [Using Postman](../../../05-%20Northbound%20Connectors/02-%20Postman%20Integration.md#sending-queries-and-commands-to-the-anylog-network-with-postman).

## Examples using HTTPS

### Generating certificates

```anylog
id generate certificate authority where country = US and state = CA and locality = "Redwood City" and org = AnyLog and hostname =  anylog.co

id generate certificate request where country = US and state = CA and locality = "Redwood City" and org = "Acme Inc" and alt_name = 10.0.0.78 and hostname =  acme.co and ip = "10.0.0.78"

id sign certificate request where ca_org = AnyLog and server_org = "Acme Inc"

id generate certificate request where country = US and state = CA and locality = "Palo Alto" and org = "Node 128" and alt_name = 10.0.0.78 and alt_name = 24.5.219.50 and hostname =  anylog.co and ip = "10.0.0.78"

id sign certificate request where ca_org = AnyLog and server_org = "Node 128"
```

### cURL command using a certificate

```shell
curl --location --request GET https://10.0.0.78:7849 \
  --header "User-Agent: AnyLog/1.23" \
  --header "command: get status where format = json" \
  --cert "/mnt/d/Node/AnyLog-Network/data/pem/server-acme-inc-public-key.crt" \
  --key "/mnt/d/Node/AnyLog-Network/data/pem/server-acme-inc-private-key.key" \
  --cacert "/mnt/d/Node/AnyLog-Network/data/pem/ca-anylog-public-key.crt" \
  --max-time 30 -w "\n"
```

### Python calls using HTTPS

```python
import requests
url = "https://10.0.0.78:7849"

headers = {
    "User-Agent": "AnyLog/1.23",
    "command": "get status where format = json"
}

response = requests.get(
    url,
    headers=headers,
    cert=(
        "D:/Node/AnyLog-Network/data/pem/server-acme-inc-public-key.crt",
        "D:/Node/AnyLog-Network/data/pem/server-acme-inc-private-key.key"
    ),
    verify="D:/Node/AnyLog-Network/data/pem/ca-anylog-public-key.crt",
    timeout=30
)

print("Status Code:", response.status_code)
print("Response Body:")
print(response.text)
```

---

For a full worked example that ties keys, permission policies, and assignment policies together in a running
2-operator demo — including certificate-based permissions for a 3rd-party application — see
[Policy-Based Users and Keys — Example](02-%20Authentication-policies.md).
