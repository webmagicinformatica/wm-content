# Computer vision tasks: classification, detection, OCR, captions and faces

A car park company wants to know how many spaces are free. A city wants to read street signs from photos. A news site wants a short description of every photo for readers who use screen readers. All three are **computer vision** problems, but each is a different task. Picking the right task is the first step, and it's what exam scenarios test.

## How a computer sees an image

To a computer, an image is a grid of **pixels**, and each pixel is a few numbers for its colour (red, green and blue values). A vision model learns to find patterns in those numbers:

- **Convolutional neural networks (CNNs)** slide small filters across the image. Early layers find edges and textures; later layers combine them into shapes, and then into objects such as wheels or faces.
- **Vision transformers** cut the image into small patches and use attention (the same idea as in language models) to work out how the patches relate to each other.

Either way, the model learns **visual features** from many labelled examples, and then applies them to new images.

## The core tasks

| Task | The question it answers | Output |
|---|---|---|
| **Image classification** | What is this image of? | one or more labels, such as "car park" |
| **Object detection** | What objects are here, and where? | labels plus **bounding boxes** (rectangles) around each object |
| **Semantic segmentation** | Which pixels belong to which object? | a mask that colours each pixel by class, for example road versus pavement, or a tumour versus healthy tissue in a scan |
| **Image description (captioning)** | What is happening in the image? | a sentence, such as "A row of cars parked beside a tree" |
| **Tagging** | What things appear in the image? | a list of tags, such as "car", "tree", "outdoor" |
| **Optical character recognition (OCR)** | What text is in the image? | printed or handwritten text, with its position |

The difference between classification and detection catches many people. Classification gives one answer for the whole image. Detection finds **each object and where it is**, so you can count them.

## Faces: detection is not recognition

- **Face detection** finds where faces are in an image, for example to blur them before publishing.
- **Facial recognition** identifies or verifies **who** a person is, by comparing a face with known faces.

Faces are sensitive personal data. In Azure, the **Face** service is **limited access**: only approved Microsoft-managed customers and partners can use its identification and verification features. Microsoft has **retired** the features that inferred **emotion** and **gender** from a face, and limits others such as age and smile. When a scenario asks to "detect a customer's mood from their face", that is a capability you should not expect to use.

## Multimodal models now do many of these tasks

Until recently, each task needed its own specialised model or service. Today, a **multimodal model** (a generative model that accepts images as well as text, such as gpt-5.4-mini or a newer model in the catalog) can describe a photo, read the text on a sign, compare two images or answer questions about a chart, all from a prompt.

Azure Vision's **Image Analysis** service is now a **legacy** option: it is deprecated and Microsoft has announced it will shut down in September 2028. New solutions usually use a multimodal model for description and questions, and **Azure Content Understanding** or Document Intelligence for reading documents. Specialised models still matter when you need exact bounding boxes, counts or very high speed.

## A worked example

One street photo, four tasks:

1. **Classification**: "street scene".
2. **Object detection**: five boxes labelled "car" and one labelled "bus", so you can count six vehicles.
3. **OCR**: the sign reads "MG Road".
4. **Captioning**: "A busy street with cars and a bus passing a road sign", which a screen reader can read aloud to a blind user.

Each task gives a different kind of output from the same pixels. The scenario tells you which one you need.

## Try it

1. Take a photo of a street, a shelf or your desk on your phone.
2. Write down what each task would return: one classification label, the objects a detector would box, any text OCR would read, and a one-sentence caption.
3. If you have a Microsoft Foundry project with a vision-capable model deployed, upload the photo in the model playground and ask "Describe this image and list any text you can read." Compare the answer with your notes.
4. Nothing new is created, so there is nothing to clean up.

## Exam tips

- "Count the cars in a car park" or "find where each item is": **object detection** (bounding boxes).
- "Read a street sign" or "digitise handwritten notes": **OCR**.
- "Describe the photo for screen readers": **image captioning** (description).
- **Face** is **limited access**; emotion and gender inference are **retired**. Detecting a face is not the same as recognising a person.
- Multimodal models now handle many vision tasks from a prompt; Azure Vision Image Analysis is legacy, with shutdown announced for 2028.

## Key terms

- **Pixel**: the smallest dot of an image, stored as colour values.
- **Convolutional neural network (CNN)**: a network that learns visual features with sliding filters.
- **Bounding box**: a rectangle that marks where a detected object is.
- **Segmentation**: labelling each pixel with the object or class it belongs to.
- **OCR**: optical character recognition, reading text from images.
- **Captioning**: generating a sentence that describes an image.
- **Multimodal model**: a model that accepts more than one kind of input, such as text and images.
