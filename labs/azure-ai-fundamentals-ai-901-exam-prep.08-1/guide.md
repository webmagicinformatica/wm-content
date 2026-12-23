# Lab: Talk to a Foundry agent in voice mode and try Azure Speech

**Goal:** create an agent named `speech-agent`, turn on **Voice mode** so it listens and answers with speech through Azure Speech Voice Live, hold a short spoken conversation with it, and then use the Speech playground to transcribe a recording and hear one sentence in two voices.

**Where and cost:** your own Azure subscription, in the Microsoft Foundry portal (https://ai.azure.com) in your browser. About 20 minutes. You need a microphone and speakers or headphones on your computer. Voice sessions are billed for the audio and text tokens they process (Voice Live counts audio as tokens for each second), and the playground bills for the audio it processes; a few minutes of testing costs a few cents at most. Check the current Azure Speech pricing page for your region. End each voice session as soon as you finish.

**Before you start:** you need the Foundry project and the gpt-5.4-mini deployment from the earlier labs (or any gpt-5 or later chat deployment; use your own deployment name wherever this lab says `gpt-5.4-mini`). Use a browser that can use your microphone, such as Microsoft Edge or Google Chrome.

## 1. Create speech-agent and test it in text

1. Go to https://ai.azure.com, sign in and open your project. Make sure the **New Foundry** toggle in the top banner is on.
2. Select **Build** in the top menu, then the **Agents** tab, then **Create agent** (the button may read **Build an agent**). You can also start from the **Build an agent** tile on the project **Home** page.
3. Enter:
   - **Name:** `speech-agent`
   - **Interaction mode** (if you are asked): **Text**. You turn voice on in the next part.
4. Select **Create**. The agent playground opens.
5. In the configuration pane, check that **Model** shows your `gpt-5.4-mini` deployment.
6. In **Instructions**, replace any text with:

   ```text
   You are an AI agent that provides information about AI and related topics.
   You answer questions concisely and precisely.
   ```

7. Select **Save**.
8. In the chat box, type `What can you help me with?` and press Enter. Expect a short answer about AI topics.

## 2. Turn on Voice mode

1. In the configuration pane, under the model, find **Voice mode** and turn it on. If the configuration pane is hidden, select the cog (settings) icon to open it.
2. Review the voice settings that appear. Labels can change, but you should find:
   - **Speech input** settings: how your speech is transcribed, the language (for example auto-detect), and turn detection, which decides when you have finished speaking.
   - **Speech output** settings: the **Voice** list and options such as playback speed.
3. Open the **Voice** list and preview two or three voices. Pick one you like.
4. Select **Save**. Turning on Voice mode connects the agent to Azure Speech Voice Live; the agent keeps its instructions and model.

## 3. Hold a spoken conversation

1. In the agent playground, select **Start** (or **Start session**). When the browser asks for permission to use the microphone, select **Allow**.
2. Wait until the status shows **Listening...**, then say: "How does speech recognition work?"
3. The status changes to **Speaking...** and you hear the answer. Select the **cc** (captions) button to see the text as it is spoken.
4. When it shows **Listening...** again, ask: "How does speech synthesis work?"
5. Optional: while the agent is speaking, start talking. It should stop and listen to you. This is interruption handling.
6. Select the **X** (end session) icon. The session ends and the **transcript** of both questions and answers appears. Read it and check that your questions were transcribed correctly.

If the agent doesn't hear you, check the microphone permission in your browser's address bar and the input device in your computer's sound settings, then start a new session.

## 4. Try the Speech playground

1. Select **Build**, then **Services** in the left menu, then **Speech**. (If the menu has moved, look for **Speech** among the Foundry Tools services.)
2. Open the **speech to text** (real-time transcription) playground.
   - If the page offers a sample audio file, select it. Otherwise, choose the option to record with your microphone and say: "The quick brown fox jumps over the lazy dog."
   - Read the transcript. Look at the extra details the page shows, such as the JSON result with timing for the words.
3. Go back and open the **text to speech** (voice gallery) playground.
4. In the text box, type:

   ```text
   Speech synthesis turns written text into natural-sounding audio.
   ```

5. Choose a voice, for example an English (United States) neural voice, and select **Play**.
6. Choose a different voice (for example a different gender or a different English locale, such as English (India)) and select **Play** again. Compare the pronunciation, speed and tone.

## Check your work

You are done when:

- `speech-agent` answered both spoken questions ("How does speech recognition work?" and "How does speech synthesis work?") in voice mode, and the session transcript shows both turns;
- the Speech playground transcribed your recording or the sample file;
- you heard the same sentence in two different voices.

## Clean up

- Make sure every voice session has ended (select the **X** icon), because an open voice session keeps processing, and billing for, audio.
- Delete `speech-agent` if you won't use it again: in **Build** > **Agents**, select the agent's **...** menu and choose **Delete**. An idle agent costs nothing, so you can also keep it.
- The playground creates nothing to delete. Keep the Foundry project and the gpt-5.4-mini deployment for the next labs.
