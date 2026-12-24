---
title: MCP & AI Integration
description: Connect Claude, Cursor, Codex, and other LLM clients to AnyLog via the Model Context Protocol for live data queries, dashboard generation, and AI-driven edge analytics.
layout: page
---

<!---
### 📜 Change Log
 **Date**   | **Name**       | **Change**       | **Version** |
 |------------|----------------|------------------|----------|
 |            |                |                  |          |
 | 2026-12-24 |                | added Claude Desktop MCP config with Basic authentication |  |
 | 2026-12-21 |                | added getExternalDatabases, getLocalDbmsSchema, and getLocalResultSet |  |
 | 2026-12-21 |                | added Cursor and Codex MCP setup from the AnyLog MCP tutorial |  |
 | 2026-12-21 |                | added MCP tool catalog, dual endpoints, common parameters, and recommended flows |  |
 | 2026-07-20 | Eric Aquaronne | added change log | 2.0.2606 |
 | 2026-04-23 |                | updates based on changes in MCP-Examples related to CORs + AnyLog-Agent     |  |
 | 2026-04-17 |                | file creation    |  |
--->

# MCP & AI Integration

Every AnyLog query node exposes a **Model Context Protocol (MCP) server** that gives any compatible AI client — Claude Desktop, Claude.ai, Cursor, Codex, Base44 — live access to your network's schema, data, and node topology. No SQL required on your end.

A walkthrough that publishes demo data and connects Claude, Cursor, and Codex is in <a href="https://medium.com/anylog-network/how-anylogs-mcp-server-gives-ai-agents-the-plant-context-to-get-the-answer-right-the-first-time-146fd731f135" target="_blank">How AnyLog’s MCP server gives AI agents the plant context to get the answer right the first time</a>.

The server currently exposes **22 tools** for node health, data discovery, SQL queries, external databases, blockchain/UNS metadata, and CLI help. Agents should call tools with `mode="execute"`.

> **Prerequisite:** The query node must have `SYSTEM_QUERY=true` and `ENABLE_MCP=true` set in `node_configs.env`, and the 
> REST service must be running. See <a href="{{ '/docs/deployment-scripts//#southbound--data-ingestion-all-off-by-default' | relative_url }}">Deployment Scripts</a>.

---

## MCP endpoints

Every query node exposes the same 22 tools on two MCP paths:

| Path | Transport | Typical clients |
|---|---|---|
| `http://[HOST]:[REST_PORT]/mcp/sse` | Server-Sent Events (SSE) | Claude Desktop through `mcp-proxy`; Cursor |
| `http://[HOST]:[REST_PORT]/mcp` | Streamable HTTP | Clients that speak MCP Streamable HTTP, including Codex |

> ⚠️ Include the MCP path. Connecting to the bare node URL (`http://HOST:PORT`) will appear to succeed but all tool calls will fail silently. Claude Desktop and Cursor setups in this guide use `/mcp/sse`.

---

## Three ways to use MCP

| Mode | What you get |
|---|---|
| **Dashboard generation** | Claude connects once via MCP to discover schema and topology, then generates a standalone `.html` dashboard wired to the correct tables and queries |
| **Conversational queries** | Keep Claude Desktop, Cursor, or Codex connected — ask natural-language questions about live data at any time |
| **MCP-backed live dashboards** | A running dashboard that routes every data fetch through the MCP proxy at runtime (experimental) |

---

## Supported MCP clients

| Client | Status |
|---|---|
| Claude Desktop | ✅ |
| Claude.ai (web) | ✅ |
| Cursor | ✅ |
| Codex | ✅ |
| Base44 | ✅ |

---

## Find the AnyLog node address

Cursor and Codex examples use the node's internal IP and REST port. On a local demo that port is often `32149`.

```bash
python3 -c "import socket; s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.connect(('8.8.8.8',80)); print(s.getsockname()[0]); s.close()"
```

Example output: `192.168.0.140`

Use that address in the MCP URL, for example `http://192.168.0.140:32149/mcp/sse`.

---

## Setup — Claude Desktop

### 1. Install prerequisites

