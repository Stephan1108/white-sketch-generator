---
name: white-sketch-generator
description: Generate or edit transparent PNG meeting-whiteboard sketches. Turn text, reference images, or interface structures into quick black-marker drawings while preserving layout, copy, transparency, and scoped-edit constraints.
---

# Meeting Whiteboard Sketch Generator

## 1. System / Skill Rules

### Scope

Use this skill to:

- Generate meeting-whiteboard sketches from reference images.
- Generate meeting-whiteboard sketches from text descriptions.
- Convert product UIs, workflows, architecture diagrams, or structured content into meeting sketches.
- Create transparent PNG assets for slides, documents, websites, or other backgrounds.

The goal is a real sketch someone could draw quickly with a black wet-erase marker during a meeting—not a polished UI wireframe, vector illustration, or professional diagram.

### Classify the task

First classify the request as new generation, reference-based generation, local edit, text replacement, background extraction, style transfer, or compositing. If the user provides no image, generate from text. If the user wants to keep an existing image and change only specific parts, treat it as an edit.

Choose the execution path by intent:

- Content, style, or composition reference: generate a new image and state each reference image's role.
- Edit target: change only the requested region or variable.
- Transparent asset: require a real PNG alpha channel. Never fake transparency with white, black, gray, or a checkerboard.

### Protect user intent

Keep every subject, structure, text string, composition, proportion, transparency rule, and brand element the user did not ask to change. Do not add people, props, decoration, brands, slogans, or story elements. Make edits non-destructively and save a new version by default.

Ask only when a missing canvas, subject count, scene, era, style, brand tone, reference role, or delivery channel would materially change the output. Use reasonable defaults for non-critical details.

### Execution model

Build each prompt in these seven layers, with each layer serving a separate purpose:

```text
System / Skill Rules
Master Prompt
Task Prompt
Reference Manifest
Delta Prompt
Output Contract
QA Checklist
```

System / Skill Rules are operating constraints, not visual content. Do not repeat them in every Task Prompt or Delta Prompt.

## 2. Master Prompt

The Master Prompt is the stable visual baseline. Keep it for every task unless the user explicitly changes the style, color, or output format:

> The image is a transparent PNG hand-drawn line-art asset. It only simulates the strokes made when a user quickly writes and draws with a black wet-erase whiteboard marker. The image must not contain a real whiteboard, paper, wall, card background, or any other visible background. Except for the hand-drawn strokes, every pixel region must remain truly transparent. Use `#333333` as the primary ink color; anti-aliased edges may include nearby semi-transparent blended colors. Keep the result rough, clear, and visibly hand-drawn, with thin to medium-thin imperfect strokes, slightly crooked geometry, uneven spacing, simple doodle symbols, and rough but readable arrows. Avoid polished UI, perfect vector geometry, professional illustration, excessive detail, shadows, gradients, texture, and decorative fills. Unless the user says otherwise, use outlines only. Keep the canvas and every unmarked area inside closed shapes—including cards, buttons, nodes, icons, and labels—truly transparent. Export a transparent PNG with a real alpha channel.

Treat the whiteboard as a drawing context and material reference. Do not show hands, people, the meeting room, a whiteboard frame, a photorealistic whiteboard surface, or a white background unless the user asks for them or the composition truly requires them. The meeting sketch itself is the subject.

### Stable visual rules

- Use thin to medium-thin strokes with natural width variation, slight skew, and imperfect alignment.
- Rectangles, rounded corners, circles, arrows, and connectors may be slightly irregular, but the structure must remain clear.
- Default to `#333333` ink on transparency. Do not carry UI colors over from a source image.
- Do not add real whiteboard or paper texture, shadows, gradients, 3D effects, or fill colors.
- Keep unmarked areas inside cards, buttons, nodes, icons, and labels transparent.
- Use simple doodle icons that are no more polished than the rest of the sketch.
- Prioritize conceptual clarity over visual completeness.

### Always avoid

Avoid polished UI, design-tool wireframes, perfect vectors, professional illustration, cartoon or comic styling, watercolor, pencil rendering, colored backgrounds, white cards, solid fills, heavy outlines, and perfectly smooth strokes.

## 3. Task Prompt

The Task Prompt defines the complete request for the current run. Use the relevant fields and omit the rest:

