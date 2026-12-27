---
title: "SQL Storage"
description: "Connect databases, configure partitioning, and understand AnyLog's SQL dialect for querying distributed edge data."
layout: page
---
<!---
### 📜 Change Log
    - 2026-07-14 | Created document, consolidating database/table administration content that was split across
                  05- Northbound Connectors/sql-setup.md (newer, cleaner, but missing most administrative depth)
                  and 15- Appendices/C- Reference Materials/sql setup.md (older, far more complete on connection
                  options, system databases, and the get local/global/table/columns/rows/distribution family of
                  inspection commands, but never migrated forward). This page is the canonical version; both
                  sql-setup.md files can be retired/redirected here. Querying the data itself (SELECT syntax,
                  period/increments, run client ()) is deliberately out of scope — see Query Data (Training &
                  Tutorials), which now fully absorbs queries.md as the single canonical querying doc.
    - 2026-07-14 | Fixed relative links (this file lives in 03- Training & Tutorials, one level deep, not two as
                  originally assumed) and corrected the querying on-ramp's actual filename (Query Data.md, not
                  "Introduction to Querying Data.md"). Pulled the "Discover tables and columns" content (get
                  virtual tables, get data nodes) forward from queries.md's own discovery section, since it's
                  about what tables/nodes exist rather than about querying — added under Inspecting and monitoring,
                  alongside the get columns command that was already here.
    - 2026-07-14 | Rewrote Partitioning with the correct/fuller command spec: transparent-to-users framing, correct
                  interval syntax (bare year/month/week/day with an optional counter — including a documented
                  counter-plus-one quirk, `3 months` sets 4-month partitions), the wildcard table/database forms,
                  the `info table` command (exists/columns/partitions/partitions last/first/count/dates), and
                  `drop partition`'s `keep` parameter and wildcard behaviors, which weren't previously documented.
    - 2026-08-05 | Ori Shadmon | enhanced partitioning comment to support aggregation logic 
 **Date**   | **Name**       | **Change** | **Version** |
 |------------|----------------|------------|----------|
 | 2026-12-27 | Roy Shadmon    | Added the page title and documented PostgreSQL's `NAMEDATALEN` identifier limit (63 bytes on the standard build) plus AnyLog's customized `anylogco/anylog-postgres:latest` image, which supports identifiers up to 1,023 bytes. Used MQTT `run msg client` capture with `table_name_as_topic` as the example of dynamically generated table names that can exceed 63 bytes | |
 | 2026-12-21 | Roy Shadmon    | Documented `connect dbms` options `read_only`, `comment`, and `db_name`, and the `get databases` columns those options produce (`Physical DBMS`, `access_mode`, `Comment`) | |
 | 2026-07-28 | Ori Shadmon    | Fixed a direct contradiction in "Drop a partition": one sentence said it drops only the single oldest partition, another said it drops all but the newest. Confirmed behavior is all-but-newest; rewrote to state that consistently and added a warning since running it unqualified (no `keep`) can remove a lot of history at once. Also flagged a mismatch between the drop-by-name example's partition (hourly, `insert_timestamp`) and this doc's own earlier partitioning example for the same table (daily, `timestamp`) | |
 | 2026-07-28 | Ori Shadmon    | Fixed "PostgresSQL" → "PostgreSQL", "Commends" → "Commands", stray backslash artifact, and several typos (actaully/persistance/separetly/e-defined). Standardized `{keep=X}` optional-parameter notation to match the square-bracket convention used elsewhere | |
 | 2026-07-20 | Eric Aquaronne | added change log | 2.0.2606 |
 | 2026-04-25 |                | hyperlinks | |
 | 2026-04-17 |                | created document | |
--->

# SQL Storage

AnyLog stores data in local relational databases on Operator nodes. Queries issued against the network are translated
into SQL and executed on the relevant Operators, with results aggregated and returned to the querying node.

A node can connect to multiple databases simultaneously. Each database is identified by a **logical name** (the
`dbms` parameter used in commands and queries). Additionally, the capabilities and limitations of the supported
[SQL](../../07-%20CLI/04-%20SQL.md) derive from the incompatibility between the different databases.

