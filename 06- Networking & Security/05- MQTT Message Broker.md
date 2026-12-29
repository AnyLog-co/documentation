---
title: "MQTT Message Broker"
description: Configure AnyLog for MQTT ingestion, including external brokers, AnyLog as the broker, auto UNS policies, table_per_value and generated_tables, table naming, TLS, MQTT over WebSocket (WS/WSS), debugging, and worked use cases.
layout: page
source_path: "background processes.md#message-broker"
---

<!---
### 📜 Change Log
 **Date**   | **Name** | **Change** | **Version** |
 |------------|--|------------|----------|
 | 2026-07-20 | Eric Aquaronne | added change log | 2.0.2606 |
 | 2026-07-25 | Ori Shadmon | Consolidated four previously separate documents into this single Networking &
   Security reference, per request: (1) this file's own prior content ("Using a Message Broker" — the deep
   connection/config/topic-param reference, QoS, `bring`, REST-broker mode, UNS policies, and debugging); (2)
   "02 Broker Setup Example.md" (the worked subscribe/publish/validate walkthrough); (3) "02-1 Broker Setup TLS
   Example.md" (MQTT TLS/mTLS setup); (4) the "Registering a Mapping Policy" section from the southbound
   Message Broker doc (policy-based mapping via the blockchain — genuinely new content not covered here
   before). The southbound "Message Broker" doc and the northbound "Data Forwarding" doc are being trimmed to
   summaries that link here, rather than maintaining three overlapping copies of the same mechanics.
   Fixed grammar throughout ("user are" → "users are", "ALl" → "All", "the the", "returns" → "is returned",
   missing "the" in a few places). **Flagging, not resolving:** this document (like several source docs before
   it) uses `run msg client` and `run mqtt client` interchangeably, sometimes in the same section, with no
   indication of whether these are true aliases or one is a typo carried forward repeatedly. Also flagging one
   port that doesn't match this doc set's established convention: `master_node = 10.0.0.185:2548` in the UNS
   example — every other Master TCP port example elsewhere is `32048`; `2548` looks like it may be missing a
   leading `3`, but I'm not certain enough to silently "fix" a working example.
| 2026-08-13 | Roy Shadmon | New descriptions on how to use MQTT in AnyLog and separating Kafka to a different page. | 
| 2026-09-10 | Massimiliano Pinto | Added MQTT over WebSocket (WS/WSS): `transport`, `ws_path`, `tls`, `tls_insecure`; subscribe and publish examples; EMQX lab setup. Placed section after MQTT over TLS and mTLS. |
| 2026-11-30 | Massimiliano Pinto | New commands and UNS examples. |
--->

## Overview

MQTT is useful when devices, gateways, and applications need to publish telemetry through a lightweight
publish/subscribe protocol. AnyLog handles MQTT with two cooperating services:

* **Message broker**: receives MQTT messages from publishers. This can be an external broker such as Mosquitto,
HiveMQ, CloudMQTT, or AnyLog's built-in broker.
* **Message client**: subscribes to MQTT topics and maps matching messages into AnyLog tables and UNS policies.

Even when AnyLog is the broker, the `AnyLog Message Client` is still required. The broker accepts the MQTT packet;
the message client decides how the topic and payload become tables, columns, and Unified Namespace metadata. The
advantage is that publishers can send directly to the AnyLog operator's MQTT broker port, removing the separate
external broker hop. For example, a sensor publishing to `[topic]` can be mapped by the local message client into
`[dbms].[table]` and made available to distributed SQL queries.

| External broker pattern | AnyLog-as-broker pattern   |
|---|----------------------------|
| `Sensor / Publisher` | `Sensor / Publisher`       |
| ↓ | ↓                          |
| `External MQTT Broker` | `AnyLog MQTT Broker` & `AnyLog Message Client`    |
| ↓ |                           |
| `AnyLog Message Client` |                            |
| ↓ | ↓                          |
| `AnyLog table + UNS policies` | `AnyLog table + UNS policies` |

This AnyLog as a broker pattern reduces latency, network egress, failure points, and the need to manage an additional software
service. Here, AnyLog manages both the broker and the client, which simplifies deployments and operational
management. Another advantage is that AnyLog enables broker and client parallelization:
multiple AnyLog Brokers and Message Clients can run across operators, sites, or locations while still
presenting distributed data as if it is hosted on a single logical system through the AnyLog network.

External brokers are still useful when a site already has MQTT infrastructure, when multiple AnyLog or non-AnyLog
consumers must read the same feed, or given a specific use case or requirement. In that pattern, configure AnyLog
as a subscriber to the external broker and the same single logical system view is still provided.

## Page Summary

Use this page as a configuration reference and jump to the section that matches the task:

