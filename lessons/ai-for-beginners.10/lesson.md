# Use AI on images and screenshots: read, extract and explain

You have a crumpled shop receipt for an expense claim, a screenshot of an error message your laptop keeps showing, and a photo of a whiteboard from this morning's meeting. Typing all of that out would take a while. Modern AI assistants can read images, so you can hand them over directly. They are fast and helpful at this, and they also make particular kinds of mistakes you need to know about.

## Assistants can see

Modern assistants such as ChatGPT, Claude, Gemini and Microsoft Copilot are **multimodal**: they accept more than text. You can upload or paste an image or a screenshot, and the assistant can:

- **read text** in it, including printed text and often handwriting;
- **read tables**, such as a price list or a receipt;
- **read charts** and describe the trend;
- **describe what is in a photo**.

On a phone, you can usually take the photo straight from the assistant's app.

## Useful everyday jobs

| You have | Ask for |
|---|---|
| A photo of a receipt | A table: item, quantity, line total, plus the total |
| A screenshot of an error | What the error means, the likely cause and what to try |
| A chart from a report | The key trend in two sentences, with the values it read |
| A whiteboard photo | Tidy meeting notes with action points |
| A screenshot of a form | A list of the fields and what each one needs |

## Be specific

As with any prompt, say exactly what you want and in what format:

> Extract every item from this receipt as a table with columns: item, quantity, line total. Add the total at the end. If any value is hard to read, write "check" instead of guessing.

Two habits help a lot:

- **Crop to the part that matters.** A screenshot of your whole screen gives the model many things to look at. Crop it to the error message, or to the receipt itself.
- **Ask it to flag what it can't read**, so a guess doesn't hide inside a confident table.

## Where it fails

Image reading has its own failure modes:

- **Small or blurry text gets misread.** A 3 becomes an 8, a 1 becomes a 7, a comma becomes a full stop.
- **Unreadable cells get invented.** If part of a receipt is torn or faded, the model may fill it with a plausible value instead of saying it can't read it.
- **Counting goes wrong.** Ask how many people are in a photo or how many boxes are on a shelf, and the number is often off.
- **Chart scales get misread.** The model may read values from the wrong axis, or miss that an axis doesn't start at zero.

## Check what it extracted

Treat extracted numbers as a first draft:

1. **Compare the numbers with the image**, especially **totals and dates**.
2. **Add up line items yourself** and compare with the printed total. If they don't match, something was misread.
3. **Look closely at anything it flagged**, and at any value that seems too neat.

## Privacy

Screenshots often contain more than you notice: names, email addresses, account numbers, other open tabs, notifications. Before you upload, **crop, or cover with a solid box**, anything personal. Blurring is not enough, because blur can sometimes be reversed. Most phones and computers have a built-in editor that can crop and mark up a screenshot. The same rule applies as for any file: nothing confidential goes into a consumer AI app.

## Worked example: a receipt for an expense claim

You photograph a café receipt and ask for a table of items, quantities and line totals, plus the total, with "check" for anything hard to read.

The table comes back:

| Item | Quantity | Line total |
|---|---|---|
| Masala chai | 2 | 60 |
| Veg sandwich | 1 | 120 |
| Cookie | 1 | check |
| **Total** | | **240** |

The model flagged the cookie's line total, because a crease runs through it. You look at the photo: it is 60. The two chai cost 60 in all. Then you add up: 60 + 120 + 60 = 240, which matches the printed total. Now you know the table is right.

Without the "check" rule, the model might have written 30 or 90 for the cookie, and the table would still have looked tidy.

## Try it

1. Take a photo of any receipt, or a screenshot of a chart from a public report.
2. Crop it to the part that matters, and cover anything personal with a solid box.
3. Upload it and ask for a table, with "check" for anything hard to read.
4. Add up the line items yourself and compare them with the printed total.
5. Note in your AI notes what it misread, if anything.

Clean up: delete the image or the chat from the assistant if you don't want it kept.

## Common mistakes

- **Uploading a full-screen screenshot** instead of cropping.
- **Not asking it to flag unreadable values.**
- **Trusting extracted totals and dates without checking.**
- **Sharing screenshots with names or account numbers** visible.

## Key terms

- **Multimodal**: able to work with more than one kind of input, such as text and images.
- **Extract**: pull specific information out of an image or document into a usable form.
- **Crop**: cut an image down to the part that matters.
- **Cover**: hide part of an image under a solid box so it can't be read. Blurring is weaker, because it can sometimes be reversed.