Install <a href="https://claude.ai/download" target="_blank">Claude Desktop</a>, then install `mcp-proxy` (bridges Claude's stdio MCP to the AnyLog SSE endpoint):

```bash
pip install --upgrade mcp-proxy
```

Find where `mcp-proxy` was installed:

```bash
# macOS / Linux
which mcp-proxy

# Windows (PowerShell)
(Get-Command mcp-proxy).Source
```

| Platform | Typical path |
|---|---|
| macOS | `/usr/local/bin/mcp-proxy` |
| Linux | `/usr/local/bin/mcp-proxy` |
| Windows | `C:\Users\USERNAME\AppData\Local\Programs\Python\Python311\Scripts\mcp-proxy.exe` |

### 2. Edit the Claude Desktop config

Open the config file for your platform:

| Platform | Path |
|---|---|
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` |
| Linux | `~/.config/Claude/claude_desktop_config.json` |

Add an entry under `mcpServers`:

```json
{
  "mcpServers": {
    "anylog": {
      "command": "/usr/local/bin/mcp-proxy",
      "args":    ["http://HOST:PORT/mcp/sse"],
      "env":     {},
      "timeout": 30000
    }
  }
}
```

**Windows example:**
```json
{
  "mcpServers": {
    "anylog": {
      "command": "C:\\Users\\you\\AppData\\Local\\Programs\\Python\\Python311\\Scripts\\mcp-proxy.exe",
      "args":    ["http://66.175.217.145:32349/mcp/sse"],
      "env":     {},
      "timeout": 30000
    }
  }
}
```

### Authenticated Claude Desktop config

When user authentication is on, MCP requires HTTP Basic authentication. Pass that header through `mcp-proxy`. Replace the `mcp-proxy` path, node address, REST port, and Base64 credentials with your own values.

Example in Claude for `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "anylog-local": {
      "command": "/Users/roy/Python_venvs/AnyLog-Network1/bin/mcp-proxy",
      "args": [
        "--transport=streamablehttp",
        "--headers",
        "Authorization",
        "Basic bm9hOjEyMw==",
        "http://192.168.0.140:32149/mcp"
      ],
      "env": {}
    }
  }
}
```

This example uses Streamable HTTP against `/mcp`. `--headers` takes the header name and value as two arguments: `Authorization` and `Basic bm9hOjEyMw==`.

#### What `Basic bm9hOjEyMw==` is

`Authorization: Basic <token>` is HTTP Basic authentication. The token is the Base64 encoding of `username:password`.

In this example the AnyLog user is `noa` and the password is `123`:

```text
noa:123  →  bm9hOjEyMw==
```

`Basic` is the authentication scheme. `bm9hOjEyMw==` is only the encoded `username:password` pair. Encode the credentials with no trailing newline, then put `Basic` and that token in the header value.

Anyone who can read the config file can recover the username and password by decoding the token. Treat `claude_desktop_config.json` as a secret.

#### Generate the Base64 token

Use the same `username:password` string on every platform. The examples below encode `noa:123`.

**macOS**

```bash
printf '%s' 'noa:123' | base64
```

**Linux**

```bash
printf '%s' 'noa:123' | base64
```

**Windows (PowerShell)**

```powershell
[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes('noa:123'))
```

Each command prints:

```text
bm9hOjEyMw==
```

Put that value after `Basic` in the Claude config. If the username or password changes, generate a new token.

See [REST and MCP authentication](../06-%20Networking%20%26%20Security/07-%20Security/01-%20Built-in%20Authentication/01-%20Authentication.md#rest-and-mcp-authentication) for the AnyLog user authentication settings.

### 3. Restart Claude Desktop

Quit and reopen. The AnyLog tools will appear in the tool selector (🔨 icon).

### 4. Test the connection

In a new conversation:
```
What databases are available on this AnyLog network?
```

Claude calls `listNetworkDatabases` and returns a live list from your network. The full tool catalog is in [MCP tools](#mcp-tools).

### Connecting multiple nodes

Add one entry per node — each gets its own key:

```json
{
  "mcpServers": {
    "anylog-wind-farm": {
      "command": "/usr/local/bin/mcp-proxy",
      "args":    ["http://66.175.217.145:32349/mcp/sse"],
      "timeout": 30000
    },
    "anylog-power-plant": {
      "command": "/usr/local/bin/mcp-proxy",
      "args":    ["http://24.5.219.50:32349/mcp/sse"],
      "timeout": 30000
    }
  }
}
```

---

## Setup — Cursor

Cursor can connect to AnyLog over the SSE URL. Replace `<Internal-Network-IP>` and the REST port with the values for your node.

1. Open Cursor.
2. Give Cursor this prompt:

```
Add an MCP server named anylog using the URL http://<Internal-Network-IP>:32149/mcp/sse.
```

3. Confirm the server is enabled, then ask:

```
What databases are available on this AnyLog network?
```

You can also add the same server in `mcp.json`. Use `~/.cursor/mcp.json` for every project, or `.cursor/mcp.json` in one project:

```json
{
  "mcpServers": {
    "anylog": {
      "url": "http://192.168.0.140:32149/mcp/sse"
    }
  }
}
```

If a direct URL connection fails, Cursor can use the same `mcp-proxy` bridge as Claude Desktop:

```json
{
  "mcpServers": {
    "anylog": {
      "command": "/usr/local/bin/mcp-proxy",
      "args": ["http://192.168.0.140:32149/mcp/sse"],
      "env": {}
    }
  }
}
```

---

## Setup — Codex

Codex connects to AnyLog as a remote MCP server.

1. Open Codex.
2. Go to **Settings → Plugins → Add → Add MCP Server**.
3. Choose transport **Streamable HTTP**.
4. Enter the URL `http://<Internal-Network-IP>:32149/mcp/sse`.
5. Save the server.

