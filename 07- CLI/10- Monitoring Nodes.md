# Node Monitoring

AnyLog provides a comprehensive set of monitoring commands to gain insight
into the operational status, computing resources, resource utilization,
network connectivity, and services running on a node.

Monitoring capabilities include:

* Monitoring individual nodes and distributed AnyLog networks.
* Monitoring hardware resources and operating system processes.
* Monitoring AnyLog services, data ingestion, and thread pools.
* Continuous visualization of resource utilization and service activity.
* Customizing the monitoring information returned by each node.
* Collecting and maintaining historical monitoring data in database tables.
* Making monitoring information available to dashboards, applications,
  AI models, and agents.

Monitoring commands can be issued locally or to peer nodes using the
`run client` command. Users can also leverage the scheduler to periodically
collect monitoring information and maintain historical monitoring data.

Please review [Southbound Monitoring](../04-%20Southbound%20Interfaces/05-%20Monitoring)
for further details on node, Docker, and Syslog monitoring.

### Monitoring commands

| Command | Description |
| --- | --- |
| [`get status`](#get-node-status) | Returns the operational status of the node, including user-defined monitoring information. |
| [`get node resources`](#get-node-resources) | Returns detailed information about the operating system, CPU, memory, and disk resources. |
| [`get stats`](#get-stats) | Returns operational statistics for AnyLog services. |
| [`get node info`](#get-node-info) | Returns operating system and hardware monitoring information. |
| [`get cpu info`](#get-cpu-info) | Returns the number of physical and logical CPU cores. |
| [`get cpu usage`](#get-cpu-usage) | Returns CPU utilization for each logical core and the average utilization. |
| [`get cpu temperature`](#get-cpu-temperature) | Returns temperature information from available hardware sensors. |
| [`get memory info`](#get-memory-info) | Returns physical memory availability and utilization. |
| [`get disk`](#get-disk) | Returns disk capacity, utilization, and available space. |
| [`get access`](#get-access) | Tests file and directory existence and access permissions. |
| [`get os process`](#get-os-process) | Returns CPU, memory, and status information for operating system processes. |
| [`get ip list`](#get-ip-list) | Returns IPv4 and IPv6 addresses associated with network interfaces. |
| [`get machine connections`](#get-machine-connections) | Returns socket connections and associated process information. |
| [`get operator`](#continuous-monitoring-of-anylog-services) | Returns Operator service activity. |
| [`get operator summary`](#continuous-monitoring-of-anylog-services) | Returns summarized Operator statistics. |
| [`get streaming`](#continuous-monitoring-of-anylog-services) | Returns streaming data activity. |
| [`get operator pool`](#continuous-monitoring-of-anylog-services) | Returns Operator thread pool information. |
| [`get query pool`](#continuous-monitoring-of-anylog-services) | Returns query thread pool information. |
| [`get rest pool`](#continuous-monitoring-of-anylog-services) | Returns REST thread pool information. |
| [`get tcp pool`](#continuous-monitoring-of-anylog-services) | Returns TCP thread pool information. |
| [`get msg pool`](#continuous-monitoring-of-anylog-services) | Returns message thread pool information. |
| [`get x pool`](#continuous-monitoring-of-anylog-services) | Returns X thread pool information. |
| [`continuous`](#continuous-monitoring) | Continuously executes monitoring commands and visualizes resource utilization and service activity. |

### Get node status

The `get status` command returns the operational status of an AnyLog node.

The command can be used to verify that a node is running and to retrieve
additional information about the node, including its uptime, profiling
status, and user-defined monitoring information.

**Usage**:
```anylog
get status
get status where format = [table | json]
get status where include = [dictionary key]
get status where format = [table | json] and include = [dictionary key]
```

**Examples**:
```anylog
get status
get status where format = table
get status where format = json
get status where format = json and include = !archive_dir and include = !ip
```

**Default reply**:
```
AnyLog@73.241.221.62:7448 running
```

If the node name was assigned using the `set node name` command, the reply
includes the assigned name.

If the node is running in profiling mode, the text reply also indicates
that profiling is active.

#### Structured node status

The `format` option allows users to retrieve node status information
in table or JSON format.

The returned information includes the following attributes:

| Attribute | Description |
| --- | --- |
| `assigned_name` | The assigned name of the node or its default identification. |
| `status` | The operational status of the node. |
| `profiling` | Indicates whether profiling is active. |
| `uptime` | The elapsed time since the recorded node start time, expressed in hours, minutes, and seconds. |

**Examples**:
```anylog
get status where format = table
get status where format = json
```

#### Extending the node status information

Users can extend the information returned by the `get status` command
by including values maintained in the node's dictionary.

Multiple `include` conditions can be specified, allowing users to
customize the monitoring information returned by the node.

**Example**:
```anylog
get status where format = json and include = !archive_dir and include = !ip
```

**Example reply**:
```json
{
    "assigned_name": "AnyLog@73.241.221.62:7448",
    "status": "running",
    "profiling": false,
    "uptime": "00:02:03",
    "archive_dir": "C:\\AnyLog-code\\AnyLog-Network\\data\\archive",
    "ip": "10.0.0.199"
}
```

Users can also leverage the scheduler to periodically collect monitoring
information and maintain the collected values in the node's dictionary.

For example, the scheduler can periodically execute the following
commands on the monitored node:

```anylog
cpu_percent = get node info cpu_percent
cpu_temperature = get cpu temperature
disk_free = get disk free .
disk_percentage = get disk percentage .
```

The monitored values can then be retrieved together with the standard
node status information:

```anylog
get status where format = json and include = !cpu_percent and include = !cpu_temperature and include = !disk_free and include = !disk_percentage
```

This functionality allows users to customize the monitoring information
returned by each node without modifying the node's software.

#### Monitoring the status of a peer node

The `get status` command can be issued to a peer node using the
`run client` command.

**Examples**:
```anylog
run client (10.0.0.78:7848) get status
run client (10.0.0.78:7848) get status where format = table
run client (10.0.0.78:7848) get status where format = json
```

To retrieve additional monitoring information maintained in the
dictionary of the peer node:

```anylog
run client (10.0.0.78:7848) get status where format = json and include = !!archive_dir and include = !!ip
```

The double exclamation mark (`!!`) indicates that the dictionary
reference is evaluated on the target node rather than on the node
issuing the command.

### Get node resources

The `get node resources` command returns detailed information about
the computing environment in which an AnyLog node is running,
including its operating system, processor, CPU cores, memory,
and disk resources.

The command can be used to monitor resource availability, evaluate
node capacity, identify resource constraints, and troubleshoot
individual nodes or groups of nodes across a distributed AnyLog network.

**Usage**:
```anylog
get node resources [where format = table | json]
```

The default reply format is a table.

**Returned information**:

| Property | Description |
| --- | --- |
| `ip` | The IP address associated with the node's `!ip` dictionary variable. |
| `system` | The operating system, such as Linux or Windows. |
| `version` | The operating system version. |
| `node` | The hostname of the machine. |
| `machine` | The machine architecture, such as x86_64 or ARM64. |
| `processor` | The processor type. |
| `physical_cores` | The number of physical CPU cores. |
| `logical_cores` | The number of logical CPU cores. |
| `memory_total` | Total physical memory. |
| `memory_available` | Memory available to applications without swapping, including reclaimable memory. |
| `memory_used` | Physical memory currently in use. |
| `memory_free` | Physical memory that is currently unused. |
| `disk_total` | Total capacity of the filesystem associated with the node's current working directory. |
| `disk_used` | Used disk space. |
| `disk_free` | Available disk space. |

When the table format is specified, memory and disk values are
expressed in MB, calculated using 1,048,576 bytes per unit.

When the JSON format is specified, memory and disk values are
returned in bytes.

Properties that cannot be retrieved are generally identified as
`Not Available`.

**Examples**:

Retrieve resource information from the local node:

```anylog
get node resources
```

Retrieve resource information in JSON format:

```anylog
get node resources where format = json
```

Assign the returned information to a dictionary key:

```anylog
node_resources = get node resources where format = json
```

Retrieve resource information from a peer node:

```anylog
run client (10.0.0.78:7848) get node resources where format = json
```

### Get stats

The `get stats` command provides operational statistics on services
enabled on the node, such as the Operator and Publisher services.

The command provides insight into service availability, operational
time, processing rates, data ingestion, and processing errors.

**Usage**:
```anylog
get stats where service = [service type] [and topic = [topic]] [and format = json]
```

**Examples**:
```anylog
get stats where service = operator
get stats where service = operator and topic = inserts
get stats where service = publisher and topic = files
get stats where service = operator and topic = summary and format = json
get stats where service = publisher and topic = summary and format = json
```

**Example output**:
```
AL > get stats where service = operator

Stats: OPERATOR SUMMARY
Node name                                Status Operational time Processing time Elapsed time New rows Total rows New errors Total errors Avg. rows/sec
----------------------------------------|------|----------------|---------------|------------|--------|----------|----------|------------|-------------|
power-plant-operator1@172.105.6.90:32148|Active|176:56:09       |176:56:09      |00:00:28    |      62|   473,798|         0|           1|         0.74|
```

### Get node info

The `get node info` command provides access to operating system and
hardware monitoring information using the
[psutil library](https://psutil.readthedocs.io/en/latest/).

The command can return the complete set of values associated with a
monitoring function or a specific attribute returned by that function.

**Usage**:
```anylog
get node info [monitored function]
get node info [monitored function] [attribute name]
```

**Supported monitoring functions**:

| Function | Description |
| --- | --- |
| `cpu_percent` | System-wide CPU utilization as a percentage. |
| `cpu_times` | Time spent by the CPU in different execution modes, expressed in seconds. |
| `cpu_times_percent` | CPU utilization percentages by execution mode. |
| `getloadavg` | Average system load over the last 1, 5, and 15 minutes. |
| `swap_memory` | System swap memory statistics. |
| `disk_io_counters` | System-wide disk I/O statistics. |
| `net_io_counters` | System-wide network I/O statistics. |

The availability of individual monitoring functions and attributes
depends on the operating system and the installed version of `psutil`.

**Examples**:
```anylog
AL > get node info cpu_percent
8.6

AL > get node info net_io_counters bytes_recv
33476307972
```

#### CPU statistics

```anylog
get node info cpu_percent
get node info cpu_times
get node info cpu_times user
get node info cpu_times_percent
get node info cpu_times_percent idle
get node info getloadavg
```

#### Swap memory statistics

```anylog
get node info swap_memory
get node info swap_memory total
get node info swap_memory used
get node info swap_memory free
get node info swap_memory percent
```

#### Disk I/O statistics

```anylog
get node info disk_io_counters
get node info disk_io_counters read_count
get node info disk_io_counters write_count
get node info disk_io_counters read_bytes
get node info disk_io_counters write_bytes
```

#### Network I/O statistics

```anylog
get node info net_io_counters
get node info net_io_counters bytes_sent
get node info net_io_counters bytes_recv
get node info net_io_counters packets_sent
get node info net_io_counters packets_recv
```

#### Assigning monitoring information to dictionary keys

The information returned by the `get node info` command can be
assigned to dictionary keys.

**Examples**:
```anylog
cpu_percent = get node info cpu_percent
bytes_received = get node info net_io_counters bytes_recv
bytes_sent = get node info net_io_counters bytes_sent
swap_percent = get node info swap_memory percent
```

These values can be periodically updated using the scheduler and
retrieved using the `get status` command.

#### Storing monitoring information in database tables

Monitoring information can be streamed into database tables managed
by AnyLog.

By combining this functionality with the scheduler, users can maintain
historical monitoring data, analyze resource utilization over time,
identify trends, and query monitoring information across distributed nodes.

**Usage**:
```anylog
get node info [monitored function] into dbms = [database name] and table = [table name]
```

**Examples**:
```anylog
get node info cpu_percent into dbms = monitor and table = cpu_percent
get node info cpu_times into dbms = monitor and table = cpu_times
get node info cpu_times_percent into dbms = monitor and table = cpu_times_percent
get node info disk_io_counters into dbms = monitor and table = disk_counters
get node info net_io_counters into dbms = monitor and table = network_counters
get node info swap_memory into dbms = monitor and table = swap_memory
```

Each collected record includes a UTC timestamp.

When the monitored function returns a single floating-point value,
the generated record includes the `timestamp` and `value` attributes.

For example, a CPU utilization record may have the following structure:

```json
{
    "timestamp": "2026-11-27T18:30:00.000Z",
    "value": 8.6
}
```

When the monitored function returns a named tuple containing multiple
attributes, each attribute is included as a separate field in the
generated JSON record.

For example, a network monitoring record may have the following structure:

```json
{
    "timestamp": "2026-11-27T18:30:00.000Z",
    "bytes_sent": 125000,
    "bytes_recv": 250000,
    "packets_sent": 1200,
    "packets_recv": 2400,
    "errin": 0,
    "errout": 0,
    "dropin": 0,
    "dropout": 0
}
```

The generated records are processed using AnyLog's streaming mechanism.

**Requirements and limitations**:

* The `prep_dir`, `watch_dir`, and `err_dir` dictionary variables
  must be configured.
* The monitored function must return a floating-point value or a
  named tuple containing the monitored attributes.
* The `into` clause operates on the complete result of the monitored
  function rather than an individual attribute.
* The `getloadavg` function returns a regular tuple and is not
  supported with the `into` clause.

### CPU monitoring

AnyLog provides commands to retrieve CPU configuration, CPU utilization,
and temperature information.

#### Get CPU info

The `get cpu info` command returns the number of physical and logical
CPU cores available on the machine.

**Usage**:
```anylog
get cpu info
```

**Example output**:
```
Physical Cores: 8
Logical Cores:  16
```

#### Get CPU usage

The `get cpu usage` command returns the CPU utilization percentage for
each logical CPU core, as well as the average utilization across all cores.

**Usage**:
```anylog
get cpu usage [where format = table | json]
```

The default reply format is a table.

**Examples**:
```anylog
get cpu usage
get cpu usage where format = json
```

**Example table output**:
```
Core 1  Core 2  Core 3  Core 4  Average
------  ------  ------  ------  -------
12.5    8.0     15.0    4.5     10.0
```

**Example JSON output**:
```json
{
    "Core 1": 12.5,
    "Core 2": 8.0,
    "Core 3": 15.0,
    "Core 4": 4.5,
    "Average": 10.0
}
```

The returned information can also be assigned to a dictionary key:

```anylog
cpu_usage = get cpu usage where format = json
```

#### Get CPU temperature

The `get cpu temperature` command returns temperature information
provided by the hardware sensors available on the machine.

**Usage**:
```anylog
get cpu temperature
```

The returned information may include:

* Sensor names and labels.
* Current temperatures.
* High temperature thresholds.
* Critical temperature thresholds.

Temperature values are expressed in degrees Celsius.

The availability of temperature information depends on the operating
system, hardware, and supported sensors.

The command may return an empty sensor collection if no temperature
sensors are available to the monitoring library.

The returned information can also be maintained in the node's dictionary:

```anylog
cpu_temperature = get cpu temperature
```

### Get memory info

The `get memory info` command returns information about physical
memory availability and utilization on the machine.

**Usage**:
```anylog
get memory info
```

**Returned information**:

| Attribute | Description |
| --- | --- |
| `Total` | Total physical memory. |
| `Available` | Memory available to applications without swapping, including reclaimable memory. |
| `Used` | Physical memory currently in use. |
| `Free` | Physical memory that is currently unused. |

**Example output**:
```
Total:     32,768MB
Available: 24,576MB
Used:       8,192MB
Free:      16,384MB
```

Memory values are expressed in MB, calculated using 1,048,576 bytes
per unit.

Additional information about swap memory can be retrieved using:

```anylog
get node info swap_memory
```

Physical memory information in JSON format can be retrieved using:

```anylog
get node resources where format = json
```

### Get disk

The `get disk` command provides information about the filesystem
associated with a specified path.

**Usage**:
```anylog
get disk [usage | free | total | used | percentage] [path]
```

**Supported options**:

| Option | Description |
| --- | --- |
| `usage` | Returns disk usage information. |
| `free` | Returns available disk space. |
| `total` | Returns total disk capacity. |
| `used` | Returns used disk space. |
| `percentage` | Returns disk utilization as a percentage. |

A path is required. Use `.` to reference the filesystem associated
with the node's current working directory.

The path can also reference a directory maintained in the node's
dictionary.

**Examples**:
```anylog
AL > get disk percentage .
14.93
```

```anylog
get disk usage .
get disk free .
get disk total .
get disk used .
get disk percentage !archive_dir
get disk free !watch_dir
get disk free d:\
```

Disk monitoring information can be maintained in the node's dictionary:

```anylog
disk_free = get disk free .
disk_percentage = get disk percentage .
```

These values can be periodically updated using the scheduler and
retrieved using the `get status` command.

Disk I/O statistics can be retrieved using:

```anylog
get node info disk_io_counters
```

### Get access

The `get access` command checks whether a specified file or directory
exists and determines the access permissions available to the AnyLog
process on the current node.

**Usage**:
```anylog
get access [file or directory path]
```

The path can be specified explicitly or referenced using a key
maintained in the node's dictionary.

**Examples**:
```anylog
get access /home/anylog/data
get access !archive_dir
get access !prep_dir
get access !watch_dir
get access !err_dir
```

**Returned information**:

| Attribute | Description |
| --- | --- |
| `Exists` | Indicates whether the specified file or directory exists. |
| `Read` | Indicates whether read access is available. |
| `Write` | Indicates whether write access is available. |
| `Exec` | Indicates whether execution access is available for a file or traversal access for a directory. |

Each attribute returns `True` or `False`.

The command is useful for validating directory configurations,
troubleshooting file access issues, and verifying that the AnyLog
process has the required permissions to access its configured directories.

The command can also be issued to a peer node:

```anylog
run client (10.0.0.78:7848) get access !!archive_dir
```

### Get OS process

The `get os process` command provides information about operating
system processes, including the AnyLog process.

Users can monitor CPU utilization, virtual memory consumption,
and the operational status of individual processes or all processes
running on the machine.

**Usage**:
```anylog
get os process [anylog | all | list | process ID]
```

**Supported options**:

| Option | Description |
| --- | --- |
| No option | Returns information about the current AnyLog process. |
| `anylog` | Returns information about the current AnyLog process. |
| `all` | Returns detailed information about operating system processes. |
| `list` | Returns a list of processes, including their names, process IDs, and status. |
| Process ID | Returns detailed information about the process associated with the specified ID. |

**Examples**:
```anylog
get os process
get os process anylog
get os process all
get os process list
get os process 1234
```

**Returned information**:

| Attribute | Description |
| --- | --- |
| `ID` | The operating system process ID. |
| `Name` | The process name. |
| `Memory (MB)` | Virtual memory size associated with the process. |
| `CPU (%)` | CPU utilization as a percentage of the machine's total CPU capacity. |
| `Status` | The operating system status of the process. |

CPU utilization is measured over a one-second interval and normalized
by the number of logical CPU cores.

For example, on a machine with eight logical CPU cores, a process
fully utilizing one core reports approximately 12.5% CPU utilization.

Memory values represent virtual memory size rather than the amount
of physical memory currently occupied by the process.

The `list` option provides a lightweight alternative when only process
names, IDs, and status are required.

Retrieving detailed information for all processes may take a significant
amount of time because CPU utilization is measured individually for
each process.

Access to process information depends on operating system permissions.

### Network monitoring

AnyLog provides commands to monitor network interfaces, IP addresses,
socket connections, and network traffic.

#### Get IP list

The `get ip list` command returns the IPv4 and IPv6 addresses associated
with the network interfaces available on the machine.

**Usage**:
```anylog
get ip list
```

**Returned information**:

| Attribute | Description |
| --- | --- |
| `Family` | The IP address family, IPv4 or IPv6. |
| `Interface` | The name of the network interface. |
| `Address` | The IP address associated with the interface. |

**Example output**:
```
Family  Interface  Address
------  ---------  -------------
IPv4    eth0       192.168.1.100
IPv4    lo         127.0.0.1
IPv6    lo         ::1
```

#### Get machine connections

The `get machine connections` command returns information about
IPv4 and IPv6 socket connections on the machine.

The command can return all accessible connections or filter the
connections by a specific local port.

**Usage**:
```anylog
get machine connections [where port = [port number]]
```

**Examples**:
```anylog
get machine connections
get machine connections where port = 7848
get machine connections where port = 7850
```

**Returned information**:

| Attribute | Description |
| --- | --- |
| `FD` | The socket file descriptor, when available. |
| `Family` | The socket address family. |
| `Type` | The socket type, such as TCP or UDP. |
| `Local Address` | The local IP address and port. |
| `Remote Address` | The remote IP address and port, when applicable. |
| `Status` | The connection status, when applicable. |
| `PID` | The process ID associated with the socket, when available. |

The command is useful for:

* Identifying processes associated with specific ports.
* Identifying listening sockets.
* Troubleshooting network connectivity.
* Monitoring connections established by services running on the machine.

The visibility of socket and process information depends on operating
system permissions.

#### Network traffic statistics

System-wide network traffic statistics can be retrieved using the
`get node info` command.

**Examples**:
```anylog
get node info net_io_counters
get node info net_io_counters bytes_sent
get node info net_io_counters bytes_recv
get node info net_io_counters packets_sent
get node info net_io_counters packets_recv
```

The returned values are cumulative counters rather than instantaneous
network transfer rates.

Network traffic statistics can also be streamed into a database table
for historical analysis:

```anylog
get node info net_io_counters into dbms = monitor and table = network_counters
```

### Continuous monitoring

The `continuous` command provides continuous monitoring of node
resources, operating system processes, and AnyLog services directly
from the CLI.

The command periodically executes monitoring operations and refreshes
the displayed information, allowing users to observe changes in resource
utilization and service activity in real time.

**Usage**:
```anylog
continuous [interval in seconds] [command]
```

The default monitoring interval is 5 seconds.

The specified interval determines the waiting time between monitoring
cycles. The time required to execute the monitoring commands is
additional to the specified interval.

Continuous monitoring runs in a dedicated thread and is terminated
by pressing Enter.

Only one continuous monitoring session is intended to be active
on a node at a time.

#### Continuous CPU and memory monitoring

The `cpu` option provides a continuously updated view of CPU
utilization and memory usage.

**Usage**:
```anylog
continuous [interval in seconds] cpu [process name]
```

**Examples**:

Monitor overall CPU and physical memory utilization:

```anylog
continuous cpu
```

Monitor CPU and memory utilization of the AnyLog process:

```anylog
continuous cpu anylog
```

Monitor processes whose names begin with a specified string:

```anylog
continuous cpu postgres
```

Monitor Python processes:

```anylog
continuous cpu python
```

Update the displayed information every 10 seconds:

```anylog
continuous 10 cpu anylog
```

**Example output**:
```
Total           CPU:  18.50%  Memory:  8,245.00MB  [=========                                         ]
AnyLog          CPU:   5.20%  Memory:  1,024.00MB  [==                                                ]
Postgres (4)    CPU:   8.40%  Memory:  2,048.00MB  [====                                              ]
```

When monitoring processes by name, the displayed information includes
the number of matching processes and their combined CPU and virtual
memory utilization.

CPU utilization is normalized by the number of logical CPU cores.

When monitoring the entire machine, memory usage represents used
physical memory. When monitoring individual processes or groups of
processes, memory usage represents virtual memory size.

#### Continuous monitoring of AnyLog services

The following commands support continuous visualization:

| Command | Description |
| --- | --- |
| `get operator` | Monitors Operator service activity. |
| `get operator summary` | Monitors summarized Operator statistics. |
| `get streaming` | Monitors streaming data activity. |
| `get operator pool` | Monitors the Operator thread pool. |
| `get query pool` | Monitors the query thread pool. |
| `get rest pool` | Monitors the REST thread pool. |
| `get tcp pool` | Monitors the TCP thread pool. |
| `get msg pool` | Monitors the message thread pool. |
| `get x pool` | Monitors the X thread pool. |
| `get cpu usage` | Monitors CPU utilization across individual logical cores. |

**Examples**:
```anylog
continuous get operator
continuous get operator summary
continuous get streaming
continuous get operator pool
continuous get query pool
continuous get rest pool
continuous 10 get cpu usage
```

#### Monitoring multiple resources and services

Multiple supported visualization commands can be specified in a
single `continuous` command by separating the commands with commas.

**Usage**:
```anylog
continuous [interval in seconds] [command 1], [command 2], [command 3]
```

**Examples**:

Monitor overall resource utilization and the AnyLog process:

```anylog
continuous cpu, cpu anylog
```

Monitor overall resource utilization, AnyLog, and PostgreSQL:

```anylog
continuous cpu, cpu anylog, cpu postgres
```

Monitor resource utilization and Operator service activity:

```anylog
continuous cpu anylog, get operator summary
```

Monitor data ingestion and streaming activity:

```anylog
continuous get operator, get streaming
```

Monitor CPU utilization and thread pool activity:

```anylog
continuous 10 cpu, cpu anylog, get query pool
```

Monitor multiple services and resources:

```anylog
continuous 5 cpu, get operator summary, get streaming, get rest pool
```

This functionality allows users to correlate resource utilization
with AnyLog service activity, identify processing bottlenecks,
and troubleshoot resource constraints.

#### Continuous execution of CLI commands

The `continuous` command can also periodically execute a single CLI
command that is not part of the predefined visualization commands.

**Examples**:
```anylog
continuous 10 get node resources
continuous 5 get status
continuous 10 get disk percentage .
continuous 10 get node info cpu_percent
continuous 30 get stats where service = operator
continuous 10 get machine connections where port = 7848
```

Unlike the predefined visualization commands, these commands produce
regular CLI output rather than refreshing a dedicated visualization.

Only the predefined visualization commands can be combined using
comma-separated syntax.

### Monitoring distributed nodes

AnyLog's networking capabilities allow users to monitor distributed
nodes without requiring a centralized monitoring server.

Monitoring commands can be issued to peer nodes using the
`run client` command.

**Examples**:
```anylog
run client (10.0.0.78:7848) get status
run client (10.0.0.78:7848) get node resources where format = json
run client (10.0.0.78:7848) get cpu usage where format = json
run client (10.0.0.78:7848) get memory info
run client (10.0.0.78:7848) get node info cpu_percent
run client (10.0.0.78:7848) get machine connections
```

When a monitoring command references a dictionary key maintained on
the target node, use a double exclamation mark (`!!`) to defer the
evaluation of the dictionary reference to the target node.

**Examples**:
```anylog
run client (10.0.0.78:7848) get disk free !!archive_dir
run client (10.0.0.78:7848) get access !!watch_dir
```

#### Maintaining distributed historical monitoring data

Each node can be configured to periodically collect and store its own
monitoring information in local database tables.

For example, the scheduler can periodically execute the following
commands on each monitored node:

```anylog
get node info cpu_percent into dbms = monitor and table = cpu_percent
get node info cpu_times into dbms = monitor and table = cpu_times
get node info swap_memory into dbms = monitor and table = swap_memory
get node info disk_io_counters into dbms = monitor and table = disk_counters
get node info net_io_counters into dbms = monitor and table = network_counters
```

Using AnyLog's distributed SQL capabilities, users and applications
can query monitoring information across multiple nodes without
centralizing the monitoring data.

**Example queries**:
```sql
SELECT * FROM monitor.cpu_percent;
SELECT * FROM monitor.disk_counters;
SELECT * FROM monitor.network_counters;
```

The monitoring data remains distributed across the nodes that
collect and manage it, while AnyLog provides unified access to
the information.

This approach enables:

* Real-time monitoring of individual nodes and distributed networks.
* Historical analysis of resource utilization.
* Comparison of resource utilization across nodes.
* Identification of resource constraints and operational anomalies.
* Integration with dashboards and visualization tools.
* AI-driven analysis of operational and monitoring information.
* Monitoring without moving data to a centralized monitoring server.

### Monitoring requirements and considerations

Many of the hardware and operating system monitoring commands rely
on the [psutil library](https://psutil.readthedocs.io/en/latest/).

The availability of specific monitoring functions depends on:

* The operating system.
* The underlying hardware.
* The installed version of the monitoring library.
* Permissions available to the AnyLog process.
* The environment in which AnyLog is deployed.

When AnyLog is deployed in a container, the visibility of operating
system resources, network interfaces, hardware sensors, and processes
may depend on the container configuration.

Memory and disk values labeled as MB in the monitoring output are
calculated using 1,048,576 bytes per unit (technically MiB).

Continuous monitoring is intended for interactive CLI monitoring.
For unattended monitoring, periodic data collection, and historical
analysis, use the scheduler in combination with dictionary assignments
or the streaming of monitoring information into database tables.