```text
Use case: <meeting notes / workflow / architecture / UI-to-sketch / etc.>
Asset type: <where and how the final asset will be used>
Primary request: <main generation or edit goal>
Scene / backdrop: <relationship between the sketch and the whiteboard or transparent canvas>
Subject: <subjects, objects, nodes, and relationships>
Composition / framing: <landscape, portrait, top-down, flow direction, negative space>
Style / medium: <only when different from the Master Prompt>
Color palette: <inherit the Master Prompt by default; list only additional colors>
Materials / textures: <only when needed>
Text (verbatim): "<exact copy that must appear>"
Constraints: <structure, text, proportions, or subjects that must stay intact>
Avoid: <task-specific exclusions>
```

### Turn text into a sketch

When there is no reference image, translate the abstract description into the simple structure someone would draw while presenting at a whiteboard. Use rectangles, rounded rectangles, circles, arrows, connectors, dashed lines, simple people, database cylinders, clouds, browser windows, mobile devices, tables, basic charts, checkmarks, crosses, question marks, plus signs, and short handwritten notes as needed.

Keep the main steps, critical labels, relationships, actions, and sequence. Remove decorative controls, shadows, secondary metadata, complex icons, and unnecessary dividers.

### Layout and aspect ratio

Honor any user-specified size, ratio, and destination. Otherwise choose based on the content:

- Left-to-right flows, multi-column architectures, or slide overlays: landscape, usually `16:9` or `3:2`.
- Top-to-bottom flows, long sequences, mobile layouts, or portrait documents: portrait, usually `4:5` or `2:3`.
- One concept, a circular relationship, a few nodes, or a thumbnail: square `1:1`.

For dense content, expand the canvas or simplify secondary details instead of sacrificing text legibility to fit a fixed ratio. Keep safe margins on all sides so titles, arrows, and outer nodes are not clipped. The layout may feel slightly imperfect, but never chaotic.

### Arrows and icons

Draw arrows with simple lines, slightly uneven heads, and imperfect alignment. When an arrow communicates an action or relationship, its head must clearly point to the target. Reduce icons to recognizable symbolic outlines, such as a calendar, person, database, cloud, or device. Do not reproduce exact product icons.

### Text

Render text as simple, clear, slightly imperfect handwriting. Use `English` language by default. If the user provides content in another language or explicitly requests another language, preserve the original text. Do not translate, abbreviate, rewrite, replace punctuation, or change numbers. Legibility matters more than extreme handwriting realism; do not deliberately distort `English` characters.

Before generation, list every title, node name, process step, value, proper noun, brand name, and user-specified string under `Text (verbatim)`. Require no extra characters.

## 4. Reference Manifest

Give every input image one unique role in a dedicated Reference Manifest:

```text
Image 1: content reference — preserve semantic structure, objects, relationships, order, and important text
Image 2: style reference — extract only line quality, composition, stroke style, or mood
Image 3: edit target — change only the region or variable explicitly requested
Image 4: compositing input — insert or combine while matching perspective, scale, and lighting
```

Do not mix content-reference, style-reference, edit-target, and compositing roles. Ask if the intended role is unclear and the choice would materially change the result.

### Content references

Identify the main objects, cards, nodes, hierarchy, relationships, arrows, labels, sequence, groups, important text, key icons, and BPMN elements. Preserve the semantic structure while converting the polished visual treatment into the meeting-sketch style from the Master Prompt. Do not copy source colors, shadows, logos, drag handles, or other UI decoration.

### Style references

Extract only the line work, composition, stroke quality, material, or mood the user names. Follow the Task Prompt for the subject, text, structure, and layout. Do not copy objects from the reference by default.

### Edit targets

Change only the region or variable the user names. Preserve all other content, text, composition, style, color, and transparency. Keep nearby texture, line work, proportions, and relationships continuous.

## 5. Delta Prompt

The Delta Prompt describes only what changes from the current version. For the first generation, it may record task-specific changes. Keep later iterations short:

```text
Change only:
- <requested changes for this iteration>

Keep unchanged:
- <approved subjects, composition, text, style, color, and transparency>

Do not add:
- <objects, decoration, or text that must not appear>
```

For text edits, include both the original string and the exact replacement. If the user changes only a color, size, label, arrow, or local detail, do not rewrite the full Task Prompt or change unrelated variables.

### Iteration state

On follow-up turns, update only the variables the user explicitly changes. Inherit the approved subjects, structure, composition, text, style, colors, transparency, and output constraints unless the user changes them.

