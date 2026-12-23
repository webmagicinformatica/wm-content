# Rehosting and modernizing with AWS Transform: Transform MGN, VMware, mainframe and .NET

An online retailer must move its order system from a data centre to AWS. The business accepts a short maintenance window on a Sunday night, but not a day of downtime, and not a lost order. The same company also has a VMware estate of hundreds of virtual machines, a COBOL billing system on a mainframe, and dozens of old .NET Framework applications. Each needs a different path, and **AWS Transform** offers one for each.

## AWS Transform MGN: rehosting with minimal downtime

**AWS Transform MGN** is the new name of **AWS Application Migration Service**. It rehosts servers, physical, virtual or in another cloud, onto Amazon EC2 without changing them.

How it works:

1. **Install the replication agent** on each source server (an agentless option exists for vCenter environments).
2. **Continuous block-level replication** copies the server's disks to AWS and keeps them in sync as data changes.
3. The data lands in a **staging area**: a subnet in your account with lightweight replication servers and low-cost EBS volumes. Nothing runs your application there yet.
4. **Test launch**: you launch a copy of the server in a test subnet, check that it works, and keep replication running. The source is not affected, and you can repeat test launches as often as you need.
5. **Cutover launch**: when you are ready, you launch the final instance and switch users to it.
6. **Finalize cutover**: replication stops and staging resources for that server are removed.

**Launch templates** define how each server is launched on AWS: instance type, subnet, security groups and tags. **Post-launch actions** run AWS Systems Manager documents on the new instance, for example to install agents, validate the application or create an AMI.

## Cutting downtime at cutover

Because replication is continuous, the copy on AWS is only seconds or minutes behind the source. The cutover then looks like this:

1. Check that replication is healthy and the **lag is near zero**.
2. Stop the application on the source so no new data is written.
3. Wait for the **final sync** of the last changes.
4. Launch the cutover instances from the launch templates; post-launch actions run.
5. Switch DNS or the load balancer to AWS and test.
6. Keep the source switched off but available until you are sure, then finalize.

The downtime is the time between steps 2 and 5, not the time it takes to copy the disks.

## AWS Transform for VMware

**AWS Transform for VMware** uses AI agents to migrate VMware estates to Amazon EC2:

- **Discovery** of virtual machines, from the AWS Transform discovery tool or exports of the VMware inventory.
- **Dependency analysis and wave planning**, grouping machines that should move together.
- **Network translation**: it reads the existing VMware network configuration and generates the equivalent Amazon VPC networking (subnets, security groups, routes) as infrastructure as code.
- **Server migration** using AWS Transform MGN, wave by wave.

## AWS Transform for mainframe

**AWS Transform for mainframe** helps modernize COBOL applications:

- **Analysis** of the code base: programs, JCL, copybooks and data, with generated documentation.
- **Decomposition** of a large application into business domains that can move separately.
- **Refactoring** of COBOL to Java (Spring Boot), aiming for the same behaviour.
- **Replatform** and **reimagine** paths are also offered; check the current documentation for details.

## AWS Transform for .NET

**AWS Transform for .NET** ports **.NET Framework** applications, which need Windows, to cross-platform **.NET**, which runs on Linux. The results: lower licensing cost, the option to run in Linux containers, and a supported, modern runtime.

Many companies combine the two kinds of path: rehost first with AWS Transform MGN to meet the data centre deadline, then modernize on AWS, where change is easier.

## Databases alongside

Servers rarely move without their databases:

- **AWS Database Migration Service (AWS DMS)** copies data with a **full load** and then **change data capture (CDC)**, which keeps the target in step until cutover.
- When the engine changes, for example Oracle to Amazon Aurora PostgreSQL, the schema and code must be converted first: **DMS Schema Conversion** does this in the DMS console, and the **AWS Schema Conversion Tool (AWS SCT)** is the desktop alternative.

## Worked example

The retailer's order system has two application servers and an Oracle database.

1. AWS Transform MGN agents replicate both servers; a test launch on Wednesday passes.
2. AWS DMS runs a full load of the database to Amazon RDS for Oracle, then CDC.
3. On Sunday night, the application is stopped; MGN lag and DMS latency reach zero.
4. Cutover instances launch; a post-launch action runs a health check.
5. DNS moves to the new load balancer. Downtime is the length of the stop, sync and switch, not the copy.

## Try it

This is a read-only exploration.

1. Open the **AWS DMS** console and choose **Database migration tasks > Create task**.
2. Look at **Migration type**: *Migrate existing data*, *Migrate existing data and replicate ongoing changes*, and *Replicate data changes only*. Match each to full load, full load plus CDC, and CDC.
3. Open the **AWS Transform MGN** console (shown as Application Migration Service in some places) and read the steps on the getting started page: initialize, add servers, test, cut over.
4. Cancel without creating anything. Nothing to clean up.

## Exam tips

- Rehosting many servers with minimal downtime points to **AWS Transform MGN** (formerly Application Migration Service).
- A database move with minimal downtime points to **AWS DMS full load plus CDC**; an engine change adds **DMS Schema Conversion** or **AWS SCT**.
- Always run a **test launch** before cutover.
- Windows .NET Framework to Linux points to **AWS Transform for .NET**; COBOL to Java points to **AWS Transform for mainframe**.

## Key terms

- **Staging area:** the subnet with replication servers and volumes that receives replicated data.
- **Test launch / cutover launch:** launching a copy for testing, then the final production instance.
- **Change data capture (CDC):** replicating ongoing changes after the initial load.
- **Network translation:** generating AWS networking from an existing VMware network design.
