# Amazon RDS performance: Performance Insights, Database Insights, Enhanced Monitoring and RDS Proxy

"The database is slow" is one of the most common tickets an operations team gets. With Amazon RDS and Amazon Aurora you don't manage the operating system, but you still choose the instance class, storage and connection pattern, and you have good tools to find out what the database is actually waiting on.

## CloudWatch metrics for RDS

| Metric | Watch for |
|---|---|
| `CPUUtilization` | sustained high CPU: heavy queries or an undersized class |
| `FreeableMemory` | low memory, more reads going to disk |
| `ReadIOPS`, `WriteIOPS`, `ReadLatency`, `WriteLatency` | storage at its limit |
| `DiskQueueDepth` | I/O requests waiting |
| `DatabaseConnections` | approaching the engine's maximum |
| `ReplicaLag` | read replicas falling behind |
| `FreeStorageSpace` | running out of storage |
| `BurstBalance` | gp2 storage out of credits |

These come every minute at no extra cost.

## Enhanced Monitoring

Enhanced Monitoring adds **operating system metrics** from an agent on the database host, at intervals down to **1 second**: CPU broken down by user and system, memory, swap, file system use and a **process list**. It writes to CloudWatch Logs (log group `RDSOSMetrics`) and needs an IAM role. Use it when CloudWatch CPU looks odd and you need to see what the host itself is doing.

## Performance Insights and CloudWatch Database Insights

Performance Insights measures **database load** as **average active sessions** and breaks it down by **wait event**, **SQL statement**, host and user. A load line above the **vCPU line** means sessions are queuing for CPU; most load in I/O waits points to storage; lock waits point to the application.

The Performance Insights console reached end of life in mid-2026; its features now live in **CloudWatch Database Insights** (the Performance Insights API remains):

- **Standard mode**: database load by dimension with 7 days of history.
- **Advanced mode**: longer retention (15 months), a **fleet-wide view** of many databases, SQL execution plans, lock analysis, slow query analysis from logs, and links to application traces.
- **Proactive recommendations** (RDS console > Recommendations, and DevOps Guru for RDS) flag issues such as rising load, connection pressure or missing indexes before they cause an outage, with suggested fixes.

## RDS Proxy

Applications that open **many short-lived connections**, Lambda functions above all, can exhaust a database's connection limit and spend CPU on connection setup. **Amazon RDS Proxy** sits between the application and the database:

- **Connection pooling and multiplexing**: thousands of client connections share a smaller pool of database connections.
- **Faster failover**: the proxy keeps client connections open and sends them to the new primary, so applications reconnect much faster.
- **IAM authentication** for clients, with database credentials kept in **AWS Secrets Manager**.

It runs inside your VPC; Lambda functions must be able to reach it, and its security group must allow them.

## Choosing a fix

| Symptom | Fix |
|---|---|
| CPU high, load above vCPU line, heavy SQL | tune the top SQL statements and indexes; scale up the instance class |
| Read-heavy load | **read replicas**, and point reads at them (Aurora reader endpoint) |
| Storage latency high, IOPS at limit | gp3 with more IOPS, or io2 Block Express; Aurora handles storage automatically |
| Storage filling up | **storage autoscaling** with a maximum threshold |
| Too many connections from Lambda | **RDS Proxy** |
| Repeated identical reads | a cache such as ElastiCache |

Scaling the instance class causes a short outage on Single-AZ instances; with Multi-AZ, RDS changes the standby first and then fails over, which shortens the interruption. You can apply changes immediately or in the next maintenance window.

## RDS events

RDS publishes **events** about instances, snapshots, parameter groups and security groups (for example failover, low storage, backups). Send them to **Amazon SNS** with an event subscription, or match them in **Amazon EventBridge**, to alert or automate.

## Try it

1. Open **RDS > Databases**, choose an instance, and open **Monitoring** to read CPU, connections and free storage.
2. Check whether **Enhanced Monitoring** and **Database Insights** are on under **Modify**.
3. In **RDS > Event subscriptions**, see how to send failover events to an SNS topic.

## Exam tips

- OS-level process list or 1-second metrics: Enhanced Monitoring.
- Which SQL or wait is causing load: Performance Insights or Database Insights.
- Lambda exhausting connections: RDS Proxy.
- Read-heavy: read replicas. Storage filling: storage autoscaling.

## Key terms

- **Average active sessions**: the measure of database load.
- **Wait event**: what a session is waiting on, such as CPU, I/O or a lock.
- **RDS Proxy**: a managed connection pool for RDS and Aurora.
