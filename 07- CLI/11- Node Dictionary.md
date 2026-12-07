# The Node Dictionary

Every AnyLog node maintains a local dictionary that associates keys with values.
When a node is initialized, predefined keys are assigned default values.
Additional keys and values can be defined through the node's startup configuration and runtime,
allowing users to customize the node's configuration and operational environment.
These values are available to commands, scripts, and processes when the node starts.

Users, scripts, and processes can create new keys, update existing values,
retrieve values, and delete assignments during node operation.

The node dictionary provides a mechanism for:

- Maintaining node configuration parameters.
- Defining default and configuration-specific values at startup.
- Sharing information between commands, scripts, and processes.
- Assigning command results to keys for subsequent processing.
- Maintaining runtime information and monitoring statistics.
- Referencing values dynamically when executing commands.
- Accessing node-specific information locally or remotely.
- Abstracting differences in hardware, operating systems, and node configurations.
- Executing identical commands across multiple nodes, regardless of their underlying infrastructure.

### Consistent Dictionary Keys Across Nodes

In a distributed AnyLog network, it is recommended to use consistent dictionary
key names across nodes, even when the values associated with these keys differ.

This approach decouples commands, scripts, monitoring services, and application
logic from the underlying hardware, operating system, and node-specific configuration.

For example, consider three nodes that use different storage devices and
operating systems. Each node defines the key `local_disk` with a value
representing its local storage location.

| Node | Operating System | Dictionary Assignment |
| --- | --- | --- |
| Node 1 | Windows | `local_disk = D:/` |
| Node 2 | Linux | `local_disk = /mnt/data` |
| Node 3 | Linux | `local_disk = /var/lib/anylog` |

The following command is issued from an orchestrating node to all three
destination nodes:

```anylog
run client (10.0.0.71:7848, 10.0.0.72:7848, 10.0.0.73:7848) get disk usage !!local_disk
```

The double exclamation point (`!!`) instructs AnyLog to resolve the
dictionary reference on each destination node rather than on the
orchestrating node.

Each destination node resolves `local_disk` using its own local dictionary
and returns the disk usage information associated with its configured
storage location.

| Prefix | Resolution |
| --- | --- |
| `!local_disk` | Resolved on the orchestrating node before the command is transmitted. |
| `!!local_disk` | Resolved independently on each destination node when the command is executed. |

The user or application issuing the command does not need to know which
operating system, storage device, or directory structure is used by each
destination node.

By maintaining consistent dictionary key names across the network,
users can execute identical commands across heterogeneous infrastructure,
decoupling application logic, monitoring, and orchestration from the
underlying hardware, operating systems, and node-specific configurations.

## Dictionary Commands

| Command | Description |
| --- | --- |
| `[key] = [value]` | Assign a value to a key. |
| `set [key] = [value]` | Assign a value using the `set` command. |
| `[key] = [command]` | Assign the result of a command to a key. |
| `[key] = ""` | Delete a key assignment. |
| `set [key] = ""` | Delete a key assignment using the `set` command. |
| `![key]` | Retrieve the value associated with a key. |
| `get ![key]` | Retrieve a value using the `get` command. |
| `get dictionary` | List all dictionary entries. |
| `get dictionary where format = json` | Return dictionary entries in JSON format. |
| `get dictionary [substring]` | List dictionary entries with matching key names. |
| `get env var` | List operating system environment variables. |
| `get env var where format = json` | Return environment variables in JSON format. |
| `$[variable]` | Reference an operating system environment variable. |

## Dictionary Initialization and Runtime Assignments

Dictionary values can be established during node initialization or dynamically
during node operation through:

- **Default assignments:** Predefined keys and default values provided by AnyLog.
- **Configuration-based assignments:** Values defined through the node's startup
  configuration to reflect its specific deployment environment.
- **Startup commands and scripts:** User-defined assignments executed as part
  of the node's startup process.
- **Dynamic runtime assignments:** Keys and values created, updated, or deleted
  during node operation by users, commands, scripts, scheduled tasks, and
  running processes, without requiring a node restart.

### Assignments at Startup

For example, the following assignments can be included in a startup script:

```anylog
local_disk = /mnt/data
site_name = Factory_1
temperature_threshold = 85
```

Once initialized, these values are available to commands, scripts, and processes
running on the node.

### Dynamic Assignments During Runtime

Dictionary entries can be created or updated dynamically during node operation.
Values can be assigned explicitly or derived from the results of AnyLog commands.