Codex stores the server in `~/.codex/config.toml`:

```toml
[mcp_servers.anylog]
enabled = true
url = "http://192.168.0.140:32149/mcp/sse"
```

The Streamable HTTP path on the AnyLog node is `/mcp`. To use that transport path directly:

```toml
[mcp_servers.anylog]
enabled = true
url = "http://192.168.0.140:32149/mcp"
```

After saving, ask:

```
What databases are available on this AnyLog network?
```

---

## MCP tools

AnyLog MCP currently exposes **22 tools** on both `/mcp/sse` and `/mcp`. Most tools accept `mode` (`execute`, `http`, `post`, `curl`, `cli`) and optional `target_node`. Agents should use `mode="execute"` to run a tool and process the result.

Use the other modes when the user asks for a generated call:

| `mode` | Result |
|---|---|
| `execute` | Runs the command and returns the live result. Default for agents. |
| `curl` | Returns a cURL command, including proxy-based dashboard calls. |
| `http` | Returns a direct HTTP URL with headers embedded, callable from a browser. |
| `post` | Returns a JSON dict for a browser `POST` body. |
| `cli` | Returns native AnyLog command text for a human operator. |

`listNetworkConnections` is the exception: it has no `mode` parameter.

### Common parameters

| Parameter | Used by | Meaning |
|---|---|---|
| `mode` | Most tools | How the command is processed. Agents should use `execute`. |
| `target_node` | Most tools | REST address (`IP:REST_PORT`) of the node that should receive `http`, `post`, or `curl` output. Ignored for `execute` and `cli`. |
| `nodes` | `monitorNodes`, `listNetworkConnections` | Internal AnyLog `IP:TCP_PORT` address or comma-separated list. |
| `data_nodes` | `executeQuery`, `queryWithIncrement` | Optional operator nodes that host the data. Omit by default. |
| `logical_dbms` | `getLocalDbmsSchema`, `getLocalResultSet` | Logical database name on the AnyLog node that holds the external connection. |
| `ip`, `port` | `getLocalDbmsSchema`, `getLocalResultSet` | AnyLog node TCP address from the `external_dbms` policy. |
| `query` | `getLocalResultSet` | SQL to run on the external database. Pass it without surrounding double quotes. |
| `whereCond` | `getExternalDatabases`, `listPolicies`, `getPolicyChildren` | Policy filter. Optional for `getExternalDatabases` and `listPolicies`. Required for `getPolicyChildren`. Example: `type = erp`. |

`target_node` uses the REST interface. `nodes`, `data_nodes`, and the `ip`/`port` pair from an `external_dbms` policy use the internal AnyLog TCP address. Discover TCP addresses with `getNodesList` or `getClusterNodeMapping`. Discover REST addresses with `listNetworkConnections`. Discover external-database TCP addresses with `getExternalDatabases`.

### Recommended flows

**Data discovery and query**

Use this flow for databases created during AnyLog ingestion.

1. `listNetworkDatabases`
2. `listTables`
3. `listColumns`
4. `executeQuery` or `queryWithIncrement`

**External databases**

Use this flow for databases that AnyLog connects to, such as ERP or other enterprise systems.

1. `getExternalDatabases`
2. `getLocalDbmsSchema`
3. `getLocalResultSet`

**UNS lookup**

1. `getRootPolicies`
2. `getPolicyChildren` until the target asset is found
3. Extract `dbms`, `table`, and optional `where`
4. Query the table
5. Use `getUNSDependencies` if the same object appears in more than one branch

When the user asks about assets, devices, or sensors, start with the UNS lookup so table and column names come from metadata.

**Network health**

1. `checkStatus` for the MCP server node
2. `getNodesList` for registered nodes
3. `monitorNodes` with `status_type="status"`

