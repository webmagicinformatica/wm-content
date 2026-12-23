# The AWS shared responsibility model: security of the cloud, security in the cloud, and how the line moves

A team moves its customer database to AWS. A month later a storage bucket holding customer files is found open to the internet. Whose fault is that? The data centre was never touched, the hardware never failed, and the network worked perfectly. The bucket was open because someone in the team configured it that way. The **shared responsibility model** explains exactly where that line falls.

## Two layers of security

Think of renting a flat. The landlord secures the building, the front entrance and the lifts. You lock your own door and decide who gets a key. AWS describes the same split in two short phrases.

- **AWS is responsible for security OF the cloud.** That means the physical facilities, the hardware, the global network, the virtualisation layer that separates customers from each other, and the software that runs the managed services.
- **The customer is responsible for security IN the cloud.** That means your data, your identities and access, how you configure each service, which encryption you choose, and, where you run servers yourself, the guest operating system, its patches, firewall settings and your applications.

## Inherited and shared controls

Some controls you simply **inherit** from AWS. Physical and environmental controls, such as guarded buildings, power, cooling and fire protection, are run by AWS, and you get them automatically. You can point an auditor to AWS's reports for them.

Other controls are **shared**: both sides do them, each in its own layer.

| Shared control | AWS does | You do |
|---|---|---|
| Patch management | Patches the infrastructure and managed service software | Patches your guest operating systems and applications |
| Configuration management | Configures its infrastructure devices | Configures your operating systems, databases and applications |
| Awareness and training | Trains AWS employees | Trains your own staff |

## How the line moves between services

The more AWS manages, the less you have to secure. Three compute choices show the line moving.

| | Amazon EC2 | Amazon RDS | AWS Lambda |
|---|---|---|---|
| Who patches the operating system | You | AWS | AWS |
| Who patches the database engine or runtime | You (if you install one) | AWS | AWS runs the runtime |
| What you still own | OS, firewall settings (security groups), applications, data, access | Database users, network access, backup settings, data | Your code, its permissions, its data |

- **Amazon EC2** is infrastructure as a service. You get a virtual server and you are responsible for everything from the guest operating system up.
- **Amazon RDS** is a managed database. AWS patches the database engine and the operating system underneath. You manage database users, who can reach the database over the network, and the data in it.
- **AWS Lambda** runs your functions. AWS runs the servers and the runtime. You own the code, the permissions the function has, and the data it handles.

## What never moves

Across every service, three things stay with you: **your data, who can access it, and how it is classified**. AWS never decides who should read your files. Even with the most managed service, an over-generous permission or a public bucket is a customer responsibility.

## Worked example: one application, three layers

A company runs a web shop with a web tier on Amazon EC2, orders in Amazon RDS, and image resizing in AWS Lambda.

1. AWS secures the data centres, hardware and network for all three.
2. On EC2, the team patches the operating system, keeps security groups tight and updates the web application.
3. On RDS, AWS applies engine patches in the maintenance window; the team creates database users with least privilege and keeps the database out of public reach.
4. On Lambda, the team writes safe code and gives the function only the permissions it needs.
5. Across all three, the team decides who can access customer data and whether it is encrypted.

## Try it

1. Open the AWS Management Console and go to the Amazon RDS console. Look at the settings offered when you create a database (do not create one): maintenance window, public access, encryption.
2. Note which settings are your choices and which tasks AWS does for you.
3. Read the AWS shared responsibility model page on the AWS website. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Security OF the cloud" is AWS; "security IN the cloud" is the customer. Physical security of data centres is always AWS.
- Patching the guest operating system on Amazon EC2 is a customer task; on Amazon RDS and AWS Lambda AWS patches the operating system.
- Patch management, configuration management, and awareness and training are **shared** controls.
- Data, access management and data classification are always the customer's, whatever the service.

## Key terms

- **Shared responsibility model**: the split of security tasks between AWS and the customer.
- **Security of the cloud**: AWS's part: facilities, hardware, network, virtualisation and managed service software.
- **Security in the cloud**: the customer's part: data, identities, configuration and what they run.
- **Inherited control**: a control the customer gets fully from AWS, such as physical security.
- **Shared control**: a control both sides perform, each in its own layer.
- **Guest operating system**: the operating system running inside a virtual server.
