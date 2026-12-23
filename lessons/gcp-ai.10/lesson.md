# AI-optimised infrastructure: AI Hypercomputer, TPUs and GPUs

A media company's customer assistant becomes popular overnight. Requests jump, answers slow down and the monthly bill rises fast. The model has not changed; the problem is the infrastructure underneath it. For gen AI, the hardware, network and the way you pay for capacity decide much of the **speed** and the **cost** of every answer.

## Why AI needs special infrastructure

Training and running large models means doing enormous numbers of calculations at the same time. Ordinary computer processors (CPUs) do this slowly. **Accelerators**, chips designed for this kind of maths, do it far faster. They also need fast storage to feed them data and fast networks to connect many chips together into one large system.

## AI Hypercomputer

**AI Hypercomputer** is Google Cloud's integrated system for AI. It is not a single machine. It combines:

- **Performance-optimised hardware**: accelerators (TPUs and GPUs), storage and networking, designed to work together.
- **Open software**: popular AI frameworks and tools, so teams can use what they already know.
- **Flexible consumption**: different ways to pay for capacity, to balance cost and availability.

The idea is that each part is tuned with the others, for both **training** (teaching a model) and **serving** (answering requests, also called inference).

## TPUs

**TPUs (Tensor Processing Units)** are accelerators that Google designs specifically for AI. Google uses TPUs to train and serve its own Gemini models, and offers them to customers as **Cloud TPU**. Because Google designs the chip, the software and the data centre together, TPUs are built for efficient AI at large scale.

## GPUs

**GPUs (graphics processing units)** were first built for graphics and are now widely used for AI. Google Cloud offers **NVIDIA GPUs** alongside TPUs. They suit workloads and frameworks that are built for GPUs, or teams that already have GPU skills and code.

Having both gives choice: teams pick the accelerator that fits their model, software and budget.

## Data centres and the global network

AI workloads run in Google's data centres, designed to be **energy-efficient**, which matters for both cost and sustainability. Google's **private global network** connects its data centres and moves data quickly between regions, so users far apart can get fast responses.

## Flexible consumption

How you pay for capacity is part of the infrastructure decision:

| Option | What it means | Good for |
|---|---|---|
| **On-demand** | Pay for what you use, when you use it | Variable or unpredictable work |
| **Committed use** | Commit to an amount over a period, for a lower price | Steady, predictable work |
| **Spot** | Use spare capacity at a lower price; it can be taken back | Work that can pause and restart |
| **Scheduled capacity** | Reserve accelerators for a planned time | A training run on a known date |

Matching the payment option to the shape of the work is often the quickest way to cut an AI bill. Check the current pricing pages for details, because terms change.

## AI on the edge

Not every model runs in a data centre. **Edge AI** means running a model on the device itself, such as a phone, a laptop or a machine on a factory floor.

- **Gemini Nano** is the smallest Gemini model, built to run on devices.
- **LiteRT** is Google's runtime for running AI models on devices.

Edge AI fits when **latency** must be very low, when **connectivity** is poor or missing, or when **privacy** requires data to stay on the device: think of a field engineer in a remote area, or a phone app that summarises messages without sending them anywhere.

## A worked example

The media company reviews its setup:

1. **Serving the assistant**: it moves steady daily traffic to **committed use** capacity for a lower price, and keeps **on-demand** for peaks.
2. **Tuning a model**: a weekly tuning job runs on **Spot** capacity, because it can restart if interrupted.
3. **A large training project**: it uses **scheduled capacity** on TPUs for a planned date.
4. **The mobile app**: a feature that summarises articles offline runs on the phone with **Gemini Nano**.

The model is the same. The infrastructure choices bring the bill down and keep answers fast.

## Try it

1. Search for "Google Cloud AI Hypercomputer" and read the overview page.
2. Find the three parts it describes: hardware, software and consumption.
3. For a use case you know, write which consumption option you would choose and why.

## Exam tips

- **AI Hypercomputer**: integrated hardware, software and consumption options for AI training and serving.
- **TPUs**: Google-designed AI accelerators, used to train and serve Gemini. **GPUs**: NVIDIA, for GPU-based workloads.
- Consumption options balance cost and availability: on-demand, committed use, Spot and scheduled capacity.
- Edge AI (Gemini Nano, LiteRT) fits low latency, poor connectivity and privacy needs.

## Key terms

- **Accelerator**: a chip designed to speed up AI calculations.
- **TPU**: Tensor Processing Unit, Google's AI accelerator.
- **Serving (inference)**: using a trained model to answer requests.
- **Spot capacity**: spare capacity at a lower price that can be taken back.
- **Edge AI**: running AI models on devices instead of in a data centre.
