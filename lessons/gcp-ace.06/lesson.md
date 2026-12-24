# Images for Compute Engine: custom images, image families and machine images

Your team spends an hour on every new web server: install nginx, add the monitoring agent, copy the company certificates, harden SSH. Then someone asks for ten more servers, and a copy of one production VM, exactly as it is, for testing. Compute Engine has three tools for this, and choosing the right one matters: **custom images**, **image families** and **machine images**.

## Public images and image families

Every VM boots from an **image**: a boot disk template with an operating system. Google publishes **public images** for Debian, Ubuntu, Rocky Linux, Red Hat Enterprise Linux, Windows Server, Container-Optimized OS and others.

Images are grouped into **image families**. A family always points to its newest image that is not deprecated, so `--image-family=debian-12 --image-project=debian-cloud` gives you the current patched Debian 12 without you tracking image names.

## Custom images

A **custom image** is your own boot disk template, with your software and settings already installed. You can create one from a disk, a snapshot, another image or a file in Cloud Storage.

```bash
gcloud compute instances stop web-template-vm --zone=us-central1-a
gcloud compute images create web-v2 \
  --source-disk=web-template-vm --source-disk-zone=us-central1-a \
  --family=company-web --storage-location=us-central1
```

Stop the VM first so the disk is in a consistent state; creating an image from a disk attached to a running VM needs `--force` and risks an inconsistent file system.

Put each new version into your own **family**, then create VMs and instance templates from the family:

```bash
gcloud compute instances create web-11 --zone=us-central1-a \
  --image-family=company-web --image-project=my-project
```

## Rolling forward and back with deprecation

An image has a deprecation state:

| State | Effect |
|---|---|
| `ACTIVE` | Normal |
| `DEPRECATED` | Still usable, with a warning; the family skips it |
| `OBSOLETE` | New VMs can't use it |
| `DELETED` | Marked deleted; can't be used |

If `web-v3` turns out to be broken, deprecate it, and the `company-web` family points back to `web-v2`:

```bash
gcloud compute images deprecate web-v3 --state=DEPRECATED --replacement=web-v2
```

## Sharing images

Images are global resources in their project. To let another project use them, grant its users or service accounts the **Compute Image User** role (`roles/compute.imageUser`) on your image project or on single images. A common pattern is one central images project that every other project builds from. The `--storage-location` sets where the image data is kept (a region or multi-region), which can matter for data residency.

## Machine images

A **machine image** captures a whole VM: every attached disk, plus the machine type, metadata, labels, network settings and service account. It's the right tool to clone or back up a complete VM.

```bash
gcloud compute machine-images create web-1-backup \
  --source-instance=web-1 --source-instance-zone=us-central1-a
gcloud compute instances create web-1-test \
  --zone=us-central1-b --source-machine-image=web-1-backup
```

## Choosing the right tool

| Need | Use |
|---|---|
| Back up one disk, often and cheaply | Snapshot (with a schedule) |
| A template to build many identical VMs | Custom image in a family |
| Clone or back up a whole VM with all its settings | Machine image |

## Viewing and cleaning up

```bash
gcloud compute images list --no-standard-images
gcloud compute machine-images list
gcloud compute snapshots list
gcloud compute images delete web-v1
```

Images, snapshots and machine images are all charged for the storage they use, so delete old versions you no longer need. Check the current pricing page for the rates.

## Try it

1. Create a small Debian VM, install a package on it, then stop it.
2. Create a custom image from its boot disk in a family called `lab-web`.
3. Create a second VM from `--image-family=lab-web` and check the package is there.
4. Create a machine image of the first VM and list it with `gcloud compute machine-images list`.
5. Clean up: delete both VMs, the machine image and the custom image.

## Exam tips

- "Many identical VMs with software pre-installed" points to a custom image (in a family) used by an instance template.
- "Copy a whole VM including its disks and settings" points to a machine image; "back up a disk on a schedule" points to snapshots.
- Image families point to the newest non-deprecated image; deprecating the newest is a quick rollback.
- Share images across projects with the Compute Image User role.

## Key terms

- **Image**: a boot disk template used to create VMs.
- **Image family**: a name that always points to the newest non-deprecated image in a group.
- **Custom image**: an image you create from your own disk, snapshot or file.
- **Machine image**: a capture of a whole VM, all disks and settings included.
- **Deprecation state**: ACTIVE, DEPRECATED, OBSOLETE or DELETED.
