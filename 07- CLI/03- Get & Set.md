---
title: "Get and Set Reference"
description: "Reference for AnyLog's get and set commands — node status, dictionary, resource monitoring, configuration, and the node dictionary."
layout: page
---
<!---
### 📜 Change Log
 **Date**   | **Name**       | **Change**       | **Version** |
 |------------|----------------|------------------|----------|
 | 2026-07-26 | Ori Shadmon    | Consolidated "get-cmds.md", "node-status commands.md", and the Set/Reset/Get tables from "01 Anylog Commands.md" into a single reference; `test node`/`test network` moved to Test & Network Validation | |
 | 2026-07-20 | Eric Aquaronne | added change log | 2.0.2606 |
--->

AnyLog's `get` commands provide a unified interface for inspecting every aspect of a running node — its services, data
volumes, resource usage, configuration, and connectivity. `set` and `reset` commands configure variables and runtime
behavior. All of these commands can be issued locally on the CLI or remotely via `run client`.

---

## The node dictionary

Every node maintains a dictionary that associates keys with values. When a node is initialized, some keys are
preassigned with values. Users and processes can assign new values to new or existing keys.

Assigning a value to a key is done with the following call:
```anylog
[key] = [value]
```
Or use the set command:
```anylog
set [key] = [value]
```

The following example assigns a path to the key dbms_dir:
```anylog
dbms_dir = D:\AnyLog-Code\AnyLog-Network\data\dbms
```

Use the following command to delete an assignment:
```anylog
[key] = ""
```
Or:
```anylog
set [key] = ""
```

To retrieve the value assigned to a key, prefix the key name with an exclamation point:
```anylog
![key]
```
Or use the get command:
```anylog
get ![key]
```

### get dictionary

```anylog
get dictionary                          # all key-value pairs
get dictionary where format = json      # JSON output
get dictionary _dir                     # keys containing substring '_dir'
!my_key                                 # retrieve a single value on the CLI
get !my_key                             # retrieve via REST or remote CLI
```

### get env var

Lists OS-level environment variables:

```anylog
get env var
get env var where format = json
$MY_VAR                                 # retrieve a single env var
```

---

## Node status

### Get node status

The `get status` command returns the operational status of a node, including
its assigned name, uptime, and profiling status. Users can extend the returned
information with values maintained in the node's dictionary.

The command can be issued locally or to any peer node in the network using
the `run client` command. This functionality allows users and applications
to monitor distributed nodes, including their operational status, resource
utilization, and application-specific metrics.

**Usage**:
```
get status
get status [where format = json]
get status where include = [dictionary key]
```

**Command options**:

| Option | Description                                                                                                                                      |
| --- |--------------------------------------------------------------------------------------------------------------------------------------------------|
| `format` | An optional parameter specifying the reply format to be in JSON |
| `include` | Extends the returned information with values maintained in the node's dictionary. Multiple `include` conditions can be specified. When `include` is specified, the reply is always returned as a JSON object, regardless of whether the `format` option is specified. |

#### Basic node status

When executed without additional options, the command returns the node name and its operational status.

