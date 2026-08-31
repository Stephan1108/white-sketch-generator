# White Sketch Generator

English | [简体中文](zh-CN/README.md)

`white-sketch-generator` is a Codex Skill for generating and editing transparent PNG hand-drawn line-art assets. It turns text descriptions, product interfaces, workflows, architecture diagrams, and other structured content into transparent line art that simulates quick strokes from a black wet-erase whiteboard marker.

The goal is not polished UI or vector illustration. The output should feel like real strokes made while explaining an idea during a meeting: rough, clear, slightly imperfect, and easy to understand. It must not show a real whiteboard, paper, wall, card background, or any other visible background. Except for the hand-drawn strokes, every pixel region must remain truly transparent.

![White Sketch Generator](resources/en.png)

## Quick start

1. Download [Skill.md](english/Skill.md).
2. Save it as `.agents/skills/white-sketch-generator/SKILL.md` in your project. For personal use across projects, save it under `$HOME/.agents/skills/white-sketch-generator/SKILL.md` instead.
3. Then invoke it with `$white-sketch-generator` and describe the sketch you need.

Example:

```text
$white-sketch-generator Draw a transparent 16:9 meeting sketch of User → AI Agent → Tools → Result.
```

## Core capabilities

- Text generation: organize an idea, process, or system description into a whiteboard diagram.
- Reference conversion: preserve major objects, hierarchy, relationships, order, and important copy while translating polished visuals into meeting-sketch form.
- Local editing: change only a specified region, label, color, size, or arrow while keeping everything else intact.
- Text replacement: preserve user-provided copy exactly and repair typos, omissions, extra text, malformed characters, or clipping with scoped edits.
- Style transfer: extract only the requested line quality, composition, stroke style, material, or mood without copying the reference subject by default.
- Background extraction and compositing: create transparent assets that can be overlaid on slides, documents, websites, and other backgrounds.

## Default visual language

- The image is a transparent PNG hand-drawn line-art asset that only simulates quick strokes from a black wet-erase whiteboard marker.
- Primary ink color is `#333333`; anti-aliased edges may include nearby semi-transparent blended colors.
- Strokes are thin to medium-thin and visibly imperfect.
- Geometry is slightly crooked, with uneven spacing and imperfect alignment.
- Arrowheads point clearly to their targets, and icons use simple doodle outlines.
- Shapes use outlines only by default, with no shadows, gradients, textures, or decorative fills.
- The canvas and all unmarked areas inside cards, buttons, nodes, icons, and labels remain truly transparent.

The image must not contain a real whiteboard, paper, wall, card background, or any other visible background. Except for the hand-drawn strokes, every pixel region must remain truly transparent. The whiteboard is only a stroke and material reference, not a visible object in the image.

## Supported task modes

The Skill first classifies the request into one of these modes:

| Mode | Behavior |
| --- | --- |
| New generation | Build the subject, structure, and composition from a text description |
| Reference-based generation | Preserve semantic structure while converting the visual style |
| Local edit | Change only the region or variable explicitly requested |
| Text replacement | Replace exact copy while preserving other text and composition |
| Background extraction | Keep valid strokes and turn the background into real Alpha transparency |
| Style transfer | Use only the specified visual qualities from a reference image |
| Compositing | Insert or combine an asset while matching scale and visual relationships |

## Reference-image roles

When several images are provided, each image should have exactly one role:

- `content reference`: preserve semantic structure, objects, relationships, order, and important text.
- `style reference`: extract only line quality, composition, stroke style, material, or mood.
- `edit target`: serve as the image to edit; all unspecified areas must remain intact.
- `compositing input`: provide an asset to insert or combine while matching perspective, scale, lighting, or visual relationships.

If a reference role is unclear and different interpretations would materially change the result, the Skill asks for clarification.

## Execution model

Every task uses seven separate layers so stable style rules, current content, and incremental changes do not get mixed together:

```text
System / Skill Rules
Master Prompt
Task Prompt
Reference Manifest
Delta Prompt
Output Contract
QA Checklist
```

- `Master Prompt` defines the stable meeting-sketch visual baseline.
- `Task Prompt` describes the complete generation or editing request for the current run.
- `Reference Manifest` assigns one role to each input image.
- `Delta Prompt` records only changes from the current approved version.
- `Output Contract` separately defines purpose, canvas, transparency, text handling, format, and save location.
- `QA Checklist` checks the actual output for visual quality, structure, copy accuracy, and Alpha transparency.

## Layout defaults

User-specified dimensions, aspect ratio, and destination always take priority. Otherwise:

- Left-to-right flows, multi-column architectures, and slide overlays: landscape `16:9` or `3:2`.
- Top-to-bottom flows, long sequences, mobile layouts, and portrait documents: portrait `4:5` or `2:3`.
- One concept, a circular relationship, a few nodes, or a thumbnail: square `1:1`.

For dense content, the Skill expands the canvas or simplifies secondary details instead of sacrificing text legibility.

## Usage examples

### Generate from text

```text
Draw a meeting sketch of User → AI Agent → three Tools → Result.
Use a landscape 16:9 canvas, preserve all English labels exactly, and export a transparent PNG.
```

### Convert a reference image

```text
Turn this UI into a meeting-whiteboard sketch.
Use the image as a content reference. Preserve the main workflow, node order, and important text.
Remove colors, shadows, logos, and decorative controls.
```

### Separate content and style references

```text
Image 1 is the content reference. Preserve its workflow structure and text.
Image 2 is the style reference. Use only its line quality and stroke style; do not copy its subject.
```

### Make a local edit

```text
Change only "Data" to "Knowledge Base" and make the right-hand arrow point to Result.
Keep all other text, structure, strokes, proportions, and transparency unchanged. Add no decoration.
```

### Regenerate

```text
Regenerate this image instead of incrementally editing the previous version.
Rebuild it from my latest confirmed content.
```

The Skill uses English by default. If the user provides content in another language or explicitly requests another language, it preserves the original text without translating, abbreviating, rewriting, changing punctuation, or altering numbers. Legibility takes priority over exaggerated handwriting realism, and English characters must not be deliberately distorted.

## Delivery and QA

PNG is the default delivery format. An image is marked as a **final asset** only when its subject, structure, copy, transparency, style, and output specifications all pass QA.

A transparent PNG must pass inspection of the actual file:

- The file has an Alpha channel, usually `RGBA` or an equivalent mode.
- The image contains fully transparent pixels where `alpha=0`.
- Transparency is not simulated with a white, gray, or black background or a checkerboard baked into the pixels.
- Unmarked areas inside closed shapes are also transparent.
- Transparent edges have no visible white halo, black fringe, or damaged fine lines.

Important strings are compared with the user's source character by character, including numbers, case, punctuation, spaces, and line breaks. If copy or transparency fails, the output is clearly marked as a **candidate direction** or a **draft that failed QA**, with the failed checks reported.

## Design principle

> Communicate the idea, not the pixels.

A meeting sketch should make the discussion understandable at a glance. When converting UI or structured images, the Skill preserves concepts, hierarchy, relationships, and important labels instead of reproducing every visual detail.
