# Business applications and end-user computing: Amazon Connect, Amazon SES, WorkSpaces and AppStream 2.0

AWS isn't only servers and databases. It also runs complete services that businesses use directly: a contact centre, an email-sending service, and desktops and applications streamed to staff. These are easy marks on the exam once you know which need each one meets.

## Amazon Connect: a cloud contact centre

**Amazon Connect** is a **cloud contact centre**. It handles **phone calls and chat**, puts customers in **queues**, **routes** them to the right agent, gives agents a desktop in the browser, and records **analytics**. There are no phone systems to buy and you **pay per use**, such as per minute of a call.

Because it runs in AWS, a contact centre can be set up in minutes and grow from a handful of agents to thousands for a busy season, then shrink again. Agents can work from home with only a browser and a headset. Connect can also use AWS AI services, for example to transcribe calls or to let a chatbot answer simple questions before a person takes over.

## Amazon SES: email from applications

**Amazon Simple Email Service (Amazon SES)** sends **transactional email** (receipts, password resets, order updates) and **marketing email** from applications at scale. It can also **receive** email and pass it to other services.

SES handles the hard parts of sending email at volume: it tracks bounces and complaints, supports the email authentication standards that help messages reach inboxes, and you pay for the messages you send. A new account starts in a test mode with limits until you ask AWS to raise them.

### Which messaging service?

| Need | Service |
|---|---|
| Email to customers from an application | **Amazon SES** |
| Alerts and notifications to subscribers (email, SMS, other systems) | **Amazon SNS** |
| A work queue between systems | **Amazon SQS** |

## End-user computing

End-user computing services run the desktop or application **in AWS** and send only the **screen output** to the user's device. Data stays in AWS, so a lost laptop doesn't mean lost data, and new staff can start work from any device.

- **Amazon WorkSpaces**: managed **virtual desktops** running **Windows or Linux**, reached from the user's own laptop, tablet or thin client.
- **Amazon WorkSpaces Applications** (formerly **Amazon AppStream 2.0**, the name the exam guide still uses): streams **individual desktop applications** to a web browser, without a full desktop. Good for giving students or customers one specialist program.
- **Amazon WorkSpaces Secure Browser**: a managed, **isolated browser** for reaching **internal websites and SaaS apps** safely, without a VPN on the device.

Think of it like streaming a film: the projector is in AWS, and only the picture comes to your screen.

## How you pay

All of these are pay-as-you-go. Connect charges for use, such as call minutes. SES charges per message. WorkSpaces can be billed **monthly** for always-on desktops or **hourly** for occasional users, and AppStream 2.0 charges for the streaming instances while they run. There is no hardware to buy for any of them.

## Worked example: a training company

| Need | Service |
|---|---|
| Customers phone and chat with the help desk | Amazon Connect |
| The booking app emails receipts | Amazon SES |
| Staff need a full Windows desktop from home | Amazon WorkSpaces |
| Students need one design program in the browser | Amazon AppStream 2.0 |
| Contractors need safe access to an internal portal | Amazon WorkSpaces Secure Browser |

## Try it

1. Open the **Amazon Connect** console and read the steps on the **Add an instance** page. Cancel without creating one.
2. Open **Amazon WorkSpaces** and look at the list of **bundles** (sizes and operating systems).
3. Nothing to clean up.

## Exam tips

- "Contact centre", "call routing", "agents" means **Amazon Connect**.
- "Send email from an application" means **Amazon SES**; "notify subscribers" is **Amazon SNS**.
- "Virtual desktop" means **Amazon WorkSpaces**; "stream one application to a browser" means **Amazon AppStream 2.0**.
- A secure, isolated browser for internal sites is **Amazon WorkSpaces Secure Browser**.

## Key terms

- **Contact centre**: a system for handling customer calls and chats with agents.
- **Transactional email**: email triggered by an action, such as a receipt.
- **End-user computing**: desktops and apps that run in the cloud and are shown on the user's device.
- **Virtual desktop**: a full desktop running on a remote machine.
