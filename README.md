# White Sketch Generator

![English (current language)](https://img.shields.io/badge/English-grey) [![切换到简体中文](https://img.shields.io/badge/%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-blue)](zh-CN/README.md) [![MIT License](https://img.shields.io/badge/License-MIT-blue)](LICENSE) [![Download ZIP](https://img.shields.io/badge/Download-ZIP-brightgreen?logo=github)](https://github.com/Stephan1108/white-sketch-generator/archive/refs/heads/main.zip)

`white-sketch-generator` is a Codex Skill for generating and editing transparent PNG hand-drawn line-art assets. It turns text descriptions, product interfaces, workflows, architecture diagrams, and other structured content into transparent line art that simulates quick strokes from a black wet-erase whiteboard marker.

The goal is not polished UI or vector illustration. The output should feel like real strokes made while explaining an idea during a meeting: rough, clear, slightly imperfect, and easy to understand. It must not show a real whiteboard, paper, wall, card background, or any other visible background. Except for the hand-drawn strokes, every pixel region must remain truly transparent.

![White Sketch Generator cover](resources/en.png)

## Quick start

1. Choose one language.

   - **English** · [View SKILL.md](english/SKILL.md) · [Raw file](https://raw.githubusercontent.com/Stephan1108/white-sketch-generator/main/english/SKILL.md)
   - **简体中文** · [View SKILL.md](zh-CN/SKILL.md) · [Raw file](https://raw.githubusercontent.com/Stephan1108/white-sketch-generator/main/zh-CN/SKILL.md)

2. Save that file as `.agents/skills/white-sketch-generator/SKILL.md` in your project. For use across projects, save it as `$HOME/.agents/skills/white-sketch-generator/SKILL.md`.
3. Invoke `$white-sketch-generator` and describe the sketch you need.

```text
$white-sketch-generator Draw a transparent meeting sketch with the exact labels "User" → "AI Agent" → "Tools" → "Result". Use a 7:5 canvas.
```

`SKILL.md` works on its own. To install the optional PNG inspection, sizing, and comparison helper, download and extract the ZIP, then copy the shared [scripts folder](scripts/) beside the `SKILL.md` you installed. The helper requires Python 3 and Pillow 9.1 or newer.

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

## How it works

The Skill gives the image tool a short prompt covering the sketch, layout, exact labels, and reference images. For an edit, it starts from the approved source image and specifies the requested changes and the areas to preserve. It checks the exported PNG before delivery.

In Codex, the Skill requests transparency through the built-in image tool. Codex manages the model for that tool. Both Image 2.5 API models support native transparency. Sunburst is a starting point for demanding layouts and precise edits, and Flare can serve for drafts or comparisons. [OpenAI Image 2.5 prompting guide](https://developers.openai.com/api/docs/guides/image-prompting?model=gpt-image-2.5)

## Canvas size

Specify a custom aspect ratio, such as `7:5` or `1.85:1`, or an exact output size, such as `1800×1000` pixels. If the image tool cannot generate at the requested dimensions, the Skill can fit the sketch on a transparent canvas while preserving its proportions. When you omit the ratio and size, the layout follows the content, with space for legible labels and safe margins.

## Usage examples

### Generate from text

```text
Draw a meeting sketch with four connected nodes labeled "User", "AI Agent", "Tools", and "Result" in that order.
Use an 1800×1000-pixel canvas and export a transparent PNG.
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
Change only "Data" to "Knowledge Base" in the left-hand card.
Keep all other text, structure, strokes, proportions, and transparency unchanged. Add no decoration.
```

### Regenerate

```text
Regenerate this image instead of incrementally editing the previous version.
Rebuild it from my latest confirmed content.
```

Quote any labels that must appear verbatim. For labels that the Skill needs to create, specify a language or let it follow the conversation. Handwriting stays readable at the intended output size.

## Delivery and QA

PNG is the default delivery format. An image is marked as a **final asset** only when its subject, structure, copy, transparency, style, and output specifications all pass QA.

- Inspect the exported PNG for real alpha, fully transparent pixels, and visible strokes. Sample blank margins and the unmarked interiors of closed shapes, then preview it on light and dark backgrounds to catch baked-in backgrounds, halos, and damaged fine lines.
- Check critical labels against the supplied text and verify that arrows reach the intended targets.
- For a strict local edit, compare the approved source and the edited version at their original canvas size, pixel by pixel outside the allowed edit region.

If a required check fails or cannot be performed, the Skill reports the affected check and marks the output as a candidate.

## Design principle

> Communicate the idea, not the pixels.

A meeting sketch should make the discussion understandable at a glance. When converting UI or structured images, the Skill preserves concepts, hierarchy, relationships, and important labels instead of reproducing every visual detail.