Every AnyLog node hosts its data in a local relational database, but you never address that physical database
directly. Instead, you work with a **logical database** — a name you choose, associated with whatever physical
database actually backs it on that node. The same logical name can be backed by different physical databases on
different nodes; a node operates identically either way. This decoupling is what lets AnyLog present data spread
across many physical databases, on many machines, as a single queryable collection.

### Supported databases

* **SQLite** is a serverless, self-contained SQL database engine designed to be embedded within applications — i.e. a
file annotated by the extension `.db`. In general the content is stored under `!dbms_dir`; though unless persistence
is configured (ex. Docker volumes), the data may not continue to exist once the AnyLog agent reboots.

* **PostgreSQL** (Postgres or _psql_) is an open source relational database that resides separately from the AnyLog
agent.

While the two can be used interchangeably, Postgres is preferred when data needs to be persistent (ex. AnyLog agents
of type operator and master/metadata manager); while SQLite is a better in-memory solution for a query Agent
with logical database `system_query`.

With that said, small devices that are able to run AnyLog but not Postgres can utilize the SQLite (not in memory) option.

### PostgreSQL identifier length

By default, PostgreSQL is compiled with the `NAMEDATALEN` parameter set to 64, limiting database identifiers, including table names, to 63 bytes (`NAMEDATALEN` minus 1).
This limit is reported by the read-only `max_identifier_length` parameter. See [PostgreSQL Preset Options](https://www.postgresql.org/docs/16/runtime-config-preset.html) for additional information.

In certain data ingestion scenarios, such as MQTT-based ingestion, AnyLog dynamically generates table names.
The `run msg client` command subscribes to an MQTT broker and maps incoming messages to tables in a local database.
When `table_name_as_topic = true`, AnyLog derives the table name from the full MQTT topic path by replacing forward slashes with underscores and converting all characters to lowercase.

For example, messages published to the topic `Plant/CX1/Motor1` are stored in the table `plant_cx1_motor1`.

In deployments with deeply nested topic hierarchies representing facilities, production lines, equipment, and sensors, dynamically generated table names can easily exceed PostgreSQL's default 63-byte limit.

See [MQTT Message Broker](../../06-%20Networking%20&%20Security/05-%20MQTT%20Message%20Broker.md#topic-matching-and-table-naming) for additional information on topic matching and dynamic table naming.
To accommodate longer dynamically generated table names, AnyLog provides a customized PostgreSQL build that supports extended identifier lengths of up to 1,023 bytes. The Docker image is `anylogco/anylog-postgres:latest` and can be freely downloaded.

## Database Commands

When defining a database connection, there's no need to pre-create the logical database outside of AnyLog.
If `db_name` is omitted, Postgres uses the logical name and creates that database when it does not exist.
With SQLite, the system automatically creates a new file for the database under `!dbms_dir`.
A connection opened with `read_only = true` does not create a missing Postgres database.

Disconnecting & Dropping database(s) works the same way but from the other direction. This means that AnyLog is also
intelligent enough to tell you "this db is being used" and blocks the user from actually dropping the database.

> Warning, when connecting to a database that's not file-based, the user credentials being used to connect need to have
> the proper permissions. Read/write connections need write access. A `read_only = true` connection needs read access.

* Connect to Database - `connect dbms` associates a logical database name with a physical database. Different physical 
databases need different connection details, all supplied as options on the same command:

| Option              | Description |
|---------------------|---|
| `[logical_db_name]` | The logical AnyLog name of the database. Later commands such as `sql` and `disconnect dbms` use this name |
| `type`              | Physical database: `sqlite`, `psql`, or `pi` (PI System/OSIsoft historian — confirm current support before relying on this; not otherwise documented in this tree) |
| `user` / `password` | Credentials recognized by the physical database |
| `ip` / `port`       | Physical database's network location |
| `memory`            | If `true`, tables are kept in RAM rather than on disk (SQLite only — not supported by PostgreSQL) |
| `connection`        | A raw database connection string, as an alternative to the individual fields above |
| `autocommit`        | If `false`, groups multiple statements into a single transaction |
| `unlog`             | If `true`, skips writing changes to the write-ahead log — faster inserts, at the cost of durability on failure |
| `read_only`         | If `true`, marks the connection as read-only. Default is `false`. For Postgres this skips write setup such as `CREATE EXTENSION`, and a failed connect does not try to create the database |
| `comment`           | Optional note stored with the connection and shown by `get databases` |
| `db_name`           | Physical Postgres database. If omitted, Postgres uses the logical name and creates that database when it does not exist. With `db_name`, more than one logical connection can open the same physical database |

> Notes:
> - For SQLite, the logical name can include a path to control where the data is kept; otherwise it's placed
>  under the default location (`!dbms_dir`).
> - `unlog = true` is recommended for `system_query` (below), since query results there are disposable — but not
>  for your actual user data.
> - The name after `connect dbms` is the logical AnyLog name. `db_name` is the physical Postgres database.

```anylog
connect dbms [logical-name] where type = [sqlite|psql] and [options]

# SQLite 

connect dbms my_data where type = sqlite

connect dbms my_data where type = sqlite and memory = true    # in-memory only

# PostgreSQL 

connect dbms my_data where type = psql and user = anylog and password = demo and ip = 127.0.0.1 and port = 5432

# Read-only Postgres connection to an existing physical database
connect dbms company_erp where type = psql and user = anylog and password = demo and ip = db.example.com and port = 5432 and db_name = erp and read_only = true and comment = "Company ERP replica"
```

To publish that connection and query it from other nodes, REST, or MCP, see [Connecting to an External Database](./06-%20Connecting-External-Database.md).

* Verify connection

`get databases` lists every database connected on the node:

```anylog
get databases
```

| Column | Description |
|---|---|
| `Logical DBMS` | The AnyLog name from `connect dbms` |
| `Physical DBMS` | The Postgres database that was opened or created. Blank for other engines |
| `Owner` | `system` or `user` |
| `IP:Port` | Database host and port, or `Local` for SQLite |
| `Configuration` | Connection settings such as autocommit and fsync. Read-only Postgres connections also show `Read Only` |
| `Storage` | `Persistent`, `MEMORY`, or the SQLite file path |
| `access_mode` | `read/write` by default, and `read` when the connection was opened with `read_only = true` |
| `Comment` | The optional `comment` from `connect dbms`. This is the rightmost column |

Example output after the connections above, plus the node's system databases:

```
Active DBMS Connections
Logical DBMS  Physical DBMS  Owner   IP:Port              Configuration                                 Storage     access_mode  Comment
------------  -------------  ------  -------------------  --------------------------------------------  ----------  -----------  -------------------
almgm         almgm          system  127.0.0.1:5432       Autocommit On, Fsync on                       Persistent  read/write
my_data       my_data        user    127.0.0.1:5432       Autocommit On, Fsync on                       Persistent  read/write
company_erp   erp            user    db.example.com:5432  Autocommit On, Read Only, Fsync on            Persistent  read         Company ERP replica
system_query                 system  Local                Autocommit On, RAM, Fsync full (after write)  MEMORY      read/write
```

```anylog
get tables where dbms = my_data            # list tables in a database
get columns where dbms = my_data and table = my_table   # list columns
```

* Disconnecting from database
```anylog 
disconnect dbms [db name]
```

* Drop database - note the database must be disconnected before being dropped

```anylog 
drop dbms [dbm name] where type = [sqlite|psql] and [options]

# SQLite 
drop dbms my_data where type = sqlite

# PostgreSQL 
drop dbms my_data where type = psql and user = anylog and password = demo and ip = 127.0.0.1 and port = 5432
```
> Dropping database means all its content will be gone.

## Tables

Table creation is based on the content coming into the operator node and associated mapping (if relevant).

Before defining a new logical table, the operator node first utilizes the database and table name from the file
name (ex. `[db name].[table name].0.0.json`) in order to check whether the table already exists locally, and if not,
whether it exists on the blockchain. Then, based on the blockchain (i.e. not the first time this database/table is
seen), it defines the table in the local operator node's database.

This means that while operators are separate entities, the moment they reside on the same blockchain it is not possible
for 2 operators to have the same database and table name but different schemas.

> Automation of the create process is done when specifying `create_table=true` as part of the `run operator` command.

* Create table - this function only works when the table schema exists as a `table` policy on the blockchain, or is
one of the pre-defined tables (`blockchain.ledger` and `almgm.tsd_info`) in the platform

```anylog
create table [table-name] where dbms = [dbms-name]
```

* Drop a table - if [partitioning](#table-partitioning) is defined, then dropping the table will also remove the
associated partitioning.

```anylog
drop table [table-name] where dbms = [dbms-name]
```

> Dropping a table locally does not remove it from the blockchain. In order to remove the table from the blockchain a
> user needs to remove the `table` policy and the associated `cluster` policies.

* Drop table across all the operators in the network - no matter the cluster the table resides under. 

Unlike the standard `drop table` that only removes the local copy of the table, `drop network table` removes the table  
from operator containing the data *and* removes its metadata definition, in one call. Since some nodes may be offline 
when this runs, use `test network table` both before and after, to confirm which nodes actually had the table and which 
of those the drop actually reached.

```anylog
drop network table where name = [table name] and dbms = [dbms name] and master = [master_node]

drop network table where name = ping_sensor and dbms = lsl_demo and master = 10.0.0.25:2548
```

### Table Partitioning

Partitioning splits a large table into time-based segments, so queries only scan the relevant slice instead of
the entire table, and old data can be cleaned up automatically. Partitioning is **transparent to users and
applications** — you always interact with data using the table's name; AnyLog handles distributing the
processing across the underlying partitions itself. Any date-time column on the table can be used as the
partition column, not just `timestamp`/`insert_timestamp`.

* Creating Partitioning

```anylog
partition [dbms-name] [table-name] using [timestamp-column] by [interval]

# partition all the tables in the database 
partition my_data * using insert_timestamp by 1 week

# partition a specific table in the database 
partition my_data ping_sensor using timestamp by 1 day
```
> Time interval options: `year`, `month`, `week`, `day` — singular or plural, optionally with a counter:

> **If this database also stores aggregation output** (see [Aggregation Functions](../02-2%20Data%20Aggregations.md) <!-- TODO: fill in the actual relative path once file locations are confirmed, e.g. ../02-%20.../02-2%20Data%20Aggregations.md#partitioning-and-aggregations -->),
> avoid the wildcard (`*`) form above for that database — it forces raw and aggregation tables onto the same
> interval and retention. Partition (and schedule cleanup for) the raw table and the aggregation table separately
> instead.

* View partitions

```anylog
get partitions
get partitions where dbms = my_data
get partitions where dbms = my_data and table = ping_sensor
```

* Drop a partition

Drops all partitions except the newest/active one (the active partition is never dropped):

```anylog
drop partition where dbms=[db name] and table=[table name] and [keep=X]

# example
drop partition where dbms = my_data and table = ping_sensor
```
> `keep` (optional) tells the system how many of the newest partitions to keep — e.g. `keep=3` removes everything
> except the last 3. Without `keep`, the command removes every partition except the newest one — this can drop a
> lot of history in one call if run without `keep` on a table with many partitions, so double-check before running
> it unqualified.

* Drop specific partitioned table
```anylog
drop partition [partition table name] where dbms = [db name] and table = [table name]

# example 
drop partition par_ping_sensor_2026_07_27_01_h12_insert_timestamp where dbms=my_data and table=ping_sensor
```

> The example above uses `insert_timestamp` with an hourly-style partition name, but the only partitioning example
> shown earlier in this doc for `ping_sensor` uses the `timestamp` column, partitioned daily. Worth using a name
> consistent with that (daily, on `timestamp`) unless `ping_sensor` is genuinely partitioned differently in this
> context.

* Scheduler process to clean old partitions

```anylog
schedule time = 1 day and name = "Drop old data" task drop partition where dbms = my_data and table = ping_sensor and keep=3 
```