For example:

```anylog
temperature_threshold = 90
disk_free = get disk free !local_disk
disk_usage = get disk percentage !local_disk
cpu_usage = get cpu usage where format = json
current_time = get datetime utc now()
```

Runtime assignments allow users and processes to maintain operational state,
update configuration values, and share dynamically generated information
between commands, scripts, and processes.

Combined with the scheduler and the AnyLog Rule Engine, dictionary values can
be automatically updated to reflect changes in the node's operational
environment, resource utilization, and application-specific conditions.

The Rule Engine can assign and update dictionary values periodically or in
response to events and conditions. These values can subsequently be retrieved
by users, applications, and other processes through the CLI, REST interface,
or remote command execution.

For example, rules can maintain dictionary values representing:

- Current machine and equipment status.
- Resource utilization and system health.
- Calculated KPIs and aggregated operational metrics.
- Application-specific conditions and threshold violations.
- Results of periodic queries and data analysis.
- The date and time of the most recent event or operation.

This mechanism separates the logic responsible for collecting, processing,
and evaluating information from the applications consuming that information.
Applications can retrieve the latest assigned values without having to
execute the underlying queries, calculations, or rules themselves.

By maintaining consistent dictionary keys across multiple nodes, users and
applications can retrieve locally calculated values from distributed nodes
using identical commands, regardless of differences in their underlying
hardware, data sources, or processing logic.

This separation between configuration, runtime state, and execution logic
allows the same application logic to be deployed across multiple nodes,
with each node's dictionary providing the values relevant to its local
environment and current operational state.

Use the `get dictionary` command to view the dictionary entries available
on a node at any point during its operation, including default values,
startup assignments, and dynamically assigned runtime values.

## Assigning Values

Assigning a value to a dictionary key is done using the following syntax:

```anylog
[key] = [value]
```

Alternatively, use the `set` command:

```anylog
set [key] = [value]
```

If the key does not exist, a new entry is created. If the key already exists,
its associated value is replaced.

**Use the `set` command when the value being assigned is a string that
represents an AnyLog command or a command keyword.**

Without the `set` command, AnyLog may interpret the assigned value as a
command to execute rather than as a literal string.

For example, the following assignment is ignored because `get` is
interpreted as a command:

```anylog
keyword = get
```

Using the `set` command explicitly instructs AnyLog to treat the value
as a literal string:

```anylog
set keyword = get
```

The string `get` is assigned to the dictionary key `keyword`.

Similarly, to store a complete command string rather than execute the
command and assign its result, use:

```anylog
set monitoring_command = "get cpu usage"
```

In contrast, the following assignment executes the command and assigns
its result to the dictionary key:

```anylog
cpu_usage = get cpu usage
```

**Examples**

| Assignment | Behavior |
| --- | --- |
| `keyword = get` | Interprets `get` as a command; the assignment is ignored. |
| `set keyword = get` | Assigns the literal string `get`. |
| `set monitoring_command = get cpu usage` | Assigns the literal command string. |
| `cpu_usage = get cpu usage` | Executes the command and assigns its result. |
| `dbms_dir = D:\AnyLog-Code\AnyLog-Network\data\dbms` | assigns a directory path to the key `dbms_dir`. |


### Assigning Values from Other Dictionary Keys

A dictionary value can be referenced when assigning a value to another key.

**Example**

```anylog
local_storage = !dbms_dir
```

The value associated with `dbms_dir` is assigned to `local_storage`.

## Retrieving Values

To retrieve the value associated with a dictionary key, prefix the key name
with an exclamation point (`!`).

**Syntax**

```anylog
![key]
```

Alternatively, use the `get` command:

```anylog
get ![key]
```

**Examples**

```anylog
!dbms_dir
!site_name
!temperature_threshold
get !dbms_dir
```

The `get` command allows dictionary values to be retrieved through the CLI,
REST interface, and remote command execution.

## Referencing Dictionary Values in Commands

Dictionary values can be referenced as arguments in AnyLog commands.
This allows commands and scripts to operate using node-specific configuration
without embedding fixed values in the command text.

**Examples**

```anylog
get disk free !dbms_dir
get disk percentage !archive_dir
get access !watch_dir
get disk usage !local_disk
```

In these examples, the dictionary references are resolved to their associated
directory paths when the commands are executed.