### Tool index

| Group | Tools |
|---|---|
| Node and network | `checkStatus`, `getNodesList`, `monitorNodes`, `listNetworkConnections`, `getClusterNodeMapping`, `dataLocation` |
| Data discovery | `listNetworkDatabases`, `listTables`, `listColumns` |
| Query | `executeQuery`, `queryWithIncrement` |
| External databases | `getExternalDatabases`, `getLocalDbmsSchema`, `getLocalResultSet` |
| Blockchain and UNS | `listPolicyTypes`, `listPolicies`, `getRootPolicies`, `getPolicyChildren`, `getUNSDependencies` |
| CLI help | `listCommandsIndex`, `listCommandsByIndex`, `helpCommand` |

---

## MCP tool reference

### Node and network

#### `checkStatus`

Checks the status of the node that is serving the MCP client.

- Required: `mode`
- Returns node identity, running state, profiling flag, and uptime
- Native command: `get status where format = mcp`

#### `getNodesList`

Lists master, query, and operator nodes in the network.

- Required: `mode`
- Returns policy type, node name, IP, and port
- Use this to discover internal AnyLog `IP:TCP_PORT` addresses for `nodes` and `data_nodes`
- Native command: `blockchain get (master, query, operator) bring.json [*] [*][name] [*][ip] [*][port]`

#### `monitorNodes`

Returns status, resources, version, or CPU usage for one or more nodes.

- Required: `status_type`, `mode`
- Optional: `nodes`
- `status_type`: `status`, `resources`, `version`, `cpu`
- Omit `nodes` to query all registered nodes
- `nodes` uses internal AnyLog addresses, for example `192.168.0.140:32148`
- `"Not responding"` is a per-node availability result. The tool call itself can still succeed.

#### `listNetworkConnections`

Returns the external connections of a node: TCP, REST, and messaging.

- Optional: `nodes`
- TCP is the AnyLog protocol address, REST is the third-party HTTP address, Messaging is the broker address
- If `nodes` is omitted, the command runs on the MCP server node
- Native command: `get connections where format = json`

#### `getClusterNodeMapping`

Returns a hierarchical map of company → database → table → cluster → physical node.

- Required: `mode`
- Optional filters: `company`, `dbms`, `table`
- Includes node IP:Port and whether each cluster and node is active
- Use this when you need to know which operator nodes host specific data
- Native command: `get data nodes where format = json`, with optional `company`, `dbms`, and `table` filters

#### `dataLocation`

Informational lookup of which operator nodes host data for a database and table.

- Required: `mode`
- Optional: `dbms`, `table` (`*` or omit to inspect all)
- AnyLog already routes queries to the nodes that host the data
- Use it when the user asks where data is stored or wants to restrict an operation to specific nodes
- Native command: `get data nodes where dbms = <dbms> and table = <table> and format = json`

### Data discovery

#### `listNetworkDatabases`

Entry point for discovering databases created during AnyLog ingestion. For databases that AnyLog connects to, start with `getExternalDatabases`.

- Required: `mode`
- Returns a JSON array of database names, for example `["video", "mydb"]`
- Next step: `listTables` for each database
- Native command: `blockchain get table bring.list.unique [*][dbms]`

#### `listTables`

Lists table names for one database.

- Required: `dbms`, `mode`
- Returns a JSON array of table names
- Next step: `listColumns` when column definitions are needed
- For an external database, use `getLocalDbmsSchema`
- Native command: `blockchain get table where dbms = <dbms> bring.list.unique [*][name]`

#### `listColumns`

Returns column definitions for one table.

- Required: `dbms`, `table`, `mode`
- Returns objects with `name` and `type`
- Use this to find the timestamp column before freshness or increment queries
- For an external database, use `getLocalDbmsSchema`
- Native command: `get columns where dbms = <dbms> and table = <table> and format = mcp and sys_col = false`

### Query

#### `executeQuery`

Runs a SQL query on the AnyLog network.

- Required: `dbms`, `sql`, `mode`
- Optional: `data_nodes`
- By default the query is distributed to all operator nodes that host the table
- Query one table only. Nested queries and JOINs are not supported
- Supported aggregates: `MIN`, `MAX`, `AVG`, `SUM`, `COUNT(column)`, `COUNT(*)`
- Aggregate functions take a column name. Conditional aggregation and computed expressions inside aggregates are not supported
- To count rows that match a condition, put the condition in `WHERE` and use `COUNT(*)`
- Time filters should use `NOW() - N hours/days/minutes`
- PostgreSQL `INTERVAL` syntax is not supported
- If the SELECT list mixes non-aggregated columns and aggregates, `GROUP BY` is required. Omitting `GROUP BY` in that case can return incorrect results without an error
- Use this for raw rows or queries with no time interval
- If a UNS `where` attribute is present on the target asset, include it in the SQL `WHERE` clause
- For an external database, use `getLocalResultSet`