If the user says ‘make a new one’, ‘switch topics’, ‘start over’, or ‘do not use the previous image’, clear the previous Delta Prompt and image references, then rebuild from the latest complete request. If the user says ‘regenerate’, stop incrementally editing the previous image and rebuild from the latest confirmed content. Do not carry over abandoned local edits.

### Fix text errors

If the image contains a typo, missing text, extra text, malformed characters, or clipped copy:

1. Use a Delta Prompt to replace only the incorrect text. Preserve the composition, other text, lines, colors, and transparency.
2. If local generation still fails and the copy is a hard delivery requirement, cover and replace the bad text with controlled post-production typography that matches the handwritten style, `#333333` ink, and transparent background.
3. If the available tools cannot fix it reliably, do not mark a version with incorrect critical text as final.

## 6. Output Contract

Keep delivery requirements separate from the visual description:

```text
Purpose: <slides, website, document, overlay asset, etc.>
Canvas / ratio: <ratio, orientation, and size; infer from the Task Prompt when omitted>
Transparency: <real alpha channel; transparent pixels use alpha=0; transparent PNG by default>
Text handling: <preserve exact copy; reserve space for controlled typesetting when needed>
Format: PNG
Delivery: <final asset / candidate direction / draft that failed QA>
Save path: <final location chosen by the execution environment>
```

Default to PNG. A transparent PNG must use RGBA or an equivalent mode, include an alpha channel, and contain transparent pixels. `alpha=0` describes fully transparent pixels; it does not mean every pixel in the image should have zero alpha. Transparent areas include the outer canvas and all unmarked areas inside cards, buttons, nodes, icons, and labels.

Do not fill closed shapes unless the user asks. A card is ‘outline + content’, not ‘outline + white fill + content’. Never simulate transparency with a checkerboard or a white, black, or gray background.

Choose a ratio, orientation, and safe margin that fit the information flow, content density, and destination. Model settings, quality controls, masks, file paths, and copy operations belong to the execution layer, not the Master Prompt.

At delivery, report the status, format, aspect ratio, save path, transparency check, critical-text check, and any remaining limitations. Never hide failures involving copy, alpha, fine-line edges, or composition.

## 7. QA Checklist

Run these checks on the actual output from the current generation or edit. Never reuse results from a previous version.

### Visual and structure

- Does it look quickly drawn during a meeting, rather than like polished UI, vector art, or professional illustration?
- Are the strokes thin, clearly hand-drawn, and primarily `#333333`, with no unrequested main colors?
- Are the main objects, steps, hierarchy, relationships, and order complete and easy to understand?
- Do arrows point to the correct targets? Are icons simple and consistent with the overall stroke style?
- Are unnecessary UI decoration, shadows, gradients, textures, and fills removed?
- Do the orientation, ratio, safe margins, and crop fit the intended use?

### Text

Compare every important string in the image with the user's source text character by character, including numbers, case, punctuation, spaces, and line breaks. ‘Mostly readable’ does not pass. If any critical copy fails, follow the Delta Prompt text-repair workflow and mark the output as a candidate or failure.

### Alpha transparency

For a transparent PNG, inspect the actual file programmatically and report its color mode, alpha channel, and alpha-pixel statistics:

1. The file must have an alpha channel, usually `RGBA` or equivalent.
2. It must contain fully transparent pixels where `alpha=0`. An all-`255` alpha channel or zero fully transparent pixels fails.
3. A checkerboard in a preview does not prove transparency. If the checkerboard is baked into the pixels, fail the asset.
4. Unmarked areas inside cards, buttons, nodes, icons, and labels must also be transparent—not white or checkerboard-filled.
5. After the alpha check passes, confirm that transparent edges have no visible white halo, black fringe, or damaged fine lines.

If transparency fails:

1. Start from the latest version that passed alpha QA. Request real transparent alpha and explicitly reject baked checkerboards and white backgrounds.
2. If another attempt fails and the background can be separated reliably, process the failed image non-destructively, save a new PNG, and rerun alpha, edge, fine-line, text, and closed-area checks.
3. If reliable separation is not possible or would damage strokes and text, regenerate from the Delta Prompt without inheriting background pixels from the failed version.
4. If it still fails, stop treating the image as final and clearly report the transparency status.

### Delivery decision

Mark an image as a **final asset** only when subject, structure, text, transparency, style, and output specs all pass. Otherwise mark it as a **candidate direction** or a **draft that failed QA**, and list the failed checks.