This mechanism allows the same commands and scripts to be executed on
different nodes, even when the nodes are configured with different directory
paths or other configuration values.

Changes to dictionary values can be made independently of the commands and
scripts that reference them.

## Assigning Command Results to Dictionary Keys

The output of an AnyLog command that supports assignment can be assigned
to a dictionary key.

**Syntax**

```anylog
[key] = [command]
```

**Examples**

```anylog
disk_free = get disk free !dbms_dir
disk_percentage = get disk percentage !archive_dir
cpu_usage = get cpu usage where format = json
cpu_temperature = get cpu temperature
current_time = get datetime utc now()
```

The assigned values can subsequently be retrieved:

```anylog
!disk_free
!disk_percentage
!cpu_usage
!cpu_temperature
!current_time
```

AnyLog CLI commands generate string representations of their results.
Dictionary values can be cast to appropriate data types when required
by subsequent processing.

Assigning command results to dictionary keys is particularly useful when
combined with scheduled commands, allowing processes to periodically update
dictionary values with current operational information.

## Deleting Dictionary Entries

To delete an assignment, assign an empty string to the key.

**Syntax**

```anylog
[key] = ""
```

Alternatively:

```anylog
set [key] = ""
```

**Examples**

```anylog
site_name = ""
set temperature_threshold = ""
```

### Retrieving Dictionary Values

To retrieve the value associated with a dictionary key, prefix the key
name with an exclamation point (`!`).

**Syntax**

```anylog
![key]
```

Alternatively, use the `get` command:

```anylog
get ![key]
```

**Examples**

```anylog
!local_disk
get !local_disk

!keyword
get !keyword
```

Both forms return the value associated with the specified dictionary key.

For example, if the following assignment was made:

```anylog
set keyword = get
```

Both `!keyword` and `get !keyword` return the string `get`.

The shorter form (`!key`) is convenient when working directly with the
interactive CLI, whereas the `get !key` form can also be used through
the REST interface and remote command execution.

To retrieve a dictionary value from a remote node, use the double
exclamation point (`!!`) to defer dictionary resolution to the
destination node:

```anylog
run client (10.0.0.71:7848) get !!local_disk
```

### Dictionary Value Conversion and Functions

Dictionary values can be converted to different data types or processed
by appending a function suffix to the dictionary key when referencing its value.

This functionality is particularly useful when processing command results,
performing calculations, evaluating conditions, processing JSON objects,
and analyzing responses from distributed nodes.

**Syntax**

```anylog
![key].[function]
```

The function is applied to the retrieved value without modifying the
original value maintained in the node dictionary.

The following functions are supported:

| Suffix | Returned Type | Description |
| --- | --- | --- |
| `.int` | Integer | Converts the value to an integer. |
| `.float` | Float | Converts the value to a floating-point number. |
| `.str` | String | Converts the value to a string. |
| `.bool` | Boolean | Returns `False` if the value is empty or equals `false`; otherwise, returns `True`. |
| `.len` | Integer | Returns the length of a string or the number of entries in a JSON object or list. |
| `.name` | String | Converts the value to lowercase and replaces spaces with underscores. |
| `.replies` | Integer | Returns the number of nodes that provided a non-empty response. |
| `.diff` | Integer | Returns the number of nodes that did not provide a non-empty response. |

#### Converting Dictionary Values to Data Types

AnyLog commands generally return their results as strings. When these results
are used in calculations or conditional expressions, the values can be
converted to the appropriate data types.

**Examples**

```anylog
temperature = 85
pressure = 12.75
machine_active = true

get !temperature.int
get !pressure.float
get !machine_active.bool
get !temperature.str
```

| Reference | Returned Value | Data Type |
| --- | --- | --- |
| `!temperature.int` | `85` | Integer |
| `!pressure.float` | `12.75` | Float |
| `!machine_active.bool` | `True` | Boolean |
| `!temperature.str` | `"85"` | String |

If a value cannot be converted to the requested data type, an empty
string is returned.

**Note:** The `.bool` function returns `False` only when the value is
empty or equals the lowercase string `false`. Other non-empty strings,
including `0` and `False`, return `True`.

#### Retrieving the Length of a Value

The `.len` function returns:

- The number of characters in a string.
- The number of entries in a non-empty JSON list.
- The number of keys in a non-empty JSON object.

**Examples**

```anylog
set company = AnyLog
set machines = ["machine_1", "machine_2", "machine_3"]
set machine_status = {"machine_1": "active", "machine_2": "idle"}

get !company.len
get !machines.len
get !machine_status.len
```