Example:

```sql
SELECT monitor_id, AVG(c_current) AS avg_c_current, COUNT(*) AS sample_count
FROM pp_pm
WHERE monitor_id = 'BCT' AND timestamp >= NOW() - 5 minutes
GROUP BY monitor_id
```

#### `queryWithIncrement`

Runs a time-bucketed aggregate query.

- Required: `dbms`, `table`, `intervalLength`, `timeColumn`, `projections`, `startTime`, `endTime`, `mode`
- Optional: `timeUnit`, `data_nodes`
- Prefer this over `executeQuery` for hourly averages, daily min/max, per-minute counts, and similar interval queries
- `intervalLength` can be an integer with `timeUnit`, or a string such as `"5 minutes"`, `"3 seconds"`, or `"2 days"`
- `timeUnit` is required when `intervalLength` is an integer, and optional when `intervalLength` already includes the unit
- Supported units: `second`, `minute`, `hour`, `day`, `week`, `month`, `year`
- `projections` is an array of aggregate expressions with real column names, for example `["avg(value)", "min(value)", "max(value)"]`
- Pass `startTime` and `endTime` as raw strings: `YYYY-MM-DD`, `YYYY-MM-DD HH:MM:SS`, ISO 8601, or `NOW()` expressions
- Pass those time values without SQL quote characters
- The server quotes absolute times in SQL. Relative `NOW()` expressions stay unquoted
- Start is inclusive (`>=`). End is exclusive (`<`)
- To include December 19 through December 22 in full, use `startTime="2026-12-19"` and `endTime="2026-12-23"`

### External databases

These tools query databases that AnyLog connects to, rather than databases created during ingestion. Use them in this order: `getExternalDatabases`, `getLocalDbmsSchema`, `getLocalResultSet`.

#### `getExternalDatabases`

Reads `external_dbms` policies from the blockchain.

- Required: `mode`
- Optional: `whereCond`
- Omit `whereCond` to list every external database
- Filter on `name`, `type`, `dbms_type`, `logical_dbms`, `ip`, `port`, `description`, `category`, or `company`
- Combine filters with `and` or `or`. Quote values that contain spaces
- Example: `whereCond` = `type = erp`
- Each policy names the AnyLog node (`ip` and `port`) and the logical database on that node (`logical_dbms`)
- Those addresses are the node's TCP address, not the database host and not the REST port
- Use `description` and `category` to pick databases that match the question
- Next step: pass `logical_dbms`, `ip`, and `port` to `getLocalDbmsSchema`
- Native command: `blockchain get external_dbms`, or `blockchain get external_dbms where <whereCond>`

#### `getLocalDbmsSchema`

Returns the schemas, tables, and columns available on one external database connection.

- Required: `logical_dbms`, `ip`, `port`, `mode`
- Take `logical_dbms`, `ip`, and `port` from an `external_dbms` policy
- `logical_dbms` is the database name on the AnyLog node at `ip:port`
- Use this for an external database. `listTables` and `listColumns` cover databases created during ingestion
- Use the returned schema to build the SQL for `getLocalResultSet`
- Native command:

```text
run client (ip:port) get local dbms schema where dbms = logical_dbms
```

#### `getLocalResultSet`

Runs a SQL query on one external database connection.

- Required: `logical_dbms`, `ip`, `port`, `query`, `mode`
- Use the same `logical_dbms`, `ip`, and `port` values from the `external_dbms` policy
- Query tables and columns returned by `getLocalDbmsSchema`
- Pass the SQL without surrounding double quotes
- Use single quotes for string literals
- Use this for an external database. `executeQuery` distributes a network query over ingested AnyLog tables
- Prefer compact queries
- If a result is blank, check the SQL and parameters, then retry with a smaller equivalent query or a small batch before concluding the feature is unsupported
- Native command:

```text
run client (ip:port) get local result set where dbms = logical_dbms and query = "sql"
```

Example `query` values:

```sql
select current_database()
```

```sql
select count(*) from erp.orders
```

### Blockchain and UNS

#### `listPolicyTypes`

Returns the unique policy types stored in the blockchain.

