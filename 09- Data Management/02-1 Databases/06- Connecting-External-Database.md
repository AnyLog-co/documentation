---
title: "Connecting to an External Database"
description: "Connect AnyLog to an existing Postgres database, publish it as an external_dbms policy, and query its schema and rows from the CLI, REST, or MCP."
layout: page
---
<!---
### 📜 Change Log
 **Date**   | **Name**       | **Change** | **Version** |
 |------------|----------------|------------|----------|
 | 2026-12-21 | Roy Shadmon    | Created document for connecting an external Postgres database, publishing `external_dbms`, and querying schema and rows | |
--->

# Connecting to an External Database

AnyLog can open a live connection to a database that already exists outside the AnyLog ingestion path. That is useful for systems such as an ERP, where orders, inventory, customers, and production records already live in Postgres. Once the connection is published, operators, applications, and AI clients can look up the schema and run SQL against that system through the AnyLog node that holds the connection.

Enterprise data stays queryable next to plant and sensor data. The node uses a read-only connection for this path, so the external system stays the system of record.

This feature currently supports external Postgres databases and databases that use the Postgres API. In future releases, we will support other databases, but contact us if you need us to integrate a specific connector.

MCP clients use the same sequence through three tools: [`getExternalDatabases`](../../11-%20Extended%20Services/04-%20mcpAI.md#getexternaldatabases), [`getLocalDbmsSchema`](../../11-%20Extended%20Services/04-%20mcpAI.md#getlocaldbmsschema), and [`getLocalResultSet`](../../11-%20Extended%20Services/04-%20mcpAI.md#getlocalresultset). See [MCP & AI Integration](../../11-%20Extended%20Services/04-%20mcpAI.md#external-databases).

The setup order is:

1. Connect the database on the AnyLog node
2. Publish the `external_dbms` policy
3. Run the three query commands

REST calls that read data use `GET`. To run a command on another node, send that node's TCP address in the `destination` header. The server adds `run client`.

Connection options such as `db_name`, `read_only`, and `comment` are documented in [SQL Storage](./01-%20SQL%20Storage.md).

## 1. Connect the database

Run this on the AnyLog node that will open the Postgres connection. `production_erp` is the logical AnyLog name. `db_name = erp` is the physical database on the server.

```text
connect dbms production_erp where type = psql and user = <user> and password = <password> and ip = db.example.com and port = 5432 and db_name = erp and read_only = true and comment = "ERP production database"
```

`db_name` is required when the AnyLog logical name differs from the Postgres database name. If `db_name` is omitted, AnyLog uses the logical name as the physical database name. `read_only = true` sets `access_mode` to `read`.

Confirm the connection:

```text
get databases
```

```text
Active DBMS Connections
Logical DBMS    Physical DBMS  Owner   IP:Port              Configuration                                 Storage     access_mode  Comment
--------------  -------------  ------  -------------------  --------------------------------------------  ----------  -----------  -----------------------
almgm           almgm          system  127.0.0.1:5432       Autocommit On, Fsync on                       Persistent  read/write
production_erp  erp            user    db.example.com:5432  Autocommit On, Read Only, Fsync on            Persistent  read         ERP production database
system_query                   system  Local                Autocommit On, RAM, Fsync full (after write)  MEMORY      read/write
```

`Physical DBMS` shows `erp`. `access_mode` is `read`. `Comment` shows the note from `connect dbms`.

## 2. Publish the `external_dbms` policy

The policy tells the network which AnyLog node holds the connection. `ip` and `port` are that AnyLog node's TCP address. `logical_dbms` is the name used in `connect dbms`.

```anylog
<new_policy = {
    "external_dbms": {
        "name": "company_erp",
        "type": "erp",
        "dbms_type": "PostgreSQL",
        "logical_dbms": "production_erp",
        "ip": "10.0.0.25",
        "port": 32148,
        "description": "ERP production database",
        "category": "erp",
        "company": "my_company"
    }
}>

blockchain insert where policy = !new_policy and master = !ledger_conn and local = true
```

AnyLog adds `id`, `date`, and `ledger` when the policy is stored.

## 3. Query the external database

Use the three commands in this order. MCP clients call the matching tools in the same order.

| Step | CLI | MCP tool |
|---|---|---|
| List published external databases | `blockchain get external_dbms` | `getExternalDatabases` |
| List schemas, tables, and columns | `get local dbms schema where dbms = production_erp` | `getLocalDbmsSchema` |
| Run SQL on that database | `get local result set where dbms = production_erp and query = "..."` | `getLocalResultSet` |

Take `logical_dbms`, `ip`, and `port` from the `external_dbms` policy for the last two steps.

### `getExternalDatabases`

Lists published external databases. Filter on `name`, `type`, `dbms_type`, `logical_dbms`, `ip`, `port`, `description`, `category`, or `company`.

CLI:

```text
blockchain get external_dbms
blockchain get external_dbms where type = erp
blockchain get external_dbms where name = company_erp
blockchain get external_dbms where company = my_company and category = erp
blockchain get external_dbms where description = "ERP production database"
```

REST:

```bash
curl --request GET 'http://127.0.0.1:32149' \
  --header 'AnyLog-Agent: AnyLog/1.23' \
  --header 'command: blockchain get external_dbms'
```

```json
[{"external_dbms": {"name": "company_erp", "type": "erp", "dbms_type": "PostgreSQL", "logical_dbms": "production_erp", "ip": "10.0.0.25", "port": 32148, "description": "ERP production database", "category": "erp", "company": "my_company", "id": "a1b2c3d4e5f6789012345678abcdef01", "date": "2026-12-21T23:24:35.999010Z", "ledger": "global"}}]
```

MCP: call `getExternalDatabases`. Omit `whereCond` to list every external database, or pass a filter such as `type = erp`.

### `getLocalDbmsSchema`

Lists the schemas, tables, and columns on the connected node. Use this schema to write the SQL for the next command.

The command returns JSON with `database` and `tables`. Each table includes `schema`, `table`, and `columns`. Each column includes `name`, `type`, `nullable`, `position`, `precision`, `scale`, `default`, and `max_length`.

A typical ERP schema includes tables such as customers, items, and production orders. The command returns the full set; a short excerpt looks like this:

```text
erp.customers: customer_no, name, channel
erp.items: item, description, kind
erp.production_orders: order_no, lot, item, status
```

CLI on the node that holds the connection:

```text
get local dbms schema where dbms = production_erp
```

CLI from another node:

```text
run client (10.0.0.25:32148) get local dbms schema where dbms = production_erp
```

REST on the connected node:

```bash
curl --request GET 'http://127.0.0.1:32149' \
  --header 'AnyLog-Agent: AnyLog/1.23' \
  --header 'command: get local dbms schema where dbms = production_erp'
```

REST through the node named in the policy:

```bash
curl --request GET 'http://127.0.0.1:32149' \
  --header 'AnyLog-Agent: AnyLog/1.23' \
  --header 'destination: 10.0.0.25:32148' \
  --header 'command: get local dbms schema where dbms = production_erp'
```

The destination form prefixes the same JSON with:

```text
[From Node 10.0.0.25:32148]
```

MCP: call `getLocalDbmsSchema` with `logical_dbms`, `ip`, and `port` from the policy.

### `getLocalResultSet`

Runs SQL on that database. This path uses the external database's own Postgres SQL, including schema-qualified table names, `WHERE`, `ORDER BY`, `LIMIT`, and aggregates such as `COUNT(*)`.

Quote the SQL on the CLI so spaces, `=`, and parentheses stay in one token. Use single quotes for string literals inside the SQL. Prefer compact queries that return the columns and rows needed for the question.

The command returns JSON with `database`, `columns`, `rows`, and `row_count`.

CLI on the node that holds the connection:

```text
get local result set where dbms = production_erp and query = "select count(*) from erp.customers"
get local result set where dbms = production_erp and query = "select customer_no, name, channel from erp.customers order by customer_no"
get local result set where dbms = production_erp and query = "select item, description, kind from erp.items where kind = 'finished good' order by item limit 5"
```

CLI from another node:

```text
run client (10.0.0.25:32148) get local result set where dbms = production_erp and query = "select count(*) from erp.customers"
```

REST on the connected node:

```bash
curl --request GET 'http://127.0.0.1:32149' \
  --header 'AnyLog-Agent: AnyLog/1.23' \
  --header 'command: get local result set where dbms = production_erp and query = "select count(*) from erp.customers"'
```

```json
{"database": "production_erp", "columns": ["count"], "rows": [[7]], "row_count": 1}
```

REST through the node named in the policy:

```bash
curl --request GET 'http://127.0.0.1:32149' \
  --header 'AnyLog-Agent: AnyLog/1.23' \
  --header 'destination: 10.0.0.25:32148' \
  --header 'command: get local result set where dbms = production_erp and query = "select count(*) from erp.customers"'
```

```text
[From Node 10.0.0.25:32148] {"database": "production_erp", "columns": ["count"], "rows": [[7]], "row_count": 1}
```

A short customers query returns the selected columns:

```json
{"database": "production_erp", "columns": ["customer_no", "name", "channel"], "rows": [["C1001", "Example Drug Co.", "drug chain"], ["C1002", "Example Wholesale", "wholesaler"]], "row_count": 2}
```

A JSON POST body is also treated as GET, so the same command and destination fields work there:

```bash
curl --request POST 'http://127.0.0.1:32149' \
  --header 'AnyLog-Agent: AnyLog/1.23' \
  --header 'Content-Type: application/json' \
  --data '{"command":"get local result set where dbms = production_erp and query = \"select count(*) from erp.customers\"","destination":"10.0.0.25:32148"}'
```

MCP: call `getLocalResultSet` with `logical_dbms`, `ip`, `port`, and `query`. Pass the SQL without surrounding double quotes.