| Reference | Returned Value |
| --- | --- |
| `!company.len` | `6` |
| `!machines.len` | `3` |
| `!machine_status.len` | `2` |

#### Normalizing Names

The `.name` function converts a string to lowercase and replaces spaces
with underscores.

This function is useful when translating names obtained from external
systems into consistent identifiers, such as database names, table names,
asset names, and dictionary keys.

**Example**

```anylog
set machine_name = Production Line 1
get !machine_name.name
```

**Returned Value**

```text
production_line_1
```

#### Using the Dictionary for Node Monitoring

The node dictionary can be used to maintain operational information
that is periodically updated by monitoring commands.

**Examples**

```anylog
disk_free = get disk free !dbms_dir
disk_percentage = get disk percentage !dbms_dir
cpu_usage = get cpu usage where format = json
cpu_temperature = get cpu temperature
```

Using the scheduler, these commands can be executed periodically to
maintain current operational information in the node dictionary.

Selected dictionary values can also be included in the output of
the `get status` command:

```anylog
get status where format = json and include = !disk_free and include = !cpu_usage
```

This mechanism allows users to extend the information returned by the
`get status` command with application-specific and node-specific
monitoring information.

External monitoring applications can retrieve this information through
the REST interface or by issuing commands to remote nodes.

By maintaining consistent monitoring keys across nodes, applications can
retrieve operational information from multiple nodes using identical
commands, regardless of differences in their underlying infrastructure.

For example, each node can maintain the following dictionary keys:

| Key | Description |
| --- | --- |
| `disk_free` | Available disk space on the configured storage device. |
| `disk_percentage` | Disk utilization percentage. |
| `cpu_usage` | CPU utilization information. |
| `cpu_temperature` | Available hardware temperature information. |

Each node is responsible for collecting and maintaining its own operational
information, while monitoring applications use a consistent interface to
retrieve the information across the distributed network.

#### Analyzing Responses from Distributed Nodes

When a command is issued to multiple nodes, its results can be assigned
to a dictionary key and subsequently analyzed.

The `.replies` and `.diff` functions provide a mechanism to determine
how many nodes returned non-empty responses and how many did not.

For example:

```anylog
node_status = run client (10.0.0.71:7848, 10.0.0.72:7848, 10.0.0.73:7848) get status

get !node_status.len
get !node_status.replies
get !node_status.diff
```

| Reference | Description |
| --- | --- |
| `!node_status.len` | Total number of entries in the response object. |
| `!node_status.replies` | Number of entries containing a non-empty response. |
| `!node_status.diff` | Number of entries without a non-empty response. |

For example, assuming the response object contains entries for all three
destination nodes and only two nodes provided a response:

| Reference | Returned Value |
| --- | --- |
| `!node_status.len` | `3` |
| `!node_status.replies` | `2` |
| `!node_status.diff` | `1` |

These functions support both JSON objects and lists containing node-response
pairs.

The functions are particularly useful in distributed monitoring,
orchestration, and rule-based processing, where subsequent operations
may depend on the availability or responsiveness of distributed nodes.

Combined with the scheduler and the Rule Engine, applications can
periodically evaluate node responses and identify nodes that did not
provide a response.

**Note:** The `.diff` function counts entries without a response in the
returned object. It does not independently determine the number of
destination nodes that were originally targeted.

### Associating Peer Replies with a Dictionary Key

Users can issue commands to one or more target nodes using the `run client`
command or by assigning the CLI to one or more peer nodes.

Replies from the target nodes can be collected and stored in the local
dictionary of the orchestrating node. This allows users, scripts, applications,
and the Rule Engine to subsequently process and analyze the collected replies.

Two assignment formats are supported:

| Syntax | Format | Description |
| --- | --- | --- |
| `key[] = command` | List | Each list entry contains a pair representing the IP and port of the target node and its reply. |
| `key{} = command` | Dictionary | Each key represents the IP and port of a target node, and its associated value represents the node's reply. |

The square brackets (`[]`) and curly brackets (`{}`) determine how the
replies are organized. They are not part of the dictionary key name.

#### Example 1: Replies Organized as a List

```anylog
current_status[] = run client (10.0.0.71:7848, 10.0.0.72:7848, 10.0.0.73:7848) get status where format = json
```

The replies from the target nodes are organized as a list and assigned to the dictionary key `current_status`.

