---
title: AnyLog Source Code Changelog
description: Release history and notable changes across all AnyLog Network versions.
layout: page
---

## 2.1.2611 (November 2026 · c9f3adf · 2026-11-27)

### ✨ New Features
- **MQTT UNS column options**: MQTT topics accept `uns_column` and `uns_objects`, and the column name is saved in the UNS leaf object (AB-292, #496)
- **MQTT `table_per_value` and `generated_tables`**: new MQTT UNS options to split values into generated tables. With a fixed table name, `_group_` is used as the intermediate name for generated tables, and group tables are not created when the first element in the group does not exist (AB-294, #499)
- **Automatic UNS for OPC UA**: `auto_uns = true` generates UNS policies for OPC UA sources. `group_by_attributes` is taken from the mapping policy, stored on the OPC UA leaf object and copied onto the generated client (AB-258, #486)
- **OPC UA variable grouping**: sibling OPC UA variables are grouped into one table (AB-255, #482)
- **UNS for EtherNet/IP**: EtherIP sources now support UNS (AB-268, #492)
- **Modbus UNS and mapping**: Modbus UNS support (#489), Modbus details added to the UNS object, `convert` and `formula` modifiers in Modbus maps (#487), named outputs from a single register read, and constants with `emit true|false` for registers
- **HomeAssistant connector**: new connector for ingesting HomeAssistant data, with follow-up improvements (#475)
- **TPM support**: Trusted Platform Module functionality for blockchain and node identity, with TPM directory and init support in deployment scripts (#397, #478). Certificate handling is still under review
- **UNS payload resolution**: `bring [dbms]` and `bring [table]` are resolved from the payload (AB-284). Number and boolean types are now supported
- **Plugin commands**: new `get installed plugins` / `get loaded plugins`, and a clear error reply when a library or plugin is missing
- **`get virtual tables` JSON output**: now accepts `format = json` (#485)
- **Deployment**: deploy AnyLog with an access key, a deployment entrypoint, and JSON-to-env conversion for JSON-based configs (`convert_json2env.py`)
- **Encrypted tracebacks**: compiled builds emit encrypted tracebacks, with documented steps for decrypting them

### 🐛 Bug Fixes
- **MQTT**
  - Fixed the PUBACK packet type for QoS 1 publishes
  - Fixed an `UnboundLocalError` in `process_using_bring` and an unhandled return value (#497)
  - A table name set on the topic is now honored as written, including when a mapping policy is used, and the mapping's `group_by_attributes` is applied (AB-286, AB-287, #495)
  - An explicit topic table is kept when `dynamic` is on (CT-39, #488)
  - `table_prefix` and `table_name_as_topic` are allowed with a policy and give clear errors when misused (AB-302, #498)
  - Fixed AB-283 and AB-284
  - Fixed wildcard topics, table and database names, and backslash vs. forward slash paths on Windows
- **OPC UA**
  - Inserts one row per parent when `table=` is set
  - Connecting no longer closes stderr
  - Tag lookup is scoped to the server URL, fixing the same node on different servers
  - A default timestamp is added when missing
- **UNS**: fixed UNS protocol fields (#504)
- **Policies and blockchain**
  - Fixed the unique ID check in policies
  - Fixed default values for policies (AB-271) and an error in `create policy` (AB-269)
  - Fixed the new operator policy and standalone operator startup
  - The REST reply to `create policy` is now returned correctly
- **Commands**
  - Fixed an `if`/`else` bug (AB-281)
  - Fixed aggregations
  - Fixed help for Enterprise commands
  - Fixed `set` with a variable, and environment variables with an extra word
- **Other**
  - Fixed MCP calls
  - Fixed the hash calculation when a HomeAssistant message has no file name
  - Fixed `default_plugin_root` in the Docker setup

### 🔧 Improvements
- DNP3 and Modbus now share common routines (#491), and PLC UNS handling was refactored into common code (#493)
- MQTT clients with a mapping now show as Dynamic
- Removed unused PLC code

### ⚙️ Infrastructure & DevOps
- **Optional video package**: OpenCV, PyAV, NumPy, Pillow, and yt-dlp are no longer part of the default build. `./build_anylog.sh --with-video` (or `ANYLOG_WITH_VIDEO=1` / Docker `--build-arg WITH_VIDEO=1`) installs them into `plugins/video` and the node loads that directory at runtime. They are not compiled into `anylog_agent`. See `build/README.md` (#484)
- **Optional Milvus plugin**: `plugins/milvusdb` and the embedding model are no longer part of the default build. `./build_anylog.sh --with-milvus` (or `ANYLOG_WITH_MILVUS=1` / Docker `--build-arg WITH_MILVUS=1`) installs them. See `build/README.md` (#484)
- Image builder rewritten to support multiple formats, image tag/label and description, and printing the Docker build command
- Nuitka's tests and manuals are left out of the vendored compiler, `third_party` is ignored when building, and `COMMON_NOFOLLOW_FLAGS` now includes `lxml`
- Android image compilation (testing)
- Docker deployment process cleanup, including Docker log removal and branch cloning
- Requirements files cleaned up and unused files removed
- License files updated, changelog markdown auto-generated, and build docs added

---
## 2.1.2610 (October 2026 · a21fc5e · 2026-10-27)

### ✨ New Features
- **MQTT Sparkplug B**: `run msg client` can decode Sparkplug B payloads with `decode = sparkplugb`. The option is set on the client, not on the topic (#459, #460)
- **MQTT over WebSocket**: the message client can connect over WebSocket. A `tls_insecure` option is available for lab setups (#463)
- **MQTT broker TLS and user authentication**: `run message broker` accepts `enable_tls`, `tls_cert`, `tls_key`, `users_ca` (a file, or a `ca` policy read from the blockchain) and `allowed_users`. TLS and user details now appear in `get local broker` (#441)
- **MQTT dynamic topics**: topics with a `#` wildcard add tables dynamically. The `dynamic` flag can be set on the command line or in the policy, and a new `full_path` option gives nested dynamic topics unique table names
- **DNP3 client**: new DNP3 connector built on the `yadnp3` wrapper around opendnp3, with TLS support (#429)
- **Automatic UNS for Modbus/DNP3**: UNS policies are generated automatically for Modbus and DNP3 sources. EdgeLake builds skip this (#439, #451, #455)
- **Object policies alongside UNS**: creating a UNS policy also creates an `object` policy, linked through `object_id`. UNS and object policies are now decoupled (#449)
- **MinIO (S3 API) and Milvus vector database support**: new storage connectors, with `run client ()` vector queries and `metric_type` on collection create (#433)
- **Remote certificate signing**: a node can sign a certificate remotely (`mp-create-certificate`), with clearer error messages (#445)
- **Scheduler commands**: new `reset scheduler <id>` (#470), and scheduled tasks can be written as `name = command` (#477). The help text now documents `schedule scheduler = <id>` (#471)
- **`blockchain get` extensions**: `bring.parents`, `is declared` / `not declared` filters, `extend` support in policies, `contains` searches across all attribute values (`blockchain get operator where {} contains FR`), and root policies with `include cluster where ...`
- **Policy deletion**: rework of how policies are deleted and how the ledger is re-indexed afterward
- **`for` loop command** in AnyLog scripts
- **PLC mapping policies**: PLC sources support mapping policies, and `plc struct` works for `type = etherip | opcua` (#454)
- **License commands**: `get new license key where ...` and `set license key`
- **`test node` / `test network clusters`**: `test node` checks policy linkage, including after a blockchain merge. `test network clusters` moved to the Enterprise edition
- **`get version where details = true`**: cleaner version output that no longer needs `setup.cfg` (#436, AB-176)
- **MCP**: new `get local tables where dbms = ...`. Removed the MCP `get database` call, which returned local rather than global databases
- **`member_id` local table**: persists the operator member ID (AB-124, #418)

### 🐛 Bug Fixes
- **Blockchain**
  - `blockchain get` no longer crashes with `IndexError` after a policy is deleted, and `bring.paths` handles parents deleted mid-walk (#467)
  - Fixed transfers of large blockchain files; master and relay nodes now use temporary file names (DEV-64, #440)
  - Blockchain sync: the requesting node now sets the destination file ID, and sync error messages are clearer
  - Fixed `blockchain update`, `blockchain write`, delete-blockchain, the parent hash table on single-policy insert, root-policy definition, and policy IDs given as a list
- **UNS**
  - Two operators sharing a topic no longer create duplicate UNS policies. The policy ID is now a hash of the namespace and excludes `source_node` (#468)
  - `dynamic = true` from the topic is honored when the policy has no table (AB-231, #468, #476)
  - Fixed dynamic UNS creation when the table name itself is dynamic (#474)
  - Restored table names with a counter for automatic UNS (#462)
  - Fixed reuse of an existing UNS table (AB-212)
  - With `table_name_as_topic = true`, the UNS name is now the last topic segment
- **MQTT**
  - Fixed mapping-policy handling (AB-202, #460)
  - Fixed `run msg client` with two topics where one is dynamic and the other is not
  - Fixed messages without a table name, and unvalidated MQTT return values
- **Data and SQL**
  - Fixed a crash when inserting data as a long array (AB-240, #473)
  - Fixed SQL containing `!-`, SQL statement parsing on PostgreSQL, numeric data typed as string, a missing double quote in mapping, and a conversion error in JSON-to-insert mapping
  - Fixed doubles output as strings, casting format, an extra space in query results assigned to a variable, and `!` in SQL table names
  - Fixed cross-cluster queries with `include` and `period` (#425)
- **Commands**
  - Invalid tasks are now rejected instead of scheduled (AB-206, #469)
  - Fixed the `incr` function with two variables (AB-189, #443)
  - Fixed unicode decode errors in the message server, and message rules without syslog (#444)
  - Fixed `run client ()` timeout handling (#428) and a startup issue (#431)
- **PLC**: fixed `plc struct` commands and their dbms/table options (AB-197, #454)
- **Other**
  - Fixed the Grafana API and MCP replies to clients
  - Fixed `get columns ... format = mcp`
  - Fixed gRPC error exit
  - Fixed `get hardware id` and the license-key commands
  - Fixed an unresponsive socket
  - Fixed JSON structure printing
  - Ports are now parsed as strings, not booleans (#437)
  - Query and master nodes now get a `None` broker port

### 🔧 Improvements
- Errors raised through `output_box` are now visible to the user in most cases (PLC generic, EtherIP, DNP3) (#452)
- REST POST reply messages are suppressed and written to the event log instead (AB-178)
- Reworked TCP message send/receive, tuned the listener's `socket.SOMAXCONN` and improved TCP error messages
- `mcp_server` relocated within the codebase
- Mapping policies now carry `params`
- `sec_time` defaults to a non-zero value (20) when not set
- JSON output from queries is formatted
- AI video components split out (separation of concerns)

### ⚙️ Infrastructure & DevOps
- Nuitka commercial build: build fixes, a `TAG` option, updated image names and expanded README docs. The build also works on macOS for both basic and Nuitka images (#453)
- Plugin split builds unified behind `build_anylog.sh` and `Dockerfile-nuitka` (#418)
- pip packages updated to resolve vulnerabilities, and `dnsutils` removed from the image
- License generator added, license files updated and reformatted
- Docker image includes network tools. `INIT_TYPE=prod` is the default, and deploy-node supports `CONFIG_VERSION`
- Deployment scripts improved for branch management, plus updated node and local configs
- Build logic and CI workflow updates

---
## 1.5.2606 (June 2026 · d0ee1b1 · 2026-06-25)

### ✨ New Features
- **Nuitka compilation support**: Docker builds now support both Nuitka (`Dockerfile-nuitka`) and Cython (`Dockerfile-basic`); `image_builder.sh` lets users choose either path at build time
- **`test node cluster` command**: new diagnostic command to validate cluster-level node configuration
- **Modbus PLC data ingestion**: full Modbus client integration for reading PLC data into AnyLog tables
- **TCP automatic reconnect**: TCP client now automatically reconnects on connection errors without manual intervention
- **UNS `namespace` parameter**: namespace can now be specified explicitly in UNS/mapping configurations
- **UNS `dynamic=true` option**: UNS policies now support dynamic mode for flexible topic-to-table routing
- **`get tsd list` JSON format option**: `get tsd list` now accepts `format=json` for structured output
- **`get system threads where stack=true`**: new option to display the full stack trace of all running threads
- **Compile type in version output**: `get version` now reports whether the node is running source, Cython, or Nuitka
- **gRPC improvements**: updates to gRPC layer from Massimiliano, integrated across commands, networking, and database subsystems

### 🐛 Bug Fixes
- Fixed `map_json_to_insert.py` L705 — when no mapping policy is provided, attribute-value pairs now correctly transform to column values
- Fixed import error in `ethereum.py`
- Fixed `protocol_name.lower()` crash when `protocol_name` is `None` in `message_server.py`
- Fixed open socket error in networking layer
- Fixed error aggregation reporting in commands
- Fixed policy output formatting
- Fixed help text for `test node` and `test cluster` commands
- Fixed `requests.exception` → `requests.exceptions` typo causing networking failures
- Fixed PLC client URL validation for OPC-UA and EtherIP endpoints
- Fixed retrieval of mapping policy with ID 0

### 🔧 Improvements
- Removed unused `continue` + `break` logic in gRPC startup that was causing false-negative errors when running from source
- Improved error messages across commands and database layer
- Lazy import logic added for method resolution, reducing startup overhead
- Deployment no longer requires `setup.cfg` to be present

### ⚙️ Infrastructure & DevOps
- Migrated Docker base build from PyInstaller to Nuitka; PyInstaller path retired
- `image_builder.sh` introduced to manage Nuitka vs Cython image builds
- Docker documentation updated to include test suite quickstart and quick-start guide; remote Nuitka publish support added; image name reverted to stable convention
- Nightly build pipeline added
- Version control automation tied to build process
- CI/CD workflow simplified and permission issues resolved
- Version bumped to reflect build process changes

## 1.4.2604 (April 2026 · acf221c · 2026-04-29)

### April 2026 (version 1.4.2604)

#### ✨ New Features
- **Python package inspection tool**: outputs installed packages in table or JSON format, with optional filtering by package name
- **MCP proxy layer**: routes and forwards MCP requests between nodes

#### 🐛 Bug Fixes
- Fixed MCP server tool descriptions for query and UNS operations
- Fixed POST routing bug in MCP proxy
- Fixed Grafana integration errors
- Fixed MQTT broker connection and message handling issues
- Fixed UNS pull info retrieval (`get_pull_info`)
- Fixed JSON POST message formatting
- Fixed string concatenation errors affecting query processing
- Fixed DBMS processing time calculation
- Fixed bug in reading scripts from policies
- Fixed `chown` location issue in Docker container startup
- Fixed PostgresSQL — stopped generating CSV output during `run immediate` commands
- Fixed blockchain bug in `pprint` output formatting
- Fixed messages to client formatting

#### 🔧 Improvements
- Dockerfile now displays `anylog@[node-name]-[hostname]` on `exec`, making it immediately clear when inside a container
- Cross-platform config switching: configs now cleanly toggle between Linux and Windows
- Removed redundant `chown` calls to streamline container initialization
- Reorganized `deploy_anylog` structure for cleaner builds
- Updated path resolution logic for more reliable cross-environment deployment
- Node scripts updated for consistency
- Set `User-Agent` header to `AnyLog-Agent` for consistent API identification
- TAG comments added for improved version tracking clarity
- Nicer CLI output formatting

#### ⚙️ Infrastructure & DevOps
- Workflow permission fixes and branch automation improvements
- Image builder updated to support Unix in addition to Linux
- Docker package hidden imports consolidated
- `setup.cfg` updated for packaging configuration
- when merging between os-dev & pre-develop there were workflow issues that were not taken into consideration
 
---

## 1.4.2603 (pre-develop · 8a98ca · 2026-03-16)

### ✨ New Features
- **REST API via message body**: AnyLog commands can now be sent via REST calls embedded in the HTTP message body without requiring custom headers — broadens client compatibility
- **MCP Server — AnyLog Command Relay**: MCP server can now reply with native AnyLog commands and handle POST requests, enabling richer AI-agent ↔ node interaction
- **REST `/api/status` endpoint**: New status call exposed via the REST interface
- **gRPC support for AI video inference**: Nodes can now receive and process AI inference results over gRPC streams, enabling real-time video analytics pipelines
- **Automated MQTT client**: MQTT client can now be configured and launched automatically from node policy, reducing manual setup steps
- **Multi-threaded MQTT client**: MQTT message ingestion now runs across a pool of threads, significantly improving throughput for high-volume message streams
- **MQTT message logging**: Incoming MQTT data is now logged for auditability and debugging
- **Aggregations in UNS and MCP**: Time-series aggregation functions are now available within both the Unified Namespace and MCP interfaces
- **PCAP data ingestion**: Added support for ingesting and processing PCAP (network packet capture) data
- **Semantic UNS policies**: UNS policies updated to support semantic Unified Namespace structure, including `source_node` tracking
- **TCP thread management**: Added configurable thread counts for TCP, REST, and Broker services; threads can now be gracefully terminated
- **Blockchain — get root policies**: New command to retrieve root-level blockchain policies
- **Policy indexing**: Indexes added to policy lookups for faster blockchain queries
- **MCP — get data nodes**: New MCP call to enumerate available data nodes in the network
- **MCP — `getChildPolicies`**: New MCP method to retrieve child policies from a parent policy context
- **UNS moved to Enterprise tier**: Unified Namespace functionality migrated to the enterprise version of AnyLog
- **Cluster policy excluded from namespace**: Cluster policies are no longer included in the UNS namespace to prevent conflicts
- **Node-RED flow updated**: Node-RED integration configuration updated to reflect current node architecture
- **Deployment script selection**: Node deployment now supports selecting from multiple deployment scripts at launch

### 🐛 Bug Fixes
- Fixed SQL parsing error with `AVG` aggregate queries
- Fixed MCP server — redundant trailing comma in generated responses
- Fixed MCP for Ollama integration — corrected API call format
- Fixed `blockchain get (operator,) bring.first` query returning incorrect results
- Fixed video plugin import errors
- Fixed aggregation edge cases in OPC-UA data flows
- Fixed `drop dbms` command bug
- Fixed queries using `include` directive returning wrong results
- Fixed JSON file reading in relational query context
- Fixed MQTT not starting correctly in PoC environments
- Fixed table names auto-generated from MQTT broker — now correctly forced to lowercase
- Fixed error in policy validation logic
- Fixed null handling in JSON-to-SQL mapping transformations
- Fixed null handling in general JSON processing
- Fixed uninitialized variable in message handling
- Fixed data type coercion between `int` and `date` types
- Fixed MQTT log write errors
- Fixed `str_to_list` transformation used in `bring` command mapping
- Fixed mapping policy bug with `__start__` / `__end__` script delimiters
- Fixed certificate handling in TLS/SSL connections
- Fixed SQL INSERT missing `NULL` values in generated statements
- Fixed aggregations crash when encountering `None` values
- Fixed aggregations value mismatch (reported externally)
- Fixed error message for malformed row structures
- Fixed quotation issue with license key handling

### 🔧 Improvements
- Exception handling improved: `logger` calls replaced with proper `exception` handlers for better error traceability
- `anylog docker build` updated for Python 3.13 compatibility
- gRPC client updated with crash guards and improved inline documentation
- `blockchain get` simplified — operator reads no longer require full policy fetch
- `bring.json` output — single quotes now correctly replaced with double quotes
- MCP server relays replies directly to the dashboard with `Connection` keep-alive headers
- Video streaming: added connection retry support and utility for writing JSON lists to file
- MCP thread count is now configurable and capped to prevent resource exhaustion
- Force-install flag added to requirements installation to prevent version conflicts
- `if/else` logic added for blockchain conditional policy evaluation
- Mapping policy naming convention standardized
- Workflow now supports version management automation
- Updated README with setup and usage documentation
- Proxy example added for MCP configuration reference

### ⚙️ Infrastructure & DevOps
- Docker builder updated and stabilized for multi-platform builds
- Docker home directory path resolution improved
- Docker paths corrected across environments
- Added `.gitignore` entries for log files and `__pycache__`
- `setup.cfg` updated for packaging metadata
- Synced `os-dev`, `ms-dev`, and `rs-dev` branches

---

## 2025 — Year in Review
The primary focus of 2025 was **edge deployment, containerization, and media integration**. Docker and Podman support 
was significantly expanded, with Makefile-driven build automation replacing manual image workflows. OPC-UA connectivity 
matured with improved async handling, and a new EtherIP protocol integration was added for industrial PLC communication. 
Video and camera pipeline support was introduced, enabling nodes to ingest and process media streams. Nebula-based overlay 
networking was stabilized for secure node-to-node communication. The aggregations engine was substantially extended. 
Akave decentralized storage was integrated as a new data sink, and remote deployment templates were improved to simplify 
multi-node rollouts.

| Date | Commit | Summary |
|------|--------|---------|
| 2025-11-30 | [845952] | (A) MCP Server — initial release |
|            |          | (A) Connector to Akave decentralized storage |
|            |          | (AE) Timezone support added to query casting options |
|            |          | (A) New command: `get mcp status` — info on connected MCP clients |
|            |          | (A) New command: `get node resources` — info on available node resources |
| 2025-10-18 | [2a53f6] | (A) Merge and join policies dynamically in a `blockchain get` command |
| 2025-09-24 | [fb9340] | (A) New command: `file from` — return a file via REST |
| 2025-08-16 | [69bf12] | (AE) New `childfrom` option in `where` condition to retrieve immediate child policies |
| 2025-08-04 | [77ce52] | (AE) New options for `get columns` command |
| 2025-07-26 | [cc7a3b] | (A) New command: `run helpers` — initiates AnyLog helper processes |
|            |          | (AE) New command: `get dynamic stats` — info on internal processes |
| 2025-07-11 | [318361] | (AE) New command: `flush buffers` — force streaming data to database ignoring thresholds |
| 2025-06-07 | [1c2753] | (AE) Windows Event Log management support |
| 2025-05-15 | [009f60] | (AE) `trace method [on/off] [method name]` — enable/disable tracing of specific methods |
|            |          | (AE) New command: `get nics list` — list all network interfaces |
|            |          | (AE) New command: `set internal ip with [nic name]` |
| 2025-05-12 | [168405] | (AE) `blockchain get` now supports `bring.list` to return lists of objects from metadata |
| 2025-05-05 | [d483ae] | (AE) EtherNet/IP connector — initial release |
|            |          | (AE) OPC-UA call updated to be consistent with EtherNet/IP interface |
| 2025-04-27 | [673f50] | (AE) `extend` and `include` options added to Grafana payload |
|            |          | (AE) Fix: reject tag policies (OPC-UA) with duplicate String ID or Int ID |
| 2025-04-12 | [3fd820] | (AE) Optimized increments function |
|            |          | (AE) New command: `get increments params` |
|            |          | (AE) New option to optimize data points returned in Grafana |
| 2025-03-30 | [7ec215] | (AE) New command: `set output table width 250` |
|            |          | (AE) New string substring operations: `!param_name[from_offset:to_offset]` |
|            |          | (AE) Severe error messages now printed in RED on the node CLI |
| 2025-03-07 | [d9321d] | (AE) DNS name support via `get dns name` command |
| 2025-02-16 | [d6c050] | (A) Aggregations over user data |
|            |          | (AE) New command: `subprocess` — run shell scripts from within AnyLog |
| 2025-01-26 | [6665e9] | (AE) `wait` command now supports waiting for blockchain sync to complete |
| 2025-01-04 | [139b43] | (A) License policy — formal license management via blockchain policy |
|            |          | (AE) Extended string operations: `!param_name[from_offset:to_offset]` substring syntax |
|            |          | (AE) `exit mqtt` replaced by `exit msg client [n/all]` |
| 2025-01-02 | [c03b82] | (AE) OPC-UA support — initial release |
 

---

## 2024 — Year in Review

2024 centered on **integrations, enterprise features, and observability**. Grafana dashboards were significantly improved 
with new query panels and data source configurations. OPC-UA support was introduced as a first-class data ingestion path. 
Async message processing was added to reduce latency on high-throughput nodes. The Nebula secure networking layer was 
introduced for overlay network management. License enforcement was tightened for enterprise deployments. The EdgeLake 
project emerged as a related effort, and mapping and transform rules were extended to handle more complex JSON-to-SQL 
conversion scenarios.

| Date | Commit | Summary |
|------|--------|---------|
| 2024-12-21 | [024a85] | (AE) New command: `file to` — write a file to a directory via CLI or REST |
|            |          | (A) `process` command now supported via REST PUT |
|            |          | (AE) File name structure in `file store` command is now optional |
| 2024-12-07 | [a4924f] | (AE) HTTP commands — specify AnyLog commands and output format via HTTP requests |
| 2024-08-29 | [be71d3] | (AE) New SQL casting functions: `function`, `lstrip`, `rstrip`, `timediff` |
|            |          | (AE) Increment function without specifying time range — intervals provided dynamically |
|            |          | (AE) Configurable number of threads for peer message sends |
|            |          | (AE) Monitor inserts via `trace level = 1 insert 10000` |
| —          | —        | (AE) EdgeLake branch created |
|            |          | (AE) New command: `get policies diff` — compare two policies |
|            |          | (AE) HTML document generation from query results |
|            |          | (AE) `unlog` option added to PSQL declaration |
|            |          | Updated `blockchain set account info` to include Chain ID |

---

## 2023 — Year in Review

2023 was dominated by **packaging, licensing, and operational stability**. The policy system was heavily refined, with 
improved validation, child policy traversal, and namespace management. Docker images were rebuilt on Alpine Linux to 
reduce footprint, and a compiled binary distribution was introduced alongside the source distribution. License 
management was formalized with enforcement hooks in the node startup sequence. Syslog ingestion was added as a native 
data source. Configuration management was streamlined, and a significant body of work went into improving error 
messages and CLI output for both developers and operators.

| Date | Commit | Summary |
|------|--------|---------|
| 2023-10-12 | —      | (AE) Sort by columns added to `blockchain get` command |
|            |        | (AE) Sort by columns added to `get data nodes` command |
| 2023-10-02 | —      | (AE) pip install support |
|            |        | (AE) Deploy AnyLog node as a background process |
|            |        | (AE) Map a local CLI to a peer node |
|            |        | (AE) Start a new node with a seed from a peer node |
|            |        | (A) `wait` command — pause execution by time and condition |
|            |        | (A) `create policy` command — declare policies with default attributes |
|            |        | (A) REST requests without a command now assume `get status` |
|            |        | (AE) Associate peer replies to a dictionary key |
|            |        | (A) `run blockchain sync` now retrieves connection info from Master Node policy if not provided |
|            |        | (A) `get status` now returns a warning if no license key is provided |
|            |        | (A) `min` and `max` options added to the `bring` command |
|            |        | (AE) Fix: `get inserts` was ignoring data inserted in immediate mode |
| —          | —      | (AE) gRPC support |
|            |        | (AE) SysLog support |
|            |        | (AE) New command: `delete archive` |
|            |        | (AE) `run mqtt client` deprecated — replaced by `run msg client` |

---

## 2022 — Year in Review

2022 focused on **deployment maturity, remote operations, and data management**. Docker volume management was overhauled 
to support persistent and configurable storage layouts. Remote node deployment — including over Grafana and REST — was a 
major theme, enabling operators to manage distributed nodes without direct shell access. Blob storage support was 
introduced for handling unstructured data alongside time-series. PostgreSQL was established as a production-grade 
backend alongside SQLite. Mapping policies were introduced to declaratively transform incoming data, and the 
operator/publisher model was refined for multi-node topologies.



---

## 2021 — Year in Review

2021 introduced **Ethereum blockchain integration and streaming data support**. Nodes could now anchor metadata and 
policy records to Ethereum, providing an immutable audit trail alongside the native AnyLog blockchain. Streaming 
ingestion was added as a complement to batch and REST-based data ingest. Authentication flows were improved with more 
robust session and token handling. Timezone-aware query processing was added, fixing a class of timestamp 
inconsistencies in distributed queries. Docker-based deployment was formalized and monitoring and alerting hooks were 
extended.

---

## 2020 — Year in Review

2020 was the year of **platform expansion and enterprise readiness**. The query engine was significantly extended with 
OLEDB connection support, enabling BI tools to query AnyLog nodes directly. Grafana integration was introduced as the 
primary visualization layer. An authentication framework was built to secure REST and TCP interfaces. Partition-based 
data management was added for time-series tables, improving query performance on large datasets. The operator, publisher, 
and consumer node roles were formalized into a coherent distributed processing model. SQLite was hardened as the default 
embedded database.

---

## 2019 — Year in Review

2019 was the **core platform build-out year**. The AnyLog query interface was designed and implemented, establishing the 
SQL-like command language that underpins all data access. The blockchain layer was introduced for decentralized policy 
and metadata management. A messaging and script system was built to allow nodes to exchange commands and execute 
policy-driven workflows. The client-server architecture was stabilized, and an extensive suite of integration tests was 
developed. Debugging infrastructure and trace logging were added to support early adopters.

---

## 2018 — Year in Review

The AnyLog Network project was founded in mid-2018. Initial commits established the core concepts: **producer nodes** 
that generate and publish sensor data, **contractor nodes** that receive and store it, and a lightweight **query layer** 
for retrieving records. Early work included sensor data generators producing JSON and SQL output, pseudo-code for the 
producer/contractor protocol, and foundational README documentation. The repository structure, GitHub configuration, and 
initial branching strategy were all put in place during this period.

---

*For the full commit-level history, run `git log` or browse the repository on GitHub.*