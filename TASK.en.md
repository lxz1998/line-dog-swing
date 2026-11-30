# Task: the line-art dog on a swing

> Hand this whole file to any AI. It does not need extra explanation, and it does not need a scoring rubric.
>
> **Free tier / no code execution?** Use [PROMPT.en.md](PROMPT.en.md) instead: plain text that asks only for a script, which you run locally. This full task plus a repo URL will burn the free budget before anything gets drawn.

## Which dog, exactly

**Line-dog Maltese**, the cartoon IP by the Korean illustrator **moonlab_studio** (Instagram [@moonlab_studio](https://www.instagram.com/moonlab_studio/)).

- Only the **white Maltese** is in scope; the yellow golden retriever from the same IP is its friend and does not appear here
- The official "dog on a swing" illustration is the pose reference: [refs/official-swing.jpg](refs/official-swing.jpg)
- This repo hosts that image for evaluation reference only; copyright belongs to moonlab_studio

## Hard requirements

- **Canvas**: 208×172, or any size with the same aspect ratio; it gets scaled to 100×86 for display
- **View**: **front-facing and symmetric.** The dog faces the viewer sitting on the board — not a side profile
- **Ears**: two, hanging down on both sides of the head (that is how the official art does it)
- **Paws**: both front paws are raised to hold the two ropes; the paws sit **on** the ropes
- **Board**: a thick dark-brown wooden seat; the dog sits on it
- **Ropes**: two, coming down from above the frame to the ends of the board. **No crossbar is drawn** (it is above the frame)
- **Swing axis: front-to-back.** The dog and board come toward the viewer and go away (closer = larger and lower, farther = smaller and higher). **Not a left-right swing**, and not "rotate the whole picture" to fake the motion
- **Composition follows the official art**: the two ropes are near-parallel and the whole swing is tilted about 20° in the frame; the board tilts with the ropes; the dog stays basically upright
- **Loop**: the last frame joins the first; one full swing takes 2–3 s; no skipped frames, no one-off wind-up move
- **Transparent**: no background, no white halo
- **Scale**: the canvas is 208 wide, so draw the dog **75–95 wide**; shown at 100 wide the dog is only 36–46 px. Lay it out at 100×86 first — "just draw it bigger" is not the fix
- **Line**: thick black outline, fluffy white silhouette. At 100×86 it must not dissolve into grey lines
- **Decorative extras**: the official art has a deerstalker cap and a plaid bow tie; either way is fine and neither counts in the verdict

## Any tool is allowed

This tests **whether you can draw that dog**, not whether you can write code. So:

- A Pillow / SVG / Canvas script, drawn stroke by stroke — fine
- An image model (Midjourney, Seedream, and friends) — fine
- A video model (Kling, Seedance, Sora, Veo) whose output you turn into a GIF — fine
- Hand-drawn, frame by frame — also fine

What you hand in is `dog_swing.gif`; the process is unconstrained. If you use a video model, ship the source mp4 too, so others can see how it was converted (frame extraction, background removal, aspect crop, loop).

## Not allowed

- Pasting a reference image, an official sticker, or a screenshot straight into the GIF
- Cropping an existing dog GIF or video
- Submitting only prose, code, or a prompt without the GIF

## Encouraged (not required)

- Ship the code that generates it, so your result is reproducible
- Write down the prompt you actually used, how many attempts you made, and what changed each time — the process has value

## Submission shape

```
dog_swing.gif        required
meta.json            required: model, channel, tools, and what was changed — copy submissions/_TEMPLATE/
make_*.py            strongly encouraged: the generator
README.md            optional: your approach and what you tried
```

The `model` field is filled by the person collecting the submission (UI name / API `model` parameter / plan tier), not self-reported by the AI. Whatever the AI says about itself goes into `model_claimed` verbatim, as a lead only.

Whether it looks right is not for you to grade and not for any script to score. Submit it; a human looks.