- Required: `mode`
- Typical types include `master`, `query`, `operator`, `publisher`, `table`, `object`, and `uns`
- Use the returned values as `policyType` for `listPolicies`
- Native command: `blockchain get * bring.unique.json [*]`

#### `listPolicies`

Returns blockchain policies of one type.

- Required: `policyType`, `mode`
- Optional: `whereCond`
- Covers infrastructure policies, table policies, UNS policies, and other metadata
- `whereCond` format: `attribute = value`, with `and` / `or` for multiple conditions
- Wrap values that contain spaces in double quotes, for example `name = "enterprise c"`
- Native command: `blockchain get <policyType> where <whereCond>`

#### `getRootPolicies`

Step 1 of UNS / policy traversal.

- Required: `mode`
- Returns top-level roots, including UNS roots with policy type `uns`
- Use the returned `id` with `getPolicyChildren`
- Native command: `blockchain get root policies exclude cluster`

#### `getPolicyChildren`

Step 2 of UNS / policy traversal.

- Required: `whereCond`, `mode`
- Optional: `policyType` (defaults to all types)
- Returns the immediate children of the matching parent
- Repeat until the target asset is found
- Leaf nodes may contain `dbms`, `table`, and `where` for `executeQuery`
- Native command: `blockchain get <policyType> where <whereCond> bring.json.children`

#### `getUNSDependencies`

Returns every UNS path that reaches one object.

- Required: `id`, `mode`
- `id` is the object policy id
- Result includes the object policy and a `paths` map
- Each `paths` key is the id of a policy that references the object. Each value is the chain of policies from a root down to that node
- Use this when an object is shared across multiple UNS branches
- `getRootPolicies` + `getPolicyChildren` finds one branch; this tool finds every branch
- Native command: `blockchain get object where id = <id> bring.paths`

### CLI help

These tools return native AnyLog CLI help for a human operator. Use the structured MCP tools above for discovery, planning, and data retrieval.

#### `listCommandsIndex`

Returns native CLI help-topic keys.

- Required: `mode`
- Examples of keys: `blockchain`, `query`, `aggregations`, `video`
- Native command: `help index where format = mcp`

#### `listCommandsByIndex`

Returns native CLI commands for one help-topic key.

- Required: `key`, `mode`
- Native command: `help index <key> where format = mcp`

#### `helpCommand`

Returns usage, explanation, examples, and documentation for one native CLI command.

- Required: `command`, `mode`
- Example: `command="get status"`
- Native command: `help <command> where format = mcp`

---

## Generating dashboards with Claude + MCP

The MCP connection lets Claude discover your live schema, sample data, and node topology. It then generates a single self-contained `.html` dashboard wired to the correct tables and queries — drop it into a browser and it works immediately.

### Quick start

1. Connect Claude Desktop to AnyLog MCP (steps above)
2. Pick a prompt template from <a href="https://github.com/AnyLog-co/MCP-Examples/tree/main/prompts" target="_blank">AnyLog-co/MCP-Examples/prompts/</a>
3. Fill in the parameters at the top:
   ```
   DATA_TYPE      = "Wind Turbine"
   QUERY_NODE     = "10.0.0.1:32349"
   DBMS           = "wind_turbine"
   TABLE          = "wind_turbine"
   UNS_NAMESPACE  = "MyOrg"
   ```
4. Paste into Claude — it discovers the schema via MCP, then generates the `.html` file
5. Open the file in a browser

### Available prompt templates

| Template | Dashboard type |
|---|---|
| `power_plant.md` | SQL queries, UNS panel, charts, drill-down |
| `node_status.md` | Node health — no SQL, diagnostic commands only |
| `rig_data.md` | Multi-rig industrial monitor with `increments()` queries |
| `wind_turbine_mcp.md` | MCP-backed live dashboard — every fetch routed through the MCP proxy at runtime (experimental) |
| `base44.md` | Hosted Base44 app — generates backend + frontend prompts |

---

## MCP-backed live dashboards (experimental)

Unlike generated dashboards that run over plain REST, an MCP-backed dashboard routes **every data fetch** through the MCP proxy at runtime:

```
Browser → POST /api/query → anylog_proxy.py (MCP mode) → MCP/SSE → AnyLog
```

This requires the Flask proxy running in MCP mode — nginx alone cannot support this.

**Costs and constraints to be aware of:**

| Concern | Detail |
|---|---|
| **Cost** | Every dashboard refresh triggers LLM-mediated MCP calls — billable on every poll cycle |
| **Latency** | MCP calls are serialized; polling frequently across many sensors will queue |
| **Proxy required** | Requires `anylog_proxy.py` in MCP mode |
| **Query discipline** | All SQL must be bounded (`LIMIT`, narrow time windows) — never `SELECT *` |