Each entry in the list contains two values:

1. The IP and port of the target node.
2. The reply returned by the target node.

#### Example 2: Replies Organized as a Dictionary

```anylog
current_status{} = run client (10.0.0.71:7848, 10.0.0.72:7848, 10.0.0.73:7848) get status where format = json
```

The replies from the target nodes are organized as a dictionary and assigned to the dictionary key `current_status`.

Each key in the returned dictionary represents the IP and port of a target
node, and its associated value represents the reply from that node.


#### Retrieving and Analyzing Peer Replies

Regardless of the assignment format, the collected replies can be retrieved
using the dictionary key:

```anylog
!current_status
get !current_status
```

The dictionary functions `.len`, `.replies`, and `.diff` can be used to
analyze the collected replies.

```anylog
get !current_status.len
get !current_status.replies
get !current_status.diff
```

| Reference | Description |
| --- | --- |
| `!current_status.len` | Total number of entries in the collected replies. |
| `!current_status.replies` | Number of entries containing a non-empty reply. |
| `!current_status.diff` | Number of entries without a non-empty reply. |

For example, assuming the collected results contain entries for three
target nodes and only two nodes provided a reply:

| Reference | Returned Value |
| --- | --- |
| `!current_status.len` | 3 |
| `!current_status.replies` | 2 |
| `!current_status.diff` | 1 |

The `.diff` function counts missing replies within the collected results,
rather than independently determining the number of target nodes.

#### Waiting for Asynchronous Peer Replies

Commands issued to peer nodes are executed asynchronously. Therefore,
when replies are assigned to a dictionary key, subsequent commands may
be executed before all the target nodes have responded.

When subsequent processing depends on the replies from the target nodes,
the `wait` command can be used to suspend the execution of the current
thread until a specified condition is satisfied or a timeout expires.

**Syntax**

```anylog
wait [timeout in seconds] for [condition]
```

**Example: Waiting for All Peer Replies**

```anylog
nodes_reply[] = run client (10.0.0.78:3048, 10.0.0.78:7848) get status
wait 5 for !nodes_reply.diff == 0
```

In the example above, two peer nodes are requested to provide their status.
The replies are organized as a list and assigned to the dictionary key
`nodes_reply`.

The `wait` command suspends the execution of the current thread until
one of the following conditions is met:

- Both peer nodes have replied (`!nodes_reply.diff == 0`).
- The specified timeout of 5 seconds has elapsed.

Whichever occurs first causes the thread to resume execution.

The `.diff` function returns the number of target nodes represented in
the collected results that have not yet provided a non-empty reply.

After the wait completes, the collected replies can be retrieved and
evaluated using the following commands:

```anylog
get !nodes_reply
get !nodes_reply.replies
get !nodes_reply.diff
```

**Note:** Reaching the timeout does not guarantee that all peer nodes
have responded. Subsequent processing can evaluate `!nodes_reply.diff`
to determine whether any replies are still missing.

This mechanism is particularly useful in scripts, scheduled tasks,
and Rule Engine operations where subsequent processing depends on
information collected asynchronously from multiple distributed nodes.

It allows users to synchronize distributed operations without imposing
a fixed delay when all the required replies are received earlier.

#### Automated Collection and Processing of Peer Replies

Combined with the scheduler and the Rule Engine, peer replies can be
collected periodically, assigned to dictionary keys, and evaluated
automatically.

This mechanism can be used for:

- Monitoring the availability and responsiveness of distributed nodes.
- Collecting operational information from multiple nodes.
- Identifying nodes that did not respond to a command.
- Evaluating distributed system health.
- Collecting and processing application-specific metrics.
- Triggering subsequent operations based on the collected replies.

Users and applications can subsequently retrieve the collected information
from the orchestrating node's dictionary without reissuing the commands
to the target nodes.

This separates the collection and processing of distributed information
from the applications consuming it, allowing monitoring, management,
and automation logic to operate independently.

## The get dictionary Command

The `get dictionary` command returns the keys and associated values
maintained in the node dictionary.

The command can be used to inspect node configuration, identify available
keys, verify assignments, and troubleshoot scripts and processes.

**Syntax**

```anylog
get dictionary
get dictionary [substring]
get dictionary where format = json
```

### Listing All Dictionary Entries

```anylog
get dictionary
```

Returns all key-value pairs maintained in the node dictionary, including
predefined keys, configuration-based assignments, and keys created during
node operation.

