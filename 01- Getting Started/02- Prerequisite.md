---
title: "Prerequisites"
description: "System, database, network, and software requirements for deploying AnyLog."
layout: page
---
<!---
### 📜 Change Log
 **Date**   | **Name**       | **Change** | **Version** |
 |------------|----------------|------------|-------------|
 | 2026-07-17 | Eric Aquaronne | added change log | 2.0.2606    |
 | 2026-12-18 | Roy Shadmon | rewrote as a single requirements list | 2.1.2611 |
 | 2026-12-18 | Roy Shadmon | added local run reference | 2.1.2611 |
--->

# Prerequisites

Requirements for one AnyLog node. A machine that meets this page can run AnyLog in Docker, in Kubernetes, or as a local executable.

## System

| Item | Requirement |
| --- | --- |
| Operating system | Linux, Windows, or macOS |
| CPU | Intel, AMD, or ARM. From a single CPU (gateways and Raspberry Pi) to large multi-core servers |
| Memory | 700 MB for a standard node. 1.3 GB when the image includes video processing libraries |
| Storage | Size the disk for the data retained on the node |
| Network | TCP. Local, over the internet, or both |

A machine with 1 GB of RAM and 25 GB of disk is a practical starting point. Capacity is added by adding nodes. AnyLog can archive data on a node and transfer it to a larger node.

## Databases

SQLite ships with AnyLog and is the default.

| Database | Use                                       |
| --- |-------------------------------------------|
| SQLite | Default. Smaller nodes and in-memory data |
| PostgreSQL | Optional. Larger nodes. Robust storage    |
| MongoDB | Optional. Blob storage                    |

A node can use more than one of these at the same time.

## Network

Each node needs a stable IP address that the other nodes can reach, and these ports open:

- TCP and REST on every node
- The message broker port on nodes that run a broker

Default ports for a standard deployment are listed in [Install](03-%20Install.md#open-ports).

An overlay network is the usual way to provide that address and those ports. Nebula is the default. Other overlay networks work the same way. A plain TCP network is sufficient when the address and ports are already reachable between nodes.

## Deployment

| Method | What to use                    |
| --- |--------------------------------|
| Docker | The default Compose deployment |
| Kubernetes | The default manifests          |
| Executable | Runs as a background process   |

A license key is required. Request one from the [download page](https://www.anylog.network/download).

Running AnyLog on a local machine: <a href="https://medium.com/anylog-network/anylog-2-0-whats-new-and-how-to-run-it-locally-d19ab6ecc8a8" target="_blank">AnyLog 2.0: What's New and How to Run It Locally</a>.

REST, publish/subscribe, and Kafka are built in. They are configured after the node is running.

## Compatibility

| Component | Supported |
| --- | --- |
| Operating system | Validated on Ubuntu 22.04, Ubuntu 24.04, Windows, and macOS. Also deployed on Debian, Red Hat, Alpine, CentOS |
| Docker | Any current version, with the default Compose deployment |
| Kubernetes | Any current version, with the default manifests |
| PostgreSQL | 12–16, through the included `psycopg2` package |
| MongoDB | Versions supported by the included `pymongo` package |
| SQLite | Included, through Python's `sqlite3` |
| S3-compatible storage | Versions supported by the included `boto3` package |

Connectors such as MQTT, OPC-UA, and Modbus are optional. Setup for each one is in Southbound Interfaces and Northbound Connectors.

Next: [Install](03-%20Install.md).