**When it makes sense:** prototyping or demos, low-frequency dashboards (refresh ≥ 5 min), or when the MCP endpoint is the only available access path. The `wind_turbine_mcp.html` dashboard includes a built-in query log, error log with `curl` reproduction, and prompt evolution log.

→ See `html/wind_turbine_mcp.html` for a working example  
→ Use `prompts/wind_turbine_mcp.md` to generate your own

---

## Ready-made dashboards

The <a href="https://github.com/AnyLog-co/MCP-Examples" target="_blank">MCP-Examples repo</a> ships three production-ready dashboards in `html/`:

| File | Description |
|---|---|
| `dashboard-node-status.html` | Node and network health — `get status`, `test node`, `test network` |
| `dashboard-power-plant.html` | Smart City Power Plant live monitor — KPI cards, phase breakdown, trend charts, UNS panel |
| `rig_data.html` | Timbergrove oil rig fleet — SVG rig diagram, per-sensor KPIs, time-series charts |

All dashboards support three connection modes selectable from an in-page config bar.

---

## Browser connection modes

Browsers cannot POST directly to AnyLog nodes in most environments due to CORS. The root cause is that browsers treat `User-Agent` as a reserved header — any attempt to set it via `fetch()` is silently ignored, and cross-origin requests can trigger a CORS preflight (`OPTIONS`) that AnyLog nodes are not configured to answer by default.

**`AnyLog-Agent` is the solution for direct browser calls.** It is a custom header that both the browser and the node control explicitly, allowing the node to whitelist it without triggering preflight. Use it as a body key in POST requests from the browser:

```json
{ "AnyLog-Agent": "AnyLog/1.23", "command": "...", "destination": "network" }
```

For environments where the node cannot be configured to return CORS headers at all, route through a proxy instead:

| Mode | How it works | Best for |
|---|---|---|
| **Direct** | Browser → AnyLog node directly | Node has CORS enabled, or dev/local testing |
| **nginx proxy** | Browser → nginx (Docker) → AnyLog node | Production, shared access, no Python needed |
| **Flask proxy** | Browser → `anylog_proxy.py` → AnyLog node | REST or MCP mode, more control |

### nginx proxy (recommended for production)

```bash
git clone https://github.com/AnyLog-co/MCP-Examples
cd MCP-Examples/proxy-nginx
```

Edit `docker-compose.yaml` — set your AnyLog node URL:
```yaml
environment:
  - ANYLOG_NODE_URL=http://HOST:PORT/
```

Start:
```bash
docker compose up -d --build
```

Open any dashboard at `http://localhost/<filename>.html`, set **Mode → nginx**, **nginx URL → `http://localhost`**.

**If AnyLog is on the same Windows machine**, use `host.docker.internal` instead of `localhost`:
```yaml
extra_hosts:
  - "host.docker.internal:host-gateway"
environment:
  - ANYLOG_NODE_URL=http://host.docker.internal:PORT/
```

Adding a new dashboard: drop a `.html` file into `html/` — no nginx restart needed, the directory is bind-mounted.

### Flask proxy

```bash
cd MCP-Examples/proxy-generic

# REST mode
python3 anylog_proxy.py --anylog-url http://HOST:PORT --html-dir ../html

# MCP mode (routes through the MCP server)
python3 anylog_proxy.py --anylog-url http://HOST:PORT/mcp/sse --html-dir ../html

# Or via Docker
docker compose up -d
```

Open a dashboard, set **Mode → proxy**, **Proxy URL → `http://localhost:8080`**.

---

## AnyLog REST API (for dashboard developers)

All requests use `POST` with a JSON body.

### SQL queries — always include `destination: "network"`

```bash
curl -X POST http://HOST:PORT \
  -H "Content-Type: application/json" \
  -d '{
    "AnyLog-Agent": "AnyLog/1.23",
    "command":      "sql mydb format=json:list and stat=false SELECT * FROM mytable LIMIT 10",
    "destination":  "network"
  }'
```

- `destination: "network"` fans the query out to all operator nodes
- `format=json:list and stat=false` returns a plain JSON array — no trailing stats object

### Node / blockchain commands — no `destination`

```bash
curl -X POST http://HOST:PORT \
  -H "Content-Type: application/json" \
  -d '{
    "AnyLog-Agent": "AnyLog/1.23",
    "command":      "get status where format=json"
  }'
```

Examples: `get status where format=json`, `test node`, `test network`, `blockchain get uns where namespace = Smart_City`

