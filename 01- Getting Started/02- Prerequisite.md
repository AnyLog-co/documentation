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
 | 2026-12-18 | Moshe Shadmon | Tuning text | 2.1.2611 |

--->

# Deployment Prerequisites and System Requirements

AnyLog is a lightweight, edge-native software platform designed to operate 
across heterogeneous environments, from resource-constrained edge devices and industrial gateways to enterprise servers 
and cloud infrastructure.

## 1. System Requirements

| Item | Requirement                                                                                                  |
| --- |--------------------------------------------------------------------------------------------------------------|
| Operating system | Linux, Windows, or macOS                                                                                     |
| CPU | Intel, AMD and ARM architectures                                                                             |
| CPU Resources | Supports single-core devices through high-performance, multi-core servers                                    |
| Memory | 1 GB for a standard node; 2 GB for a node configured with video processing services                          |
| Storage | Determined by data ingestion rates, retention policies, database configuration, and application requirements |
| Network | TCP/IP connectivity between participating nodes over local networks, the internet, or both                   |

A machine with 1 GB of RAM and 25 GB of disk space is a practical starting point for a lightweight, 
standard deployment. Additional memory and storage may be required for the operating system, 
database engines, video processing, and application-specific workloads.

## 2. Databases

AnyLog supports multiple database technologies, allowing users to select the appropriate storage engine 
for each workload.

SQLite is included with AnyLog and is the default database engine. SQLite is recommended for small datasets, 
proof-of-concept (POC) deployments, development, and testing.

PostgreSQL is recommended for production deployments, particularly those involving large datasets, high ingestion rates, 
sustained workloads, and concurrent database operations.


| Database | Use                                                                                     | Installation                                 |
| --- |-----------------------------------------------------------------------------------------|----------------------------------------------|
| SQLite | Lightweight deployments, small datasets, development, testing, and in-memory storage    | Included; no additional installation required |
| PostgreSQL | Production environments, large datasets, high ingestion rates, and concurrent workloads | Required when selected as the storage engine |
| MongoDB | Optional binary object (BLOB) storage | Required when selected for BLOB storage  |

Multiple database engines can operate concurrently on the same AnyLog node, and different nodes within an AnyLog network can use 
different database technologies.

AnyLog abstracts the underlying database technology, providing unified and transparent access to distributed data regardless 
of the database engine used on each node. This allows applications and AI agents to access data across heterogeneous database 
environments without requiring database-specific integration.

***Production recommendation:*** PostgreSQL is recommended for production deployments, particularly those involving large datasets,
high ingestion rates, and concurrent database operations.

SQLite is recommended for smaller datasets, proof-of-concept (POC) deployments, development, and testing.

## 3. Network

AnyLog requires TCP/IP connectivity between participating nodes. Deployments can operate over:
* Local area networks (LAN).
* Private wide area networks (WAN).
* Public internet connections.
* Secure overlay networks.
* Hybrid network environments.

Each participating AnyLog node requires a stable (static) IP address that is reachable by other participating nodes and, 
where applicable, external applications.

The following communication ports support the functionality enabled on the node:

| **Port Name** | **Mandatory** | **Functionality** |
| :------------ | :------------ | :---------------- |
| TCP           | Yes           | Enables the node to receive messages from peer AnyLog nodes |
| REST          | No            | Enables external applications to interact with the node through REST APIs |
| MSG           | No            | Enables the node to provide message broker services |

The port numbers are configurable. Optional ports are required only when their corresponding services are enabled.

Default ports for a standard deployment are listed in [Install](03-%20Install.md#open-ports).

Ports do not need to be exposed to the public internet when a private or secure overlay network is used.

### Overlay Networks

A secure overlay network is recommended for distributed deployments, particularly when nodes operate across different physical locations, 
private networks, or customer environments.

Benefits include:
* Network isolation.
* Secure communication between distributed nodes.
* Consistent IP addressing.
* Simplified network configuration.
* Reduced need to expose services to public networks.

Nebula is the default overlay network provided with AnyLog deployments. Alternative overlay networking solutions can also be used.

A standard TCP/IP network is sufficient when the required IP addresses and communication ports are already reachable between participating nodes.


## 4. Deployment

AnyLog supports multiple deployment methods.

| Method | What to use                    |
| --- |--------------------------------|
| Docker | Docker Engine and Docker Compose, using the standard AnyLog Compose deployment configuration |
| Kubernetes | An operational Kubernetes environment, using the standard AnyLog deployment manifests  |
| Native installation | A supported operating system, Python, and required software dependencies. AnyLog can run as a background process or service   |

A license key is required. Request one from the [download page](https://www.anylog.network/download).

For instructions on running AnyLog on a local machine, see [AnyLog 2.0: What’s New and How to Run It Locally](https://medium.com/anylog-network/anylog-2-0-whats-new-and-how-to-run-it-locally-d19ab6ecc8a8).

## 5. Compatibility

| Component | Supported |
| --- | --- |
| Operating system | Validated on Ubuntu 22.04, Ubuntu 24.04, Windows, and macOS. Also deployed on Debian, Red Hat, Alpine, CentOS |
| Docker | Any current version, with the default Compose deployment |
| Kubernetes | Any current version, with the default manifests |
| PostgreSQL | 12–16, through the included `psycopg2` package |
| MongoDB | Versions supported by the included `pymongo` package |
| SQLite | Included, through Python's `sqlite3` |
| S3-compatible storage | Versions supported by the included `boto3` package |

## 6. Pre-Deployment Checklist

Before deploying AnyLog, verify the following:

- [ ] Supported operating system and CPU architecture.
- [ ] Sufficient CPU, memory, and storage resources.
- [ ] Selected deployment method and required software dependencies.
- [ ] Appropriate database engine for the expected workload.
- [ ] Network connectivity between participating nodes.
- [ ] Required IP addresses and communication ports.
- [ ] Firewall and network security configuration.
- [ ] Data source connectivity and required protocols.
- [ ] Data retention and archival requirements.
- [ ] External application and AI integration requirements, if applicable.
- [ ] Valid AnyLog license key.

Once these requirements are satisfied, proceed to the [installation and configuration instructions](https://docs.anylog.network/docs/01-getting-started/03-install/).

Next: [Install](03-%20Install.md).