* [Enable AnyLog as an MQTT Broker](#enable-anylog-as-an-mqtt-broker): start the built-in broker, review broker
options, and validate that the MQTT port is active.
* [Run an MQTT Message Client](#run-an-mqtt-message-client): subscribe to MQTT topics and define the connection,
client, and topic options that map messages into AnyLog.
* [Topic matching and table naming](#topic-matching-and-table-naming): understand MQTT case sensitivity, AnyLog
name normalization, generated table precedence, and possible case-only table collisions.
* [Mapping JSON Payloads](#mapping-json-payloads): use `bring` expressions and explicit column mappings when
auto UNS table generation is not used.
* [Auto UNS Policies](#auto-uns-policies): generate tables and UNS policies automatically from matching
topics and JSON payloads, including `table_per_value`, `generated_tables`, `uns_objects`, and `uns_column`.
* [Registering a Mapping Policy](#registering-a-mapping-policy): store reusable mappings on the blockchain and
reference them from message-client subscriptions.
* [Publishing MQTT Data](#publishing-mqtt-data): publish test messages from AnyLog or Mosquitto.
* [MQTT over TLS and mTLS](#mqtt-over-tls-and-mtls): configure certificate-based broker security.
* [MQTT over WebSocket (WS/WSS)](#mqtt-over-websocket-wswss): subscribe and publish over WS/WSS to an external broker (for example EMQX).
* [Debugging and Validation](#debugging-and-validation): inspect clients, broker activity, streaming status,
generated tables, and ingestion errors.
* [Example Use Cases](#example-use-cases): walk through multi-operator ingestion, `table_prefix`,
`table_name_as_topic`, schema-change behavior, case-sensitive topics, and AnyLog as the broker.

## Enable AnyLog as an MQTT Broker

Use this command when publishers should connect directly to the AnyLog node:

```anylog
<run message broker where
    external_ip = [ip] and external_port = [port] and
    internal_ip = [local_ip] and internal_port = [local_port] and
    bind = [true|false] and threads = [threads count]>
```

### Broker options

| Option | Description |
|---|---|
| `external_ip` | IP address advertised or used by external publishers. |
| `external_port` | MQTT broker port exposed to external publishers. Common defaults are `1883` for MQTT and `8883` for MQTT over TLS. |
| `internal_ip` | Optional internal/local network IP. |
| `internal_port` | Optional internal/local broker port. |
| `bind` | `true` binds to the configured address; `false` commonly binds to all interfaces for the exposed port. |
| `threads` | Number of broker worker threads. Default is `6` when omitted. |
| `enable_tls` | `true` enables TLS for the broker listener. |
| `tls_cert` | Server certificate file used by the broker. |
| `tls_key` | Server private key file used by the broker. |
| `users_ca` | CA certificate used to validate client certificates for mTLS. |
| `allowed_users` | Optional list of permitted client certificate CN values. |

### Example: starting an AnyLog MQTT broker

```anylog
<run message broker where
    external_ip = 192.168.0.138 and external_port = 2001 and
    internal_ip = 192.168.0.138 and internal_port = 2001 and
    bind = true and threads = 3>
```

Validate that the broker is bound:

```anylog
AL operator1 > get connections
Type      External Address    Internal Address    Bind Address
---------|-------------------|-------------------|-------------------|
TCP      |192.168.0.138:32148|192.168.0.138:32148|192.168.0.138:32148|
REST     |192.168.0.138:32149|192.168.0.138:32149|0.0.0.0:32149      |
Messaging|192.168.0.138:2001 |192.168.0.138:2001 |192.168.0.138:2001 |
```

You will see broker and topic information once you assign a Message Client

```anylog
AL operator1 > get msg broker
     Broker Topic    Client ID Messages Success Failure
     ------|--------|---------|--------|-------|-------|
     local |broker/#|        1|       0|      0|      0|
```

You will MQTT stats after the first publish

```anylog
AL operator1 > get local broker
Message Broker Stat
Protocol IP            Event   TLS User Success Last message time   Error Last error time     Error Code              Details
--------|-------------|-------|---|----|-------|-------------------|-----|-------------------|-----------------------|-----------|
MQTT    |192.168.0.138|CONNECT|no |    |      1|2026-08-10 09:53:12|    0|                   |                       |           |

AL operator1 > get streaming
Statistics
                 Put    Put     Streaming Streaming Cached Counter    Threshold   Buffer   Threshold  Time Left Last Process
DBMS-Table       files  Rows    Calls     Rows      Rows   Immediate  Volume(KB)  Fill(%)  Time(sec)  (Sec)     HH:MM:SS
----------------|------|-----|-|---------|---------|------|----------|-----------|--------|----------|---------|------------|
mydb.broker_data|     0|    0| |        1|        1|     0|         0|         10|     0.0|         1|        1|00:00:30    |
```

If a port fails to bind:

```anylog
get error log
get ip list
```

## Run an MQTT Message Client

The message client subscribes to MQTT topics and maps matching messages into AnyLog.

```anylog
run msg client where [connection parameters] and [config parameters] and topic = (topic params)
```

A single `run msg client` command can include multiple `topic = (...)` blocks.

### Connection options

| Option | Description |
|---|---|
| `broker` | Broker URL or IP. Use `local` for this node's own AnyLog broker. If the IP/port matches a local `run message broker`, it resolves like `local`. Optional `ws://host` or `wss://host[/path]` sets WebSocket transport (and TLS when using `wss://`). |
| `port` | Broker port. Default is `1883`. Common external-broker ports: `1883` (MQTT TCP), `8083` (MQTT over WS), `8084` (MQTT over WSS) on EMQX. |
| `transport` | `tcp` (default) or `websockets` (`ws` / `websocket` are accepted aliases). Use `websockets` for MQTT over WebSocket. |
| `ws_path` | WebSocket URL path. Default is `/mqtt` when `transport = websockets`. Broker-specific (EMQX and HiveMQ commonly use `/mqtt`). |
| `tls` | `true` enables TLS for the MQTT client connection (required for WSS when not using `broker = wss://...`). Not implied by port number alone. |
| `tls_insecure` | `true` skips certificate verification. For self-signed certificates (ie lab), for example EMQX default WSS on `8084`. Do not use against production CAs. |
| `user` | MQTT username, if required. |
| `password` | MQTT password, if required. |
| `client_id` | MQTT client ID, if required by the broker. |
| `project_id` | Broker/project identifier for brokers that require it. |
| `location` | Name identifying the broker/service location. |
| `private_key` | Private key used by broker integrations that require key-based authentication. |
| `master_node` | Master node TCP address used when `auto_uns = true` creates UNS policies. |

### Client options

| Option | Description |
|---|---|
| `log` | `true` enables MQTT client log callback output. No effect when the node itself is the broker. |
| `log_error` | `true` writes messages that fail processing to `err_<broker ID>_<topic>` in the error directory. |
| `qos` | Default MQTT Quality of Service for subscriptions. Default is `0`. |
| `prep_dir` | Directory for organizing incoming message data. |
| `watch_dir` | Watch directory location. |
| `err_dir` | Error directory location. |
| `persist` | `true` writes incoming messages to files instead of processing them immediately. Useful for capturing raw input. |

### Topic options

| Option | Description |
|---|---|
| `name` | MQTT topic subscription. `#` subscribes to all topics. A suffix such as `A/#` dynamically matches child topics under `A/`. |
| `qos` | Per-topic QoS override. |
| `dbms` | Logical AnyLog database name, or a `bring` command that extracts it from the message. |
| `table` | Explicit table name, or a `bring` command that extracts it from the message. In `auto_uns = true`, omit this when AnyLog should derive table names from topics. Ignored when the policy names a table (see [Auto UNS Policies](#auto-uns-policies)). |
| `table_prefix` | In `auto_uns = true`, when `table` is omitted, writes to `{table_prefix}_{last_topic_segment}`. Ignored when `table` is set or `table_name_as_topic = true`. |
| `table_name_as_topic` | `true` derives the table from the full topic path. For example, `C/A/data` becomes `c_a_data`. Ignores `table` and `table_prefix`. |
| `column.[name].[type]` | Explicit column mapping paired with a `bring` command. Used when `auto_uns` is omitted or `false`. |
| `auto_uns` | `true` auto-generates tables and UNS policies from the topic and JSON payload. Replaces the `dynamic` option. `table_per_value` and `generated_tables` require it. |
| `table_per_value` | `true` splits a single topic that carries all the data into different tables, one per key of the message, each with its own UNS leaf. Requires `auto_uns = true`. |
| `generated_tables` | `(a + b, c + d)` groups message keys so that each group is one table. Keys in no group get their own table. Used with `table_per_value = true`. |
| `uns_objects` | `(name, name)` lists the UNS leaves to create under the topic. In case of a single topic that allows the creation of different UNS leaves. Only the listed names become objects. |
| `uns_column` | Column name stored on each leaf object (`column = <name>`). Example: the row has a generic column `value`, so `uns_column = value` stores `column = value` on each leaf. |
| `group_by_attributes` | `[name, ...]` lists the names whose values are stored on each UNS object as its `where` (for example `[station_id]` gives `station_id = 'WS-001'`). Stays in the topic. |
| `constants` | `{"name": "value"}` sets literal values for keys the payload cannot carry, such as `station_id` or `plc_id`. Each key is stored as a column with that value on every row. Stays in the topic. |
| `policy` | Reusable mapping policy previously inserted into the blockchain. Replaces inline `dbms`, `table`, and `column...` mappings. |

## Topic matching and table naming

MQTT topic matching is traditionally case-sensitive. A subscription to `C/#` matches `C/data`; it does not match `c/data`.

AnyLog preserves MQTT's case-sensitive subscription behavior.
However, AnyLog does more than subscribe to and forward MQTT messages.
It ingests MQTT data directly into local storage at the edge, automatically
creating and managing the database objects needed to make that data immediately queryable.

Because these database objects become part of a distributed AnyLog environment and can be
queried across many independent nodes, AnyLog normalizes generated database, table, prefix,
and column names to provide a consistent naming convention across the system. Uppercase letters
are converted to lowercase, while spaces and unsupported characters are converted to underscores.
This prevents logically equivalent objects from being created under names that differ only by
capitalization and provides consistent references across local storage, distributed queries,
metadata, and applications, especially because databases are case insensitive.

> **Important:** MQTT subscription matching itself remains case-sensitive. `C/#` does not match `c/data`. To ingest both topic paths, configure subscriptions for both `C/#` and `c/#`. If they represent different data sources, ensure that their generated or explicitly configured AnyLog table names do not collide.

For example, MQTT considers these two topics different:

```text
Plant/CX1/Motor1
plant/cx1/motor1
```

With:

```text
table_name_as_topic = true
```

both are normalized by AnyLog to:

```text
plant_cx1_motor1
```

Similarly:

```text
C/data
c/data
```

both generate `c_data` when `table_name_as_topic = true`, and both generate `data` when using the default last-segment table naming.

If publishers use capitalization to distinguish different data sources, configure those sources to map to distinct database objects by assigning different `table` values, unique `table_prefix` values, separate `dbms` names, or by changing the MQTT topic convention so that the distinction is not based only on case.

For the topic `Plant/CX1/Motor1`, table naming precedence is:

| Topic settings                          | Resulting table    |
| --------------------------------------- | ------------------ |
| `table_name_as_topic = true`            | `plant_cx1_motor1` |
| `table = some_table`                    | `some_table`       |
| `table_prefix = prefix1` and no `table` | `prefix1_motor1`   |
| `auto_uns = true` with no table settings | `motor1`           |

### Example Message Client Commands

Say you want to subscribe to the topic `data/#`, and publish data like:

```bash
mosquitto_pub \
  -p 2001 \
  -h 192.168.0.138 \
  -t data/my_data \
  -m '{"Broker":"A","value":50.7, "temp": 12.2}'
```

Data will be written to `dbms=mydb` and `table_name = data_my_data`

```anylog
<run msg client where
	broker = 192.168.0.138 and port = 2001 and
	master_node = 192.168.0.138:32048 and
	topic = (
		name = "data/#" and
		dbms = mydb and
		auto_uns = true and
		table_name_as_topic = true
	)>
```

Data will be written to `dbms=mydb` and `table_name = my_prefix_my_data`:

```anylog
<run msg client where
	broker = 192.168.0.138 and port = 1884 and
	master_node = 192.168.0.138:32048 and
	topic = (
		name = "data/#" and
		dbms = mydb and
		auto_uns = true and
		table_prefix = my_prefix
	)>
```

Data will be written to `dbms=mydb` and `table_name = my_data`:

```anylog
<run msg client where
	broker = 192.168.0.138 and port = 1884 and
	master_node = 192.168.0.138:32048 and
	topic = (
		name = "data/#" and
		dbms = mydb and
		auto_uns = true
	)>
```

Data will be written to `dbms=mydb` and `table_name = my_new_table`:

```anylog
<run msg client where
	broker = 192.168.0.138 and port = 1884 and
	master_node = 192.168.0.138:32048 and
	topic = (
		name = "data/#" and
		table = my_new_table
		dbms = mydb and
		auto_uns = true
	)>
```

Data will be written to `dbms=mydb` and `table_name = my_new_table` (table overwrites prefix):

```anylog
<run msg client where
	broker = 192.168.0.138 and port = 1884 and
	master_node = 192.168.0.138:32048 and
	topic = (
		name = "data/#" and
		table = my_new_table and
		table_prefix = my_prefix and
		dbms = mydb and
		auto_uns = true
	)>
```

### QoS

| Level | Meaning |
|---|---|
| `0` | No delivery guarantee. The recipient does not acknowledge receipt. Default. |
| `1` | Delivered at least once. Duplicate messages may arrive. |
| `2` | Delivered exactly once. Highest guarantee. |

## Mapping JSON Payloads

When `auto_uns = false` or omitted, define the table and each column explicitly:

```anylog
<run msg client where broker = local and topic = (
    name = mqtt-test and
    dbms = my_dbms and
    table = rand_data and
    column.timestamp.timestamp = now and
    column.value.float = "bring [readings][][value]"
)>
```

`bring` extracts values from JSON payloads. Two equivalent column forms are supported:

```anylog
column.value.float = "bring [readings][][value]"
column.value = (value = "bring [readings][][value]" and type = "bring [readings][][valueType]")
```

Supported data types include `str`, `int`, `float`, `timestamp`, and `bool`.

If a `bring` expression is allowed to be missing, set `optional = true`:

```anylog
column.info = (type = str and value = "bring [info]" and optional = true)
```

## Auto UNS Policies

Set `auto_uns = true` when AnyLog should infer schema and generate UNS policies from matching MQTT topics.

```anylog
<run msg client where
    broker = 192.168.1.88 and port = 1883 and
    master_node = 192.168.1.60:32048 and
    topic = (
        name = "Plant/#" and
        dbms = new_company and
        auto_uns = true
    )>
```

Auto UNS mode behavior:

* JSON object attributes become columns.
* The initial table schema controls later inserts. If a later message includes a new field that is not in the
table, the existing columns can still insert while the new field is ignored.
* UNS policies are generated from matched topics. If the topic configuration is too broad or the table naming mode
is not what was intended, policies can be created for topic paths that do not successfully insert data.
* Run the UNS streamer so generated UNS metadata is written regularly.

```anylog
run uns streamer
run uns streamer where frequency = 3
```

### Rules for table names and policies

* `table_per_value` and `generated_tables` require `auto_uns = true`.
* **Limitation:** `table_per_value` and `generated_tables` split a message into several tables only with a mapping policy (`policy = ...`). Without a policy, the whole row is written to the topic `table` and no split happens.
* When the policy names a table (`"table": "<name>"`), that table is used and a `table` set on the topic is ignored. To use the topic `table`, the policy `table` must be `""`.
* A generated table name uses the topic `table` as its base when one is set. Otherwise it starts with the topic `table_prefix`, or with the topic leaf when there is no prefix (see [Table names for `table_per_value` and `generated_tables`](#table-names-for-table_per_value-and-generated_tables)).

The examples in this section use the policy `weather-full`. Its `table` is empty, so the topic sets the table. Register it as shown in [Registering a Mapping Policy](#registering-a-mapping-policy).

```json
{
  "mapping": {
    "id": "weather-full",
    "dbms": "env_sensor",
    "table": "",
    "readings": "",
    "schema": {
      "timestamp": {"type": "timestamp", "default": "now()", "bring": "[ts]"},
      "station_id": {"type": "string", "default": null, "bring": "[station_id]"},
      "location": {"type": "string", "default": null, "bring": "[location]"},
      "source": {"type": "string", "default": null, "bring": "[source]"},
      "temperature": {"type": "float", "default": null, "bring": "[temperature]"},
      "temperature_unit": {"type": "string", "default": null, "bring": "[temperature_unit]"},
      "humidity": {"type": "float", "default": null, "bring": "[humidity]"},
      "humidity_unit": {"type": "string", "default": null, "bring": "[humidity_unit]"},
      "pressure": {"type": "float", "default": null, "bring": "[pressure]"},
      "pressure_unit": {"type": "string", "default": null, "bring": "[pressure_unit]"},
      "wind_speed": {"type": "float", "default": null, "bring": "[wind_speed]"},
      "wind_speed_unit": {"type": "string", "default": null, "bring": "[wind_speed_unit]"},
      "wind_direction": {"type": "float", "default": null, "bring": "[wind_direction]"},
      "wind_direction_unit": {"type": "string", "default": null, "bring": "[wind_direction_unit]"},
      "rain": {"type": "float", "default": null, "bring": "[rain]"},
      "rain_unit": {"type": "string", "default": null, "bring": "[rain_unit]"}
    }
  }
}
```

### One table per key (`table_per_value`)

Use `table_per_value = true` when a topic carries all the data and you want to split it into different tables. It creates one table for each key in the message. Each table holds that key and `timestamp`, and its UNS leaf is named after the key. Keys that are not measurements are included too, so `station_id` and `location` also get tables.

`table_per_value` is usually not required if you register each measurement to a different topic.

```anylog
<run msg client where
    broker = local and
    master_node = !ledger_conn and
    log = false and
    topic = (
        name = "ws/WS-841/weather" and
        policy = weather-full and
        auto_uns = true and
        dbms = env_sensor and
        table_per_value = true
    )>
```

Publish to `ws/WS-841/weather`:

```json
{"station_id": "WS-841", "location": "Fresno, CA", "temperature": 68.0, "temperature_unit": "F", "humidity": 45.0, "humidity_unit": "%", "pressure": 1009.0, "wind_speed": 5.5, "wind_speed_unit": "mph"}
```

This creates nine tables, one per key.

**Tables:**

* `weather_station_id_1`
* `weather_location_1`
* `weather_temperature_61`
* `weather_temperature_unit_1`
* `weather_humidity_25`
* `weather_humidity_unit_1`
* `weather_pressure_23`
* `weather_wind_speed_9`
* `weather_wind_speed_unit_2`

**Columns:**

* `weather_station_id_1`: `station_id`
* `weather_location_1`: `location`
* `weather_temperature_61`: `temperature`
* `weather_temperature_unit_1`: `temperature_unit`
* `weather_humidity_25`: `humidity`
* `weather_humidity_unit_1`: `humidity_unit`
* `weather_pressure_23`: `pressure`
* `weather_wind_speed_9`: `wind_speed`
* `weather_wind_speed_unit_2`: `wind_speed_unit`

Each table also has `timestamp`, `row_id`, `insert_timestamp`, `tsd_name`, and `tsd_id`. The counter at the end of each table name is assigned by AnyLog and differs between runs.

**UNS tree:**

```text
ws
└── ws_841
    └── weather
        ├── station_id
        ├── location
        ├── temperature
        ├── temperature_unit
        ├── humidity
        ├── humidity_unit
        ├── pressure
        ├── wind_speed
        └── wind_speed_unit
```

**Two UNS object examples** (`ws/ws_841/weather/temperature` and `ws/ws_841/weather/humidity`):

```json
{
  "uns": {
    "name": "temperature",
    "namespace": "ws/ws_841/weather/temperature",
    "parent": "b61e3d0a9f42c875e0d3a1b8c6f2e904",
    "object_id": "6f0a3c9e1d5b72a8e4c0f1d9b3a6e582",
    "id": "d9e2b71f4a0c83e5b6d1f0a7c2e94b38",
    "date": "2026-11-30T11:46:12.407315Z",
    "ledger": "global"
  },
  "object": {
    "name": "temperature",
    "description": "object for MQTT ws/ws_841/weather/temperature",
    "dbms": "env_sensor",
    "table": "weather_temperature_61",
    "column": "temperature",
    "id": "6f0a3c9e1d5b72a8e4c0f1d9b3a6e582",
    "date": "2026-11-30T11:46:12.391628Z",
    "ledger": "global"
  }
}
```

```json
{
  "uns": {
    "name": "humidity",
    "namespace": "ws/ws_841/weather/humidity",
    "parent": "b61e3d0a9f42c875e0d3a1b8c6f2e904",
    "object_id": "2e8c5a0f7d1b93e6c4a0d8f2b5e7c106",
    "id": "a4f6d0c2e9b15873f0d6a2c8e1b4f759",
    "date": "2026-11-30T11:46:12.426870Z",
    "ledger": "global"
  },
  "object": {
    "name": "humidity",
    "description": "object for MQTT ws/ws_841/weather/humidity",
    "dbms": "env_sensor",
    "table": "weather_humidity_25",
    "column": "humidity",
    "id": "2e8c5a0f7d1b93e6c4a0d8f2b5e7c106",
    "date": "2026-11-30T11:46:12.412094Z",
    "ledger": "global"
  }
}
```

### Group keys into shared tables (`generated_tables`)

`generated_tables` lists groups of keys. Each group is one table, and the first key in a group names the table and its UNS leaf. Every key in a group is stored in that table and does not get a table or leaf of its own. A key that is in no group gets its own table, so `table_per_value = true` without `generated_tables` gives one table per key.

```anylog
<run msg client where
    broker = local and
    master_node = !ledger_conn and
    log = false and
    topic = (
        name = "ws/WS-852/weather" and
        policy = weather-full and
        auto_uns = true and
        dbms = env_sensor and
        table_per_value = true and
        generated_tables = (
            temperature + temperature_unit + station_id + location,
            humidity + humidity_unit + station_id + location,
            pressure + station_id + location,
            wind_speed + wind_speed_unit + station_id + location
        )
    )>
```

Publish to `ws/WS-852/weather`:

```json
{"station_id": "WS-852", "location": "Fresno, CA", "temperature": 68.0, "temperature_unit": "F", "humidity": 45.0, "humidity_unit": "%", "pressure": 1009.0, "wind_speed": 5.5, "wind_speed_unit": "mph"}
```

This creates four tables, one per group:

**Tables:**

* `weather_group_temperature_1`
* `weather_group_humidity_1`
* `weather_group_pressure_1`
* `weather_group_wind_speed_1`

**Columns:**

* `weather_group_temperature_1`: `timestamp`, `temperature`, `temperature_unit`, `station_id`, `location`
* `weather_group_humidity_1`: `timestamp`, `humidity`, `humidity_unit`, `station_id`, `location`
* `weather_group_pressure_1`: `timestamp`, `pressure`, `station_id`, `location`
* `weather_group_wind_speed_1`: `timestamp`, `wind_speed`, `wind_speed_unit`, `station_id`, `location`

**UNS tree:**

```text
ws
└── ws_852
    └── weather
        ├── temperature
        ├── humidity
        ├── pressure
        └── wind_speed
```

`station_id`, `location`, and the unit keys do not get a UNS leaf of their own. Every key in a group is stored in that table. The first item in each group is the table.

**Two UNS object examples** (`ws/ws_852/weather/temperature` and `ws/ws_852/weather/humidity`):

```json
{
  "uns": {
    "name": "temperature",
    "namespace": "ws/ws_852/weather/temperature",
    "parent": "9d4a0e6c71b3f25e8a0c4d7b1e6f3a92",
    "object_id": "3b8e5a1d9f07c24e6d0b2a8f5c9e1d74",
    "id": "e72c0f4a8b1d69e35a0f7c2d4b8e6a19",
    "date": "2026-11-30T11:31:45.614208Z",
    "ledger": "global"
  },
  "object": {
    "name": "temperature",
    "description": "object for MQTT ws/ws_852/weather/temperature",
    "dbms": "env_sensor",
    "table": "weather_group_temperature_1",
    "column": "temperature",
    "id": "3b8e5a1d9f07c24e6d0b2a8f5c9e1d74",
    "date": "2026-11-30T11:31:45.598733Z",
    "ledger": "global"
  }
}
```

```json
{
  "uns": {
    "name": "humidity",
    "namespace": "ws/ws_852/weather/humidity",
    "parent": "9d4a0e6c71b3f25e8a0c4d7b1e6f3a92",
    "object_id": "c05f9d2b7e18a436d1e4b0c9a7f3d285",
    "id": "7a1d8e3c5f0b92d64e8a1c7f0b3d5e21",
    "date": "2026-11-30T11:31:45.631576Z",
    "ledger": "global"
  },
  "object": {
    "name": "humidity",
    "description": "object for MQTT ws/ws_852/weather/humidity",
    "dbms": "env_sensor",
    "table": "weather_group_humidity_1",
    "column": "humidity",
    "id": "c05f9d2b7e18a436d1e4b0c9a7f3d285",
    "date": "2026-11-30T11:31:45.620397Z",
    "ledger": "global"
  }
}
```

### Table names for `table_per_value` and `generated_tables`

The table name depends on whether the topic sets `table` and whether `generated_tables` is used:

| Topic settings | Table name | Example |
| --- | --- | --- |
| `table_per_value`, no `table`, no `table_prefix` | `{topic leaf}_{key}_{counter}` | `weather_temperature_61` |
| `table_per_value`, no `table`, `table_prefix = my_prefix` | `{table_prefix}_{key}_{counter}` | `my_prefix_temperature_61` |
| `table_per_value`, `table = my_table` | `{table}_{key}` | `my_table_temperature` |
| `generated_tables`, no `table`, no `table_prefix` | `{topic leaf}_group_{first key}_1` | `weather_group_temperature_1` |
| `generated_tables`, no `table`, `table_prefix = my_prefix` | `{table_prefix}_group_{first key}_1` | `my_prefix_group_temperature_1` |
| `generated_tables`, `table = my_table` | `{table}_group_{first key}` | `my_table_group_temperature` |

The topic leaf is the last segment of the topic. For `ws/WS-841/weather` it is `weather`.

For `{table}_group_{first key}`, each group gets one table named after its first key. A group name without `table` ends in `_1` and has no counter. So every station on the same topic leaf writes to the same group tables, and its rows are told apart by `station_id`. The per-key names have a counter, so each station gets its own tables.

Example with `table = my_table` and `table_per_value = true`, no `generated_tables`: the nine tables from the first example are named `my_table_station_id`, `my_table_location`, `my_table_temperature`, and so on, one per key.

**Note:**

* `group_by_attributes` on the topic is copied to every leaf only with a fixed table name (`table = my_table`), so each table's UNS object gets the same `where`.
* Without a fixed table name, the UNS objects have no `where`.
### Create UNS objects for chosen leaves (`uns_objects`)

In case of a single topic that allows the creation of different UNS leaves, `uns_objects = (humidity, pressure)` lists the leaves to create under the topic. Only the listed names become UNS objects, even when the message has other keys. Each object uses the topic table. Its `where` comes from `group_by_attributes` in the topic, here `[station_id]`. Unit keys stay as columns in the row.

```anylog
<run msg client where
    broker = local and
    master_node = !ledger_conn and
    log = false and
    topic = (
        name = "ws/WS-001/weather" and
        policy = weather-full and
        auto_uns = true and
        dbms = env_sensor and
        table = mqtt_weather_stations and
        uns_objects = (humidity, pressure) and
        group_by_attributes = [station_id]
    )>
```

Publish to `ws/WS-001/weather`:

```json
{"station_id": "WS-001", "location": "Sacramento, CA", "lat": 38.5816, "lon": -121.4944, "temp_f": 71.2, "temp_swing": 9.5, "humidity": 52.0, "humidity_unit": "%", "pressure": 1013.4, "pressure_unit": "hPa"}
```

`lat`, `lon`, `temp_f`, and `temp_swing` are not in the schema, so they are not stored.

**Tables:**

* `mqtt_weather_stations` (used by both leaves)

**Columns:**

* `humidity`
* `pressure`
* `humidity_unit`
* `pressure_unit`
* `location`
* `station_id`
* `timestamp`
* `row_id`
* `insert_timestamp`
* `tsd_name`
* `tsd_id`

**UNS tree:**

```text
ws
└── ws_001
    └── weather
        ├── humidity
        └── pressure
```

The parent objects have no table. Each leaf's `column` is its name because `humidity` and `pressure` are columns in the schema. Both leaves share the table `mqtt_weather_stations` and use different columns. The UNS tree is similar to publishing to multiple topics, each with a different payload.

**Two UNS object examples** (`ws/ws_001/weather/humidity` and `ws/ws_001/weather/pressure`):

```json
{
  "uns": {
    "name": "humidity",
    "namespace": "ws/ws_001/weather/humidity",
    "parent": "4c9a7e21d05b83f6a1e27c0d9b5f8a34",
    "object_id": "e1b7d03c9a58f46d2c0e8b71a3f95d60",
    "id": "a27f9c4e10d6b3852f0ea7c19d4b6e83",
    "date": "2026-11-30T11:20:14.906312Z",
    "ledger": "global"
  },
  "object": {
    "name": "humidity",
    "description": "object for MQTT ws/ws_001/weather/humidity",
    "dbms": "env_sensor",
    "table": "mqtt_weather_stations",
    "column": "humidity",
    "where": "station_id = 'WS-001'",
    "id": "e1b7d03c9a58f46d2c0e8b71a3f95d60",
    "date": "2026-11-30T11:20:14.889541Z",
    "ledger": "global"
  }
}
```

```json
{
  "uns": {
    "name": "pressure",
    "namespace": "ws/ws_001/weather/pressure",
    "parent": "4c9a7e21d05b83f6a1e27c0d9b5f8a34",
    "object_id": "0f6c2a94e7b1d58c3a9e06f2d4b78c1e",
    "id": "d58b1e7f3a0c94e62b7d1f0a85c3e926",
    "date": "2026-11-30T11:20:14.931875Z",
    "ledger": "global"
  },
  "object": {
    "name": "pressure",
    "description": "object for MQTT ws/ws_001/weather/pressure",
    "dbms": "env_sensor",
    "table": "mqtt_weather_stations",
    "column": "pressure",
    "where": "station_id = 'WS-001'",
    "id": "0f6c2a94e7b1d58c3a9e06f2d4b78c1e",
    "date": "2026-11-30T11:20:14.915204Z",
    "ledger": "global"
  }
}
```

### Set a column on each leaf (`uns_column`)

`uns_column = value` stores `column = value` on each leaf object.

Example: the row has a generic column `value`, so each leaf stores `column = value`. This example sets `group_by_attributes = [station_id, unit]` in the topic, so each leaf's `where` includes `unit`.

```anylog
<run msg client where
    broker = local and
    master_node = !ledger_conn and
    log = false and
    topic = (
        name = "ws/WS-001/#" and
        policy = [policy id] and
        auto_uns = true and
        dbms = env_sensor and
        uns_column = value and
        group_by_attributes = [station_id, unit]
    )>
```

Publish one message to each of `ws/WS-001/temperature`, `humidity`, and `pressure`. The temperature message is:

```json
{"station_id": "WS-001", "location": "Fresno, CA", "ts": "2026-11-20T14:41:00Z", "value": 61.1, "unit": "degF", "source": "forecast"}
```

The humidity and pressure messages use the same keys with their own `value` and `unit`. The values are 40.1 `pct` and 1011.1 `hPa`.

The resulting UNS objects, when the policy names the table `test_mqtt_stations` (so a `table` set on the topic would be ignored):

**Tables:**

* `test_mqtt_stations`

**Columns:**

* `value` (on each leaf)

**UNS tree:**

```text
ws
└── ws_001
    ├── temperature
    ├── humidity
    └── pressure
```

The parent objects have no table.

**Three UNS object examples** (`ws/ws_001/temperature`, `humidity`, and `pressure`):

```json
{
  "uns": {
    "name": "temperature",
    "namespace": "ws/ws_001/temperature",
    "parent": "7b3e0d9a52c1f84e6a09d3b7c2f15e48",
    "object_id": "f4a81c27d0e95b36a2c7810e9d3f6a54",
    "id": "2c9d6e0b8f15a347d1e0c92b6a7f8d31",
    "date": "2026-11-30T11:24:02.518447Z",
    "ledger": "global"
  },
  "object": {
    "name": "temperature",
    "description": "object for MQTT ws/ws_001/temperature",
    "dbms": "env_sensor",
    "table": "test_mqtt_stations",
    "column": "value",
    "where": "station_id = 'WS-001' and unit = 'degF'",
    "id": "f4a81c27d0e95b36a2c7810e9d3f6a54",
    "date": "2026-11-30T11:24:02.501936Z",
    "ledger": "global"
  }
}
```

```json
{
  "uns": {
    "name": "humidity",
    "namespace": "ws/ws_001/humidity",
    "parent": "7b3e0d9a52c1f84e6a09d3b7c2f15e48",
    "object_id": "a06d5f3e82b7c19d4e0a6f7b3c85d2e1",
    "id": "e83b0c7a1d94f25e6b8c0a3d7f1e9b46",
    "date": "2026-11-30T11:24:02.533290Z",
    "ledger": "global"
  },
  "object": {
    "name": "humidity",
    "description": "object for MQTT ws/ws_001/humidity",
    "dbms": "env_sensor",
    "table": "test_mqtt_stations",
    "column": "value",
    "where": "station_id = 'WS-001' and unit = 'pct'",
    "id": "a06d5f3e82b7c19d4e0a6f7b3c85d2e1",
    "date": "2026-11-30T11:24:02.520815Z",
    "ledger": "global"
  }
}
```

```json
{
  "uns": {
    "name": "pressure",
    "namespace": "ws/ws_001/pressure",
    "parent": "7b3e0d9a52c1f84e6a09d3b7c2f15e48",
    "object_id": "5e2f9a0d36c4b81e7a3d5f9c0b2e6a17",
    "id": "c1d7a4e09f6b32d58a0e1c7f4b9d3e62",
    "date": "2026-11-30T11:24:02.547612Z",
    "ledger": "global"
  },
  "object": {
    "name": "pressure",
    "description": "object for MQTT ws/ws_001/pressure",
    "dbms": "env_sensor",
    "table": "test_mqtt_stations",
    "column": "value",
    "where": "station_id = 'WS-001' and unit = 'hPa'",
    "id": "5e2f9a0d36c4b81e7a3d5f9c0b2e6a17",
    "date": "2026-11-30T11:24:02.536104Z",
    "ledger": "global"
  }
}
```

### Without a policy or topic mapping

The one topic per measurement setup also works without a policy and without a mapping. `group_by_attributes` in the topic makes each leaf's `where` use `station_id` and `unit`:

```anylog
<run msg client where
    broker = 192.168.1.62 and
    port = 32050 and
    master_node = 192.168.1.62:32148 and
    topic = (
        name = ws/WS-002/# and
        dbms = env_sensor and
        table = test_mqtt_stations and
        auto_uns = true and
        group_by_attributes = [station_id, unit]
    )>
```

We assume every measurement uses the same payload, with different values (`value`, `unit`).

The table has the columns from the topic payload, plus the system columns:

**Columns:**

* `ts`
* `station_id`
* `location`
* `value`
* `unit`
* `source`
* `row_id`
* `insert_timestamp`
* `tsd_name`
* `tsd_id`

## Registering a Mapping Policy

Instead of repeating inline mapping in every `run msg client` command, register a mapping policy on the blockchain
and reference it by name.

```anylog
policy_id = telegraf-mapping

<new_policy = {"mapping": {
    "id": !policy_id,
    "dbms": "bring [dbms]",
    "table": "bring [sensor]",
    "readings": "",
    "schema": {
        "topic": {"type": "string", "store_topic": true},
        "id": {"type": "string", "store_topic": true, "apply": "md5"},
        "timestamp": {
            "type": "timestamp",
            "default": "now()",
            "bring": "[timestamp]"
        },
        "value": {
          "type": "float",
          "default": null,
          "bring": "[value]"
        }
    }
}}>

blockchain insert where policy = !new_policy and local = true and master = !ledger_conn

run msg client where broker = local and log = false and topic = (name = my-topic and policy = !new_policy)
```

`store_topic = true` copies the received message's full MQTT topic into the mapped column, rather than the subscription filter. Here `topic` stores it unchanged; `id` stores its MD5 hash. Messages on the same topic therefore have the same `id`; it is not a unique message ID or a security credential. These fields replace payload fields with the same names.

### Group UNS objects by site and topic

This example stores weather readings from multiple topics in one table. `site` comes from the payload; `topic` and `id` come from the received MQTT topic. The mapping's `group_by_attributes` uses `site` and the topic hash in each UNS object's `where` clause.

```anylog
<new_policy = {"mapping": {
    "id": "weather-by-topic",
    "dbms": "env_sensor",
    "table": "weather_readings",
    "readings": "",
    "group_by_attributes": ["site", "id"],
    "schema": {
        "site": {"type": "string", "bring": "[site]"},
        "topic": {"type": "string", "store_topic": true},
        "id": {"type": "string", "store_topic": true, "apply": "md5"},
        "value": {"type": "float", "bring": "[value]"}
    }
}}>

blockchain insert where policy = !new_policy and local = true and master = !ledger_conn

<run msg client where
    broker = local and
    master_node = !ledger_conn and
    topic = (
        name = "weather/#" and
        policy = weather-by-topic and
        auto_uns = true
    )
>
```

For a message published to `weather/plant1/temperature`:

```json
{"site": "plant1", "value": 22.5}
```

The UNS object for that topic has:

```text
where = site = 'plant1' and id = '126296fa2661bbc8871fa10aba0f757a'
```

Alternatively, use the readable topic instead of its hash:

```json
"group_by_attributes": ["site", "topic"]
```

The same message then produces:

```text
where = site = 'plant1' and topic = 'weather/plant1/temperature'
```

The `where` is set when the UNS object is created, so the site value should remain consistent for messages on that topic.

## Publishing MQTT Data

From AnyLog:

```anylog
mqtt publish where broker = [url] and port = [port] and user = [user] and password = [password] and topic = [topic] and qos = [value] and message = [message]
```

When publishing from the same node that runs the broker:

```anylog
mqtt publish where broker = local and topic = [topic] and qos = [value] and message = [message]
```

From Mosquitto:

```shell
mosquitto_pub \
  -p 1883 \
  -h 127.0.0.1 \
  -t A/data \
  -m '{"Broker":"A","value":42.7}'
```

For structured payloads in the AnyLog CLI, define JSON first and publish the variable:

```anylog
<message = {"value":210,
            "ts":1607959427550,
            "protocol":"modbus",
            "measurement":"temp02",
            "metadata":{
                    "company":"Anylog",
                    "machine_name":"cutter 23",
                    "serial_number":"1234567890"}}>

json !message test

mqtt publish where broker = local and topic = test and message = !message
```

## MQTT over TLS and mTLS

For certificate-based MQTT security:

1. Create a CA for self-signed TLS certificates.
2. Create and sign a server certificate request.
3. Start the broker with TLS enabled.

Example using existing certificate files under `!pem_dir` (for example files provided by an outside organization; use distinct names such as an `ext_` prefix):

```anylog
<run message broker where external_ip = [ip] and external_port = 8883 and threads = 6
  and enable_tls = true
  and tls_cert = !pem_dir/ext_server_tls.crt
  and tls_key = !pem_dir/ext_server_tls.key
  and users_ca = !pem_dir/ext_MQTT_CA_users.crt
  and allowed_users = (user1, user2)
>
```

`allowed_users` is optional. When set, the listed names are the CN values in client certificates permitted to
connect. `users_ca` is the CA that issued the client certificates.

When you generate the listener certificate in AnyLog (for example `output_name = "server-mqtt-op1"`), use those
written file names instead — for example `!pem_dir/server-mqtt-op1.crt` and `!pem_dir/server-mqtt-op1.key`.

Publish from a TLS-capable MQTT client such as `mosquitto_pub`:

```shell
mosquitto_pub \
  --cafile ./data/pem/CA.crt \
  --cert ./data/pem/user1.crt \
  --key ./data/pem/user1.key \
  -h 192.168.0.138 \
  -p 8883 \
  -t broker/data \
  -m '{"Broker":"A","value":50.7}'
```

For the full mTLS walkthrough (CA creation, `id sign certificate request`, user certs, MQTT Explorer, external
org certs, and optional CA on the blockchain), see [Broker Setup TLS Example](./05-3%20Broker%20Setup%20TLS%20Example.md).

## MQTT over WebSocket (WS/WSS)

AnyLog can connect to an **external** MQTT broker as a client using MQTT over WebSocket (`transport = websockets`).
This is useful when firewalls allow outbound HTTPS-style traffic (often port `443`) but block classic MQTT TCP ports.
Topic mapping (`topic = (...)`) is unchanged from TCP MQTT.

> **Note:** This is outbound client WS/WSS to a third-party broker. It is not AnyLog's built-in `run message broker` listening as a WebSocket server.

### Connection options for WS / WSS

| Mode | Typical settings |
|---|---|
| WS (plain WebSocket) | `transport = websockets`, port such as `8083`, no `tls` |
| WSS (WebSocket + TLS) | `transport = websockets`, `tls = true`, port such as `8084` or `443` |
| Self Signed Certificates (ie Lab) | Add `tls_insecure = true` (EMQX default cert on `8084`) |
| Production WSS with a real CA | `tls = true` only — omit `tls_insecure` |

`ws_path` defaults to `/mqtt` and can be omitted when the broker uses that path.

The same `transport` / `tls` / `tls_insecure` / `ws_path` options apply to `**mqtt publish**`.

### Subscribe — WS

```anylog
<run msg client where broker = 127.0.0.1 and
   port = 8083 and transport = websockets and
   topic = (name = anylog/ws and dbms = env_sensor and table = mqtt_ws and
                 column.timestamp.timestamp = "bring [ts]" and
                 column.value.int = "bring [value]")
>
```

### Subscribe — WSS (WebSocket Secure)

```anylog
<run msg client where broker = 127.0.0.1 and
   port = 8084 and transport = websockets and
   tls = true and
   tls_insecure = true and
   topic = (name = anylog/ws and dbms = env_sensor and table = mqtt_ws and
                 column.timestamp.timestamp = "bring [ts]" and
                 column.value.int = "bring [value]")
>
```

### Publish via WS / WSS

```anylog
<mqtt publish where broker = 127.0.0.1 and
   port = 8083 and
   transport = websockets and
   topic = anylog/ws and message = '{"ts":"2026-09-09T10:30:00Z","value":1}'
>
```

```anylog
<mqtt publish where broker = 127.0.0.1 and
  port = 8084 and
  transport = websockets and
  tls = true and
  tls_insecure = true and
  topic = anylog/ws and message = '{"ts":"2026-09-09T10:30:00Z","value":2}'
>
```

### Lab setup (EMQX)

Run an EMQX broker with MQTT TCP, WS, and WSS listeners:

```shell
docker run -d --name emqx \
  -p 1883:1883 -p 8083:8083 -p 8084:8084 -p 8883:8883 -p 18083:18083 \
  emqx/emqx:5.6.1
```

| Port | Listener |
|---|---|
| `1883` | MQTT TCP |
| `8083` | MQTT over WebSocket (`ws`) |
| `8084` | MQTT over WebSocket Secure (`wss`) |
| `18083` | EMQX Dashboard |

Check listeners:

```shell
docker exec emqx emqx ctl listeners
```

Example output (abbreviated):

```text
tcp:default
  listen_on       : 0.0.0.0:1883
  running         : true
ws:default
  listen_on       : 0.0.0.0:8083
  running         : true
wss:default
  listen_on       : 0.0.0.0:8084
  running         : true
  current_conn    : 1
```

`ws` means WebSocket; `wss` means WebSocket Secure. EMQX does not always print the full word `websocket` in the Clients table — use **Listeners** or `emqx ctl listeners`, or capture `Upgrade: websocket` on the wire.

#### GUI access

* URL: [http://127.0.0.1:18083/](http://127.0.0.1:18083/)
* User: `admin`
* Password: `public`

In the dashboard: **Management → Listeners** for `ws:default` / `wss:default`, and **Clients** for connected client IDs (open a client for listener detail).

## Debugging and Validation

```anylog
set mqtt debug on
set mqtt debug off
get msg clients
get msg client where id = [n]
get streaming
get tables where dbms = *
get columns where dbms = mydb and table = data
get local broker
```

Useful client settings:

* `log = true` shows MQTT client processing callbacks for external brokers.
* `persist = true` writes incoming messages to files instead of processing them.
* `log_error = true` writes failed messages to the error directory.
* Subscribing to `#` captures all topics; matched subscriptions are processed and unmatched topics are flushed to
log files.

Terminate clients:

```anylog
exit msg client [ID|all]
```

Note you can find the ID of a message client using the `get msg clients` AnyLog CLI command.

## Example Use Cases

The following examples assume two operators subscribe to two MQTT broker ports on the same host. Run each
`run msg client` command on the operator that should ingest from that broker port.

### Case 1: two operators, default generated table names

Operator subscribed to broker port `1883`:

```anylog
<run msg client where
    broker = 192.168.0.138 and port = 1883 and
    master_node = 192.168.0.138:32048 and
    log = true and
    topic = (
        name = "A/#" and
        dbms = mydb and
        auto_uns = true
    )>
```

Operator subscribed to broker port `1884`:

```anylog
<run msg client where
    broker = 192.168.0.138 and port = 1884 and
    master_node = 192.168.0.138:32048 and
    topic = (
        name = "A/#" and
        dbms = mydb and
        auto_uns = true
    )>
```

Publish one message to each broker:

```shell
mosquitto_pub \
  -p 1883 \
  -h 127.0.0.1 \
  -t A/data \
  -m '{"Broker":"A","value":42.7}'

mosquitto_pub \
  -p 1884 \
  -h 127.0.0.1 \
  -t A/data \
  -m '{"Broker":"B","value":45.7}'
```

Both messages insert into `mydb.data`, which can be verified with AnyLog CLI command:

```anylog
AL operator2 > get data nodes
Company    DBMS Table       Cluster ID                       Cluster Status Node Name Member ID External IP/Port    Local IP/Port Main Node Status
----------|----|-----------|--------------------------------|--------------|---------|---------|-------------------|-------------|----|-----------|
AnyLog Co.|mydb|data       |fed71895ee0161ffe92bb79f7e85791c|active        |operator1|       68|192.168.0.138:32148|             | +  |active     |
          |    |           |6ca7df77cc8f4777cfd427dff870af5f|active        |operator2|      212|192.168.0.138:32248|             | +  |active     |
```

This data hosted by two AnyLog operators on two physical machines or sites can then be queried:

```anylog
AL operator2 > run client () sql mydb format=table and extend=(+ip, +node_name, @table_name) "select broker, value from data"
ip            node_name table_name broker value
------------- --------- ---------- ------ -----
192.168.0.138 operator2 data       B       45.7
ip            node_name table_name broker value
------------- --------- ---------- ------ -----
192.168.0.138 operator1 data       A       42.7
{"Statistics":[{"Count": 2,
                "Time":"00:00:00",
                "Nodes": 2}]}
```

Unintended configuration:

```shell
mosquitto_pub \
  -p 1883 \
  -h 127.0.0.1 \
  -t A/B/data \
  -m '{"Broker":"A","value":42.7}'
```

This can create new UNS policies for `A/B/data`, but the data may fail to insert and leave those UNS policies
orphaned. If nested topic paths should be stored separately, configure the client with `table_name_as_topic = true`
before publishing. If nested paths should not be accepted, publish only to the intended topic shape, such as
`A/data`.

### Case 2: two operators with `table_prefix`

```anylog
<run msg client where
    broker = 192.168.0.138 and port = 1883 and
    master_node = 192.168.0.138:32048 and
    topic = (
        name = "B/#" and
        dbms = mydb and
        auto_uns = true and
        table_prefix = PRE1
    )>

<run msg client where
    broker = 192.168.0.138 and port = 1884 and
    master_node = 192.168.0.138:32048 and
    topic = (
        name = "B/#" and
        dbms = mydb and
        auto_uns = true and
        table_prefix = PRE1
    )>
```

Publish to both brokers:

```shell
mosquitto_pub \
  -p 1883 \
  -h 127.0.0.1 \
  -t B/data \
  -m '{"Broker":"A","value":42.7}'

mosquitto_pub \
  -p 1884 \
  -h 127.0.0.1 \
  -t B/data \
  -m '{"Broker":"B","value":45.7}'
```

Both messages insert into `mydb.pre1_data`. `PRE1` is normalized to lowercase.

This message also inserts into the same `pre1_data` table, because the last topic segment is still `data`:

```shell
mosquitto_pub \
  -p 1883 \
  -h 127.0.0.1 \
  -t B/A/data \
  -m '{"Broker":"A","value":42.7}'
```

Unintended configuration: if `B/data` and `B/A/data` should be separate tables, use `table_name_as_topic = true`
instead of `table_prefix`.

Schema change behavior:

```shell
mosquitto_pub \
  -p 1883 \
  -h 127.0.0.1 \
  -t B/A/data \
  -m '{"Broker":"A","value":42.7, "temp": 12.2}'
```

The new `temp` value is not inserted if the existing `pre1_data` table schema does not include that column. The
existing columns still insert. To ingest the new field, update the table/schema before publishing, or publish the
new schema to a new topic/table.

### Case 3: two operators with `table_name_as_topic`

```anylog
<run msg client where
    broker = 192.168.0.138 and port = 1883 and
    master_node = 192.168.0.138:32048 and
    topic = (
        name = "C/#" and
        dbms = mydb and
        auto_uns = true and
        table_name_as_topic = true
    )>

<run msg client where
    broker = 192.168.0.138 and port = 1884 and
    master_node = 192.168.0.138:32048 and
    topic = (
        name = "C/#" and
        dbms = mydb and
        auto_uns = true and
        table_name_as_topic = true
    )>
```

Publish to `C/data`:

```shell
mosquitto_pub \
  -p 1883 \
  -h 127.0.0.1 \
  -t C/data \
  -m '{"Broker":"A","value":42.7}'

mosquitto_pub \
  -p 1884 \
  -h 127.0.0.1 \
  -t C/data \
  -m '{"Broker":"B","value":45.7}'
```

Both messages insert into `mydb.c_data`.

Publish to a nested topic:

```shell
mosquitto_pub \
  -p 1883 \
  -h 127.0.0.1 \
  -t C/A/data \
  -m '{"Broker":"A","value":42.7}'
```

This inserts into `mydb.c_a_data`, because the full topic path becomes the table name.

Schema change behavior:

```shell
mosquitto_pub \
  -p 1883 \
  -h 127.0.0.1 \
  -t C/data \
  -m '{"Broker":"A","value":50.7, "temp": 12.2}'
```

If `c_data` was already created without `temp`, the new `temp` column is not inserted; existing columns still
insert. Update the schema first, or route schema variants to separate tables.

Case-sensitive topic matching:

```shell
mosquitto_pub \
  -p 1883 \
  -h 127.0.0.1 \
  -t c/data \
  -m '{"Broker":"A","value":50.7, "temp": 12.2}'
```

This does not match `name = "C/#"` because MQTT topics are case-sensitive. Publish to `C/data`, or configure an
additional subscription for `c/#` if lowercase publishers are expected.

### Case 4: AnyLog as the broker

Start AnyLog's MQTT broker:

```anylog
<run message broker where
    external_ip = 192.168.0.138 and external_port = 2001 and
    internal_ip = 192.168.0.138 and internal_port = 2001 and
    bind = true and threads = 3>
```

Subscribe a message client to that broker:

```anylog
<run msg client where
    broker = 192.168.0.138 and port = 2001 and
    master_node = 192.168.0.138:32048 and
    topic = (
        name = "broker/#" and
        dbms = mydb and
        auto_uns = true and
        table_name_as_topic = true
    )>
```

Publish directly into AnyLog:

```shell
mosquitto_pub \
  -p 2001 \
  -h 192.168.0.138 \
  -t broker/data \
  -m '{"Broker":"A","value":50.7, "temp": 12.2}'
```

The message inserts into `mydb.broker_data`, with no external MQTT broker hop.

## Related

* [Broker Setup TLS Example](./05-3%20Broker%20Setup%20TLS%20Example.md) — full mTLS setup walkthrough
* [Kafka Message Client](./05-1%20Kafka%20Message%20Client.md)
* [Connectors To Data Sources](./05-2%20Connectors%20To%20Data%20Sources.md)
* [Network Processing](./02-%20Network%20Processing.md)
* [Using REST](./04-%20Using%20REST.md)
* [Unified Namespace](../08-%20Blockchain%20&%20Metadata/04-%20Unified%20Namespace.md)

## Multiple weather stations

Each station publishes on its own topic path, so the topic keeps each station's UNS leaves apart. Every example except the last has `station_id` in the payload, and the `where` of each object uses it. The last example shows a payload without `station_id`.

### Full payload on one topic per station

Each station sends its full payload to `ws/<station>/weather`. Run one client per station. This command is for station `WS-852`:

```anylog
<run msg client where
    broker = local and
    master_node = !ledger_conn and
    log = false and
    topic = (
        name = "ws/WS-852/weather" and
        policy = weather-full and
        auto_uns = true and
        dbms = env_sensor and
        table_per_value = true and
        generated_tables = (
            temperature + temperature_unit + station_id + location,
            humidity + humidity_unit + station_id + location,
            pressure + station_id + location,
            wind_speed + wind_speed_unit + station_id + location
        )
    )>
```

Its UNS leaves are under `ws/ws_852/weather`, as in the [generated_tables](#group-keys-into-shared-tables-generated_tables) example. A second station, for example `ws/WS-853/weather`, gets its own leaves under `ws/ws_853/weather`. Its group tables have the same names as the first station's (for example `weather_group_temperature_1`), because the group name has no counter. Its rows are told apart by `station_id`. Its per-key tables get new counters, so they are separate.

### Generic payload on one topic per measurement

Each station has one topic per measurement, and each message carries only that measurement.

Client 1 running on Operator 1:

```anylog
<run msg client where
    broker = local and
    master_node = !ledger_conn and
    log = false and
    topic = (
        name = "weather_stations/WS-001/weather/#" and
        policy = weather-full and
        auto_uns = true and
        dbms = env_sensor and
        table = mqtt_weather_stations
    )>
```

Publish to `weather_stations/WS-001/weather/temperature`:

```json
{"ts": "2026-11-19T19:50:00.000000Z", "station_id": "WS-001", "location": "Fresno, CA", "source": "sensor", "temperature": 22.5, "temperature_unit": "C"}
```

Publish to `weather_stations/WS-001/weather/pressure`:

```json
{"ts": "2026-11-19T19:50:00.000000Z", "station_id": "WS-001", "location": "Fresno, CA", "source": "sensor", "pressure": 1009.0, "pressure_unit": "hPa"}
```

Client 2 running on Operator 2:

```anylog
<run msg client where
    broker = local and
    master_node = !ledger_conn and
    log = false and
    topic = (
        name = "weather_stations/WS-002/weather/#" and
        policy = weather-full and
        auto_uns = true and
        dbms = env_sensor and
        table = mqtt_weather_stations
    )>
```

Publish to `weather_stations/WS-002/weather/temperature`:

```json
{"ts": "2026-11-19T19:55:00.000000Z", "station_id": "WS-002", "location": "Nice, France", "source": "sensor", "temperature": 18.3, "temperature_unit": "C"}
```

Publish to `weather_stations/WS-002/weather/humidity`:

```json
{"ts": "2026-11-19T19:55:00.000000Z", "station_id": "WS-002", "location": "Nice, France", "source": "sensor", "humidity": 61.0, "humidity_unit": "%"}
```

**Tables:**

* `mqtt_weather_stations` (stations `WS-001` and `WS-002`)

**Columns:**

* `timestamp`
* `station_id`
* `location`
* `temperature`
* `temperature_unit`
* `humidity`
* `humidity_unit`
* `pressure`
* `pressure_unit`
* `row_id`
* `insert_timestamp`
* `tsd_name`
* `tsd_id`

**UNS tree:**

```text
weather_stations
├── ws_001
│   └── weather
│       ├── temperature
│       └── pressure
└── ws_002
    └── weather
        ├── temperature
        └── humidity
```

All leaves point at `mqtt_weather_stations`. The leaves under `ws_001` have `where = station_id = 'WS-001'`, and the leaves under `ws_002` have `where = station_id = 'WS-002'`.

**One UNS object example** (`weather_stations/ws_001/weather/temperature`):

```json
{
  "uns": {
    "name": "temperature",
    "namespace": "weather_stations/ws_001/weather/temperature",
    "parent": "5c1e7a9d04b3f2e81a6d9c0b7f4e2a13",
    "object_id": "9b47e2c1a86d0f53e4721bc9d0a63f18",
    "id": "d3f08a6b2e91c75045af8e13b2c6d970",
    "date": "2026-11-30T09:14:52.308417Z",
    "ledger": "global"
  },
  "object": {
    "name": "temperature",
    "description": "object for MQTT weather_stations/ws_001/weather/temperature",
    "dbms": "env_sensor",
    "table": "mqtt_weather_stations",
    "column": "temperature",
    "where": "station_id = 'WS-001'",
    "id": "9b47e2c1a86d0f53e4721bc9d0a63f18",
    "date": "2026-11-30T09:14:52.291036Z",
    "ledger": "global"
  }
}
```

### One topic per measurement with value and unit

Each measurement has its own topic, and every message uses the same keys: `value` holds the reading and `unit` says what it is. The topic leaf names the measurement. The topic sets `group_by_attributes = [station_id, unit]`, so each leaf's `where` includes `unit`.

```anylog
<run msg client where
    broker = local and
    master_node = !ledger_conn and
    log = false and
    topic = (
        name = "ws/WS-001/#" and
        policy = [policy id] and
        auto_uns = true and
        dbms = env_sensor and
        group_by_attributes = [station_id, unit]
    )>
```

Publish to `ws/WS-001/temperature`:

```json
{"station_id": "WS-001", "location": "Fresno, CA", "ts": "2026-11-19T17:04:48Z", "value": 53.88, "unit": "degF", "source": "forecast"}
```

`ws/WS-001/humidity`, `ws/WS-001/pressure`, `ws/WS-001/wind_speed`, `ws/WS-001/wind_direction`, and `ws/WS-001/rain` use the same keys with their own `value` and `unit`.

In the test run, the policy names its table `test_mqtt_stations`, so every leaf points at that table. Each row has `station_id`, `location`, `value`, `unit`, `source`, and `ts`.

**Tables:**

* `test_mqtt_stations`

**Columns:**

* `ts`
* `station_id`
* `location`
* `value`
* `unit`
* `source`
* `row_id`
* `insert_timestamp`
* `tsd_name`
* `tsd_id`

**UNS tree:**

```text
ws
└── ws_001
    ├── temperature
    ├── humidity
    ├── pressure
    ├── wind_speed
    ├── wind_direction
    └── rain
```

**One UNS object example** (`ws/ws_001/temperature`):

```json
{
  "uns": {
    "name": "temperature",
    "namespace": "ws/ws_001/temperature",
    "parent": "a41f0c8e6d2b93571e0f4ba8c6d25e97",
    "object_id": "3e8d1f5a0c97b24e6d10af3b8c5e7d92",
    "id": "f06b9c2d7a14e83b5059cd1e2a8f47b6",
    "date": "2026-11-30T09:21:03.774519Z",
    "ledger": "global"
  },
  "object": {
    "name": "test_mqtt_stations",
    "description": "object for MQTT ws/ws_001/temperature",
    "dbms": "env_sensor",
    "table": "test_mqtt_stations",
    "where": "station_id = 'WS-001' and unit = 'degF'",
    "id": "3e8d1f5a0c97b24e6d10af3b8c5e7d92",
    "date": "2026-11-30T09:21:03.759882Z",
    "ledger": "global"
  }
}
```

The `where` separates the leaves because `unit` is in the topic's `group_by_attributes`.

### Without station_id in the payload

If the payload has no `station_id`, the station is identified only by the topic path.

The published payload is:

```json
{"location": "Fresno, CA", "ts": "2026-11-19T17:04:48Z", "value": 53.88, "unit": "degF", "source": "forecast"}
```

Run one client per station and set `station_id` as a literal in the client's `column` mapping. Client for station `WS-046`:

```anylog
<run msg client where
    broker = local and
    master_node = !ledger_conn and
    log = false and
    topic = (
        name = "ws/WS-046/#" and
        auto_uns = true and
        dbms = env_sensor and
        column.timestamp.timestamp = "bring [ts]" and
        column.station_id.str = "WS-046" and
        column.location.str = "bring [location]" and
        column.unit.str = "bring [unit]" and
        column.source.str = "bring [source]" and
        column.value.float = "bring [value]" and
        group_by_attributes = [station_id]
    )>
```

**Columns:**

* `timestamp`
* `station_id` (the literal `WS-046`)
* `location`
* `unit`
* `source`
* `value`
* `row_id`
* `insert_timestamp`
* `tsd_name`
* `tsd_id`

Another alternative is to use the `constants` in the topic to set the missing key as a literal:

```anylog
<run msg client where broker = local and master_node = !ledger_conn and log = false and topic = (
    name = "ws/WS-046/#" and
    auto_uns = true and
    dbms = env_sensor and
    constants = {"station_id": "WS-046"} and
    group_by_attributes = [station_id]
)>
```

In both cases, the `station_id` column holds `WS-046` on every row, and `group_by_attributes = [station_id]` puts it in each UNS object's `where`.

> **Note:** `constants` can be used with a `policy` or with a topic mapping (`column.*` options).

Another alternative is to use N policies, one per station, where each policy has a literal default for `station_id`:

```json
"station_id": {"type": "string", "default": "WS-00N"}
```