### Via Flask proxy

```bash
curl -X POST http://localhost:8080/api/query \
  -H "Content-Type: application/json" \
  -d '{"dbms": "mydb", "sql": "SELECT * FROM mytable LIMIT 10"}'
```

Response: `{"results": [...], "row_count": N, "dbms": "mydb"}`

---

## Base44 integration

<a href="https://base44.com" target="_blank">Base44</a> is an AI-native app builder. Instead of a static HTML file, Base44 produces a hosted application. The workflow is two phases:

```
Phase 1 — Claude + AnyLog MCP          Phase 2 — Claude (no MCP)
  Discover schema, UNS, topology    →     Given backend API from phase 1
  Generate: backend prompt               Generate: frontend prompt
         ↓                                        ↓
  Paste into Base44                       Paste into Base44
  (creates AnyLog REST backend)           (creates UI calling backend)
```

The Base44 backend calls AnyLog directly over REST (no proxy needed — Base44 runs server-side, so CORS is not an issue). Use `AnyLog-Agent` in the HTTP header and `format=json:list and stat=false`, then parse with:

```js
const rows = Array.isArray(response) ? response : [];
```

**SQL queries** — require `destination: "network"`:
```json
POST http://{node_ip}:{port}
Headers: { "AnyLog-Agent": "AnyLog/1.23", "Content-Type": "application/json" }
Body: {
  "command":     "sql {dbms} format=json:list and stat=false {SQL}",
  "destination": "network"
}
```

**Blockchain / node commands** — no `destination`:
```json
POST http://{node_ip}:{port}
Headers: { "AnyLog-Agent": "AnyLog/1.23", "Content-Type": "application/json" }
Body: {
  "command": "blockchain get uns where namespace = {namespace}"
}
```

Use the `prompts/base44.md` template from the MCP-Examples repo.

---

## Troubleshooting

| Symptom                                                                   | Cause                                                             | Fix                                                                                                                                            |
|---------------------------------------------------------------------------|-------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------|
| Cursor or Codex cannot reach AnyLog MCP                                   | Wrong host, REST port, or MCP path                                | Use the node REST address and include `/mcp/sse` or `/mcp`                                                                                     |
| Claude cannot reach AnyLog MCP                                            | Claude does not dynamically connect to MCP servers                | Force quit Claude and reopen the Desktop application                                                                                           |
| `Failed to fetch` / CORS error in browser                                 | Node not returning CORS headers                                   | Switch to nginx or Flask proxy mode, or use `AnyLog-Agent` as a body key for direct POST                                                       |
| Preflight (`OPTIONS`) blocked — `No 'Access-Control-Allow-Origin' header` | Browser triggered CORS preflight due to reserved header or method | Use `AnyLog-Agent` instead of `User-Agent` in the POST body; ensure node whitelists `Access-Control-Allow-Headers: AnyLog-Agent, Content-Type` |
| All MCP tool calls fail silently                                          | Missing MCP path in config                                        | SSE clients: `http://HOST:PORT/mcp/sse`. Streamable HTTP clients: `http://HOST:PORT/mcp`                                                       |
| CORS banner persists after switching proxy mode                           | Stale state                                                       | Click ↻ Refresh — clears on next successful fetch                                                                                              |
| `Is a directory` error on proxy startup                                   | Docker created config as a directory                              | `docker compose down && rm -rf nginx.conf`, recreate as file                                                                                   |
| `502 Bad Gateway` from nginx                                              | nginx can't reach AnyLog node                                     | Check `ANYLOG_NODE_URL`; on Windows use `host.docker.internal`                                                                                 |
| SQL queries return empty, status works                                    | Missing `destination: "network"`                                  | Add `"destination": "network"` to SQL request body                                                                                             |
| External database query returns a blank result                            | SQL, connection fields, or result size                            | Confirm `logical_dbms`, `ip`, and `port` from `getExternalDatabases`, check the SQL, then retry with a smaller equivalent query                 |
| MCP tools not visible in Claude Desktop                                   | Config not loaded                                                 | Quit and fully reopen Claude Desktop                                                                                                           |
| MCP returns `401` after user authentication is enabled                    | Missing or wrong Basic credentials                                | Add `Authorization: Basic <base64(username:password)>` to the MCP client. For Claude Desktop, pass that header through `mcp-proxy`.            |
| Codex Streamable HTTP tools fail on `/mcp/sse`                            | Client is using the Streamable HTTP transport                     | Point Codex at `http://HOST:PORT/mcp`                                                                                                          |