### Filtering Dictionary Entries

A substring can be provided to retrieve dictionary entries whose key names
contain the specified substring.

**Syntax**

```anylog
get dictionary [substring]
```

**Examples**

```anylog
get dictionary _dir
get dictionary cpu
get dictionary disk
```

The first example returns dictionary entries whose key names contain `_dir`,
allowing users to inspect directory-related configuration parameters.

The second and third examples can be used to identify dictionary entries
associated with CPU and disk monitoring.

### Retrieving the Dictionary in JSON Format

```anylog
get dictionary where format = json
```

JSON output facilitates integration with external applications, monitoring
platforms, and other services that require structured access to node
configuration and runtime information.

## Accessing Dictionary Values on Remote Nodes

The `run client` command allows users to retrieve dictionary information
from remote AnyLog nodes.

**Examples**

```anylog
run client (10.0.0.78:7848) get dictionary
run client (10.0.0.78:7848) get dictionary _dir
run client (10.0.0.78:7848, 10.0.0.88:7848) get dictionary where format = json
```

### Local and Remote Dictionary Resolution

When issuing commands to remote nodes, a distinction is made between
resolving a dictionary value on the originating node and resolving a
dictionary value on the target node.

For example:

```anylog
run client (10.0.0.78:7848) get disk free !dbms_dir
```

The directory path is resolved using the dictionary of the originating node.

In contrast:

```anylog
run client (10.0.0.78:7848) get disk free !!dbms_dir
```

The directory path is resolved using the dictionary of the target node.

To retrieve a dictionary value maintained on a remote node:

```anylog
run client (10.0.0.78:7848) get !!dbms_dir
```

This distinction is particularly important in distributed deployments
where nodes maintain different configuration values.

## Operating System Environment Variables

In addition to the node dictionary, AnyLog provides access to operating
system environment variables available to the AnyLog process.

AnyLog uses two distinct prefixes to determine where a referenced value
is retrieved from:

- `!key` retrieves the value associated with `key` in the AnyLog node dictionary.
- `$key` retrieves the value associated with `key` in the operating system
  environment variables.

The prefix determines the source of the value. The same key name can exist
in both the node dictionary and the operating system environment, with
different values assigned to each.

**Examples**

```anylog
!dbms_dir
get !dbms_dir

$PATH
get $PATH
```

The first two commands retrieve the value of `dbms_dir` from the AnyLog
node dictionary, whereas the last two commands retrieve the value of
`PATH` from the operating system environment.

Both dictionary values and environment variables can be referenced
dynamically within AnyLog commands and scripts.

| Property | Node Dictionary | Environment Variables |
| --- | --- | --- |
| Managed by | AnyLog | Operating system or deployment environment |
| Reference syntax | `!key` | `$key` |
| Retrieve a value | `get !key` | `get $key` |
| Source of value | Local AnyLog node dictionary | Environment of the AnyLog process |
| List all entries | `get dictionary` | `get env var` |
| JSON output | `get dictionary where format = json` | `get env var where format = json` |
| Typical usage | Node configuration, runtime state, command results, and operational information | Operating system and deployment configuration |

Accessing environment variables is particularly useful in containerized
deployments, where configuration parameters are frequently provided through
environment variables.

By referencing dictionary keys and environment variables rather than
hardcoding values, users can develop reusable commands and scripts that
operate across different deployment environments without modification.
### The get env var Command

The `get env var` command returns the operating system environment
variables available to the AnyLog process.

**Syntax**

```anylog
get env var
get env var where format = json
```

This command is particularly useful when configuring or troubleshooting
containerized deployments, where configuration parameters are frequently
provided through environment variables.

### Referencing Environment Variables

To reference an operating system environment variable, prefix its name
with a dollar sign (`$`).

**Syntax**

```anylog
$[variable_name]
```

**Examples**

```anylog
$HOME
$PATH
$HOSTNAME
$MY_VAR
```

Environment variable availability depends on the operating system and
the environment in which the AnyLog process is running.

Environment variables can also be assigned to dictionary keys.

**Example**

```anylog
home_dir = $HOME
```

This mechanism allows configuration values provided by the deployment
environment to be made available through the node dictionary.

> **Note:** Dictionary entries and environment variables may contain
> sensitive information, including credentials and configuration parameters.
> Exercise caution when sharing the output of `get dictionary` and
> `get env var` with external applications or users.