**Example**:
```
get status
```
See details at [set node name](#set-node-name) [abc](10-%20Monitoring%20Nodes.md#get-node-status)

If the node name was assigned using the `set node name` command, the reply includes the assigned name.

A node can issue a `get status` command to any peer in the network.

**Example**:
```
run client (10.0.0.78:7848) get status
[From Node 10.0.0.78:7848] 'AnyLog@24.23.250.144:7848 running'
```

If profiling is enabled, the reply also indicates that the node is running in profiling mode.

#### Structured node status

Specifying `format = json` returns detailed node status information as a
JSON object.

**Example**:
```
get status where format = json
```

**Example reply**:
```json
{
    "assigned_name": "AnyLog@24.23.250.144:7848",
    "status": "running",
    "profiling": false,
    "uptime": "12:35:42"
}
```

The returned attributes are:

| Attribute | Description |
| --- | --- |
| `assigned_name` | The name of the node, which can be assigned using the `set node name` command. |
| `status` | The operational status of the node. |
| `profiling` | Indicates whether the node is running in profiling mode. |
| `uptime` | The elapsed time since the node was started, expressed in hours, minutes, and seconds (`HH:MM:SS`). |

#### Extending the node status information

The `include` option allows users to extend the returned status information
with values maintained in the node's dictionary.

For example, the scheduler can be configured to periodically monitor CPU
utilization, CPU temperature, available disk space, and disk utilization,
and maintain the results in the node's dictionary.

The `get status` command can retrieve these values together with the
standard node status information in a single request.

**Example**:

Setup on the monitored node:
```
cpu_percent = get node info cpu_percent
cpu_temperature = get cpu temperature
disk_free = get disk free d:\
disk_percentage = get disk percentage d:\
```

Retrieving the status information locally:
```
get status where include = !cpu_percent and include = !cpu_temperature and include = !disk_free and include = !disk_percentage
```

Retrieving the status information from a peer node:
```
run client (10.0.0.78:7848) get status where include = !!cpu_percent and include = !!cpu_temperature and include = !!disk_free and include = !!disk_percentage
```

**Example reply**:
```
[From Node 10.0.0.78:7848]
{
    "assigned_name": "AnyLog@24.23.250.144:7848",
    "status": "running",
    "profiling": false,
    "uptime": "12:35:42",
    "cpu_percent": "6.7",
    "cpu_temperature": "42.0",
    "disk_free": "990713614336",
    "disk_percentage": "99.05"
}
```

When issuing the command locally, dictionary keys are prefixed with `!`.
When issuing the command to a peer node using `run client`, dictionary keys
are prefixed with `!!` to defer their evaluation to the target node.

The dictionary keys become attribute names in the returned JSON object,
without the `!` prefix.

#### Notes

* The `format` option can be specified only once.
* Multiple `include` conditions can be specified in a single command.
* The `include` option retrieves values maintained in the dictionary rather
  than executing the commands used to populate them.
* Users can leverage the scheduler to periodically update dictionary values,
  making the `get status` command a customizable node monitoring interface.
* The command reports the status of the node on which it is executed,
  regardless of whether it is issued locally or remotely.

### get processes

Lists all background services, their status, and key configuration details. See [Background Processes](02-%20Background%20Processes.md).

```anylog
get processes
get processes where format = json
```

### get connections

Returns the IPs and ports the node is listening on:

```anylog
get connections
```

Example output:
```
Type      External               Local                  Bind
---------|----------------------|-----------------------|----------------------|
TCP      |172.233.208.212:32348 |172.233.208.212:32348  |172.233.208.212:32348 |
REST     |172.233.208.212:32349 |172.233.208.212:32349  |0.0.0.0:32349         |
Messaging|172.233.208.212:32550 |172.233.208.212:32550  |0.0.0.0:32550         |
```

A static IP:Port (rather than `0.0.0.0`) in the Bind column means the service is bound to that specific address.

### get platform info

Returns OS type, version, node name, and processor type:

```anylog
get platform info
```

### get node name

Return the node name including the IP and Port that identifies the node. The node name is assigned using
[set node name](#set-node-name). If a name was not assigned, the name returned is "AnyLog".

**Syntax**

```anylog
get node name
```

### get unique id

Generates a unique numeric ID for a new cluster or replica in the network. The command is typically executed on a dedicated node (usually the master node) to coordinate ID assignments.

The command uses the blockchain ledger and locally maintained counters to determine the next available ID.

**Syntax**

```anylog
get unique id where type = <id_type> [and cluster_id = <cluster_id>]
```

**Parameters**

| Parameter | Description |
|---|---|
| `type` | Required. `cluster_id` or `replica_id`. |
| `cluster_id` | Required when `type = replica_id`. Identifies the cluster to which the replica belongs. |

**Examples**

Generate a unique cluster ID:

```text
get unique id where type = cluster_id
```

Generate a unique replica ID within a cluster:

```text
get unique id where type = replica_id and cluster_id = 2a5f83e1f2e63c16bbf5339988bf7489
```

**Response**

Returns a JSON object containing the assigned numeric ID:

```json
{"unique_id": 3}
```

#### Get Timezone Info

The `get timezone info` command returns the timezone and current local date and time of the computing environment in which the AnyLog node is running.

```anylog
get timezone info
```

Example output:

```text
PST : 2026-11-27 15:15:30
```

The command is useful for verifying timezone configurations, troubleshooting timestamp-related issues, and comparing local times across distributed AnyLog nodes.

The returned information reflects the timezone configured in the operating system or container in which AnyLog is running.

If timezone information is unavailable, the command returns only the local date and time. If neither can be retrieved, the command returns `Failed to retrieve timezone info`.

**Notes**

- Cluster IDs are generated using the number of root clusters recorded in the blockchain ledger and the local counter.
- Replica IDs are maintained independently for each cluster, using the number of operators registered to that cluster.
- The command should be executed through a single designated node to avoid duplicate ID assignments.
- On an error, `unique_id` is returned as `-1` with an error status.

### Get Datetime Command

The `get datetime` command evaluates a date-time function or expression and returns the resulting date-time string in the specified timezone.

The command supports retrieving the current date and time, adding or subtracting time intervals, and applying date-time functions with multiple modifiers.

**Usage**

```anylog
get datetime <timezone> <date-time expression>
```

| Parameter | Description |
| --- | --- |
| `timezone` | The timezone in which the resulting date-time string is returned. Supported values include `utc`, `local`, timezone aliases such as `et`, and named timezones such as `Europe/London` and `Asia/Shanghai`. |
| `date-time expression` | A date-time value, function, or expression used to derive the resulting date-time string. |

**Examples**

**Retrieve the current date and time in different timezones:**

```anylog
get datetime utc now()
get datetime local now()
get datetime et now()
get datetime Europe/London now()
get datetime Asia/Shanghai now()
```

**Add time intervals to a date-time expression:**

```anylog
get datetime local now() + 3 days
get datetime utc date() + 2 days
get datetime utc '2021-03-10 22:10:01.0' + 5 minutes
```

**Apply multiple date-time modifiers:**

```anylog
get datetime local timestamp('now','start of month','+1 month','-1 day','-2 hours','+2 minutes')
get datetime Asia/Shanghai timestamp('now','start of month','+1 month','-1 day','-2 hours','+2 minutes')
```

**Assign the resulting date-time string to a dictionary variable:**

```anylog
date_str = get datetime utc now() + 3 days
```

The resulting value can be referenced in subsequent AnyLog commands using `!date_str`.

**Notes**

* The date-time expression is evaluated before the result is converted to the requested timezone.
* The `local` timezone refers to the timezone of the computing environment in which the AnyLog node is running.
* Invalid timezone names or date-time expressions result in an error.
* The command is particularly useful in scripts, scheduled processes, and dynamically constructing time-based SQL queries.
* To retrieve the node's configured timezone and current local date and time, use the `get timezone info` command.

### Get access

The `get access` command checks whether a specified file or directory exists
and determines the access permissions available to the AnyLog process on
the current node.

**Usage**:
```
get access [file or directory path]
```

The path can be specified explicitly or referenced using a key maintained in the node's dictionary.

**Examples**:
```
get access /home/anylog/data
get access !archive_dir
get access !prep_dir
```

**Example reply**:
```
Exits Read  Write Exec
True  True  True  False
```

---

## Set command

The ***set*** command allows setting variables and configuration parameters.

| Option | Explanation |
|---|---|
| `set node name [node name]` | Declare the node name. The name appears on the local CLI. |
| `set query mode` | Setting execution instructions for issued queries. |
| `set query log on/off` | Enable/Disable a log to record the executed queries. |
| `set query log profile [n] seconds` | Applying the Query Log to queries with execution time higher than the threshold. |
| `set rest log on/off` | Enable/Disable a log to record the processed REST commands. Retrieved with `get rest log`. |
| `set debug [on/off]` | Displays the executed commands processed in scripts. |
| `set mqtt debug [on/off]` | Displays the MQTT messages and their processing status. |
| `set debug interactive` | Waits for the user interactive command `next` to move to the next command. |
| `set threads pool [n]` | Creates a pool of worker threads that distributes query processing to multiple threads. |
| `set echo queue [on/off]` | Creates a queue to contain echo commands and messages. |
| `set authentication [on/off]` | Enable / Disable user and message authentication. Default value is ON. |
| `set encryption [on/off]` | Enable / Disable encryption of TCP messages. Default value is OFF. |
| `set compression [on/off]` | Enable / Disable compression of data messages. Default value is OFF. |
| `set local password = [password]` | Password to protect sensitive information kept on the node (private keys, user passwords). |
| `set private password = [password] [in file]` | Password of the private key, with an optional [in file] to keep an encrypted copy on the filesystem. |
| `set anylog home [absolute path]` | Declare a path to the AnyLog data files. |
| `set traceback [on/off]` | Print the code path with every call to the error log. |
| `set reply ip = [ip]` | Set the IP address for a reply message. |
| `set self ip = [ip]` | Set the IP address when the sender and receiver are the same node. |
| `set consumer mode = [mode]` | Change the consumer mode of operation: `active` or `suspend`. |
| `set rest timeout [time and time-unit]` | Sets a time limit for a REST reply. If limit is 0, the process waits without timeout. |
| `set data distribution where ...` | Define how data is distributed to the storage nodes — see [below](#set-data-distribution). |
| `set streaming condition` | Declare a condition on streaming data. |
| `set output table width [table width]` | Configure the display width of a table in a report. |
| `set internal ip with [interface_name]` | Set the node's internal IP address based on a network interface (NIC). |

### Set node name

Declare the node name. The name appears on the CLI prompt.
Example:
```anylog
set node name Operator_3
```
The CLI prompt will appear as:
```anylog
AL Operator_3 >
```
Whereas **AL** stands for AnyLog and **Operator_3** is the assigned name.

Use the following command to reset the node name:
```anylog
set node name ""
```

### Set query mode

The query mode sets a cap on query execution at the Operator Node by setting a limit on execution time, data volume transferred, or both.

| Param | Explanation |
|---|---|
| `timeout` | Limit execution on each server by the provided time limit. |
| `max_volume` | Limit data volume returned by each participating operator. |
| `send_mode` | `all` returns an error if any participating server is not connected; `any` sends the query only to connected servers. Default is `all`. |
| `reply_mode` | `all` returns an error if any participating server did not reply after timeout; `any` returns results using the available data after timeout. Default is `all`. |

### Set data distribution

Define the destination of data based on the database and table assigned to the data. Force a publisher to a defined distribution of the data.

Usage:
```anylog
set data distribution where dbms = [dbms_name] and table = [table_name] and dest = [ip:port]
```
- `dbms` — the database associated with the data
- `table` — the table associated with the data
- `dest` — the destination ip and port (one or more)

Example:
```anylog
set data distribution where dbms = lsl_demo and table = * and dest = 10.12.32.148:2048 and dest = 10.181.231.18:2048
```

Removal of an existing distribution is done by adding `remove = true`:
```anylog
set data distribution where dbms = [dbms_name] and table = [table_name] and remove = true
```
Example:
```anylog
set data distribution where dbms = lsl_demo and table = ping_sensor and remove = true
```

View the distribution definitions using the command:
```anylog
get publisher distribution
```

---

## Reset command

The ***reset*** command allows resetting variables and configuration parameters.

| Option | Explanation |
|---|---|
| `reset [event/error/file/query] log` | Deletes the log entries in the specified file. |
| `reset query timer` | Reset the query timer. |
| `reset echo queue` | Reset the queue. |
| `reset echo queue where size = [n]` | Resets the queue and sets its size to maintain the last n messages (1–100). |
| `reset reply IP` | Identify a reply IP to be used by the replying node. |
| `reset self IP` | Identify an IP to be used when sender and receiver are the same node. |
| `reset streaming conditions` | Remove one or more streaming conditions. |

---

## Data monitoring

### get rows count

Lists tables and their row counts across local databases:

```anylog
get rows count
get rows count where dbms = my_dbms
get rows count where dbms = my_dbms and table = my_table
get rows count where dbms = my_dbms and format = json
get rows count where dbms = my_dbms and table = my_table and group = table
```

- `group = table` — aggregates counts per table rather than per partition

### get data nodes

Lists all Operator nodes in the network and the tables each one hosts:

```anylog
get data nodes
```

### get operator

Returns data ingestion details for the local Operator service:

```anylog
get operator
get operator stat format = json
get operator inserts
get operator summary
get operator config
```

### Get servers

The ***get servers*** command returns information on the Operators hosting data.

Usage:
```anylog
get servers where company = [company name] and dbms = [dbms name] and table = [table name] bring [key string]
```
The ***where*** condition and ***bring*** keyword are optional. If ***where*** is used, the process is satisfied with
Operators associated with the company, dbms, and table values provided — if a value is omitted, an asterisk (`*`) is
assumed. The ***bring*** command determines the values retrieved from the policies; if omitted, the IP and Port of
the servers are retrieved.

Examples:
```anylog
get servers
get servers where dbms = lsl_demo and table = ping_sensor
get servers where company = anylog and dbms = lsl_demo and table = ping_sensor
get servers where company = anylog bring [operator][ip] : [operator][port] --- [operator][id]
```

---

## Resource monitoring

These commands require <a href="https://psutil.readthedocs.io/en/latest/" target="_blank">psutil</a> to be installed on
the node.

### Memory, CPU, disk

```anylog
get memory info             # RAM usage
get cpu info                # CPU details
get cpu temperature         # CPU temperature (if supported)
get ip list                 # all IP addresses on the node
get disk usage [path]       # disk usage at path
get disk free [path]        # free space at path
get disk total [path]       # total capacity at path
get disk percentage [path]  # usage as a percentage
```

### get os process

```anylog
get os process              # AnyLog process (same as get os process anylog)
get os process anylog       # CPU and memory for the AnyLog process
get os process [pid]        # info for a specific PID
get os process all          # all processes (takes ~1 second for CPU measurement)
get os process list         # process names and PIDs
```

### get node info

Maps to psutil calls and returns structured system metrics. Values can be stored in a database table or sent to an
aggregator node.

```anylog
get node info cpu_percent
get node info cpu_times
get node info cpu_times_percent
get node info getloadavg
get node info swap_memory
get node info disk_io_counters
get node info disk_io_counters read_count
get node info net_io_counters
get node info net_io_counters bytes_recv
```

Store directly into a database table:
```anylog
get node info cpu_percent into dbms = monitor and table = cpu_percent
```

### Get pool info

A group of commands that provides statistical information on groups of threads leveraged by different processes.
Each returns, for each thread in the group, its current status and usage.

Usage:
```anylog
get [group name] pool where details = [true/false] and reset = [true/false]
```
* The ***where*** condition is optional.
* ***details*** provides additional details on the usage of each thread.
* ***reset***, if used, sets the pool statistics to 0.

Group names:

| Group Name | Usage |
|---|---|
| query | Threads supporting queries |
| operator | Threads supporting the operator process |
| rest | Threads supporting communications with applications |
| tcp | Threads supporting communications with network peers |
| msg | Threads supporting the message broker functionality |

Example 1:
```anylog
get tcp pool
```
returns:
```anylog
TCP Pool with 6 threads: [1, 1, 0, 0, 0, 0]
```
Meaning 2 of the 6 threads are busy, 4 are at rest.

Example 2:
```anylog
get query pool where details = true
```
Lists the threads and, for each thread: Status (0 = at rest, 1 = busy), Calls (number of times the thread was called), and Percentage of usage.

### Get DNS name

Returns the name assigned to an IP address using the Domain Name System (DNS).

Usage:
```anylog
get dns name where ip = [local or external ip]
```
If IP is not provided, the node's external (global) IP is used and the global DNS is returned.

Examples:
```anylog
get dns name
get dns name where ip = 24.5.219.50:7849
get dns name where ip = !ip
get dns name where ip = !external_ip
```

By default, the local dictionary assigns IPs and DNS values to the following keys:

| Key | Value |
|---|---|
| ip | The local ip value |
| external_ip | The global ip value |
| dns | The local DNS |
| external_dns | The global DNS |

The following commands can use IP values or DNS names interchangeably: `run tcp server`, `run rest server`, `run message broker`.

---

## Continuous monitoring

`continuous` repeats one or more monitoring commands on a fixed interval. Press any key to stop.

```anylog
continuous [seconds] [command1], [command2], ...
```

| Command | Description |
|---|---|
| `cpu` | System CPU usage |
| `cpu anylog` | AnyLog process CPU usage |
| `cpu [process]` | Named process CPU usage |
| `get cpu usage` | Per-CPU breakdown |
| `get operator` | Operator status |
| `get operator summary` | Operator summary |
| `get streaming` | Streaming buffer status |
| `get query pool` | Query thread pool |
| `get operator pool` | Operator thread pool |
| `get rest pool` | REST thread pool |
| `get tcp pool` | TCP thread pool |
| `get msg pool` | Message broker thread pool |

Examples:
```anylog
continuous cpu, cpu anylog, get operator summary, get streaming

continuous 10 run client () sql my_dbms select max(timestamp), count(*) from my_table where timestamp >= NOW() - 5 minutes
```

---

## Aggregator node

An aggregator node collects status pushed from multiple nodes and provides a unified view — without requiring a database.

### On each monitored node (via scheduler):

```anylog
schedule name = node_status and time = 15 seconds task node_status = get status where format = json
schedule name = monitor_node and time = 15 seconds task run client [aggregator_ip:port] monitor Nodes where info = !node_status
```

### On the aggregator node:

```anylog
get monitored              # list all monitored topics
get monitored Nodes        # status per node for topic 'Nodes'
reset monitored Nodes      # clear the node list for a topic
```

### monitor command

```anylog
monitor [topic] where ip = [node-ip] and name = [node-name] and info = [json-struct]
```

Example:
```anylog
monitor operators where ip = 127.0.0.1 and name = dmc-usa and info = {"total events": 1000, "events per second": 10}
```

---

## Security and encryption

| Option | Information provided |
|---|---|
| `get public key` | The node's public key. |
| `get public key using keys_file = [file name]` | Retrieves the public key from the specified file. |
| `get permissions` | The permissions for the current node using the node's public key. |
| `get permissions for member [member id]` | The permissions for the member identified by its public key. |
| `get authentication` | Returns ON or OFF depending on the current status. |
| `get encryption` | Returns ON or OFF depending on the current status. |
| `get compression` | Returns ON or OFF depending on the current status. |

---

## Other useful get commands

```anylog
get synchronizer            # blockchain sync status
get metadata version         # current metadata version ID
get scheduler                # scheduler status
get scheduler 1              # specific scheduler status
get streaming                # streaming buffer status and thresholds
get rest server info         # REST service configuration
get rest calls                # REST request statistics
get local broker              # message broker status
get msg clients                # active message client subscriptions
get blobs archiver             # blobs archiver status
get distributor                 # HA distributor status
get consumer                    # HA consumer status
get publisher                   # publisher status
get network info                # network-level info
get version                      # AnyLog version
get databases                    # connected local databases
get tables where dbms = [dbms]   # tables in a database
get columns where dbms = [dbms] and table = [table]  # columns in a table
get threads                      # threads executing user scripts
get hostname                     # name assigned to the node
get git [version/info] [path]    # git commit info for the AnyLog-Network directory
get queries time                 # query execution time statistics (set query log profile [n] seconds)
get watch directories            # list of watch directories on the node
get metadata info                # summary info on the metadata: version and time since last update
get database size [database name]  # size of the named database in bytes
get node id                      # unique identifier of the node
get hardware id                  # unique identifier of the hardware
get mcp status                   # info on the MCP clients connected to the node
get node resources               # info on resources available to the node
get installed packages           # list of installed Python packages
```

For the commands to test connectivity and validate node/network health (`test node`, `test network`, `test process`, etc.),
see [Test & Network Validation](06-%20Test%20&%20Node%20Status.md).
