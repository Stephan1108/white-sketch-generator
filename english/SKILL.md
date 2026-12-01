---
name: white-sketch-generator
description: Generate or edit transparent PNG meeting sketches from text, diagrams, or reference images. Use for loose marker line art with readable labels, preserved structure, custom aspect ratios or pixel dimensions, and scoped edits.
---

# White Sketch Generator

Create a canvas of quick handwritten marker strokes suitable for a meeting, slide, or document. Default to transparent PNG with thin, slightly uneven `#333333` outlines, simple doodle icons, and clear arrowheads. Keep unmarked space transparent, including inside cards, nodes, and lettering counters. A whiteboard describes the stroke style only. Leave out boards, surfaces, painted backgrounds, fills, shadows, and UI decoration unless the user asks for them. Follow user-specified colors and style when provided.

## Plan the image

Use the user's request, image inputs, and current approved version to pick a route:

| Request | How to proceed |
| --- | --- |
| New sketch from text | Identify the main nodes, directed connections, groups, and literal labels. Leave out decoration and secondary metadata. |
| Reference-to-sketch | Assign images by input order. Use a content reference for structure and important copy, and a style reference for the requested visual attributes. Preserve arrow direction and grouping. |
| Local edit or text replacement | Edit the latest approved target unless the user selects another. Identify the area and the single requested change or related change set. Record the old and new text verbatim for text replacements. |
| Background extraction | Keep the source strokes, crop, and layout. Remove only the background, including any baked-in checkerboard, without destroying antialiased edges. |
| Style transfer or compositing | Specify the base image, supporting inputs, placement, and which style attributes or elements should carry over. Preserve the base structure and transparency unless the user requests a change. |

Ask only when missing information materially changes the result. Use the latest approved source for follow-up edits. A request to start over or switch subjects resets the edit target and old changes.

Build a short prompt for the chosen route. Describe the canvas, main content, directed links, and exact labels with their locations. Then add marker style and transparency constraints. Include reference roles and preservation constraints only where applicable. Tool arguments, paths, and QA stay in the execution workflow.

Keep supplied labels verbatim unless the user requests a rewrite or translation. For labels the user did not supply, use their requested language, then the request language, then English. Place each critical label in quotes and specify its location and count where useful. For dense text or exact IDs, numbers, and multilingual labels, enlarge or reserve clear text areas. If accuracy is essential and the raster text is unreliable, place the approved copy in a separate transparent text layer using a font with the required glyphs. Preserve nearby marks if replacing existing text. Check the rendered result against the source strings.

## Canvas and custom sizing

- Accept any positive aspect ratio the user specifies, such as `7:5`, `7：5`, or `1.85:1`, or an exact pixel size such as `1800×1000` or `1800x1000`. Interpret a ratio as width to height. An exact pixel size determines both dimensions and ratio. Ask which to use if the user gives conflicting requirements.
- Preserve the source canvas for edits, background extraction, or compositing onto an existing base unless the user asks to resize it. For a new sketch with no specified canvas, use `16:9` or `3:2` for horizontal flows, `4:5` or `2:3` for vertical flows, and `1:1` for a compact subject. Reflow or simplify dense content within a fixed canvas.
- Ask the tool for the requested size or a supported resolution of the same ratio. Plan margins for the intended final canvas. If the renderer returns another size, fit the artwork proportionally and center it on a transparent canvas. Avoid cropping, stretching, or upscaling by default. Check the final file's dimensions. For an impractical ratio or output size, explain the limitation and present a close alternative for approval before treating it as final.

## Generate or edit

- **Codex built-in image tool:** Set `transparent_background=true` for transparent assets, where exposed. Preserve the returned alpha and save the selected output to the requested destination. Use `generate` for new artwork and `edit` with the actual source for revisions. Use only supported tool parameters and report the tool route if it does not expose the backend model.
- **OpenAI Images API, when selected:** Use `background="transparent"` and `output_format="png"` for transparent output. For GPT-Image-2.5, start with `gpt-image-2.5-sunburst` when layout, small labels, or edit precision matter. Try `gpt-image-2.5-flare` for fast drafts or to compare latency on the same task. Use a supported `size` and test a higher `quality` if small strokes or labels are unclear at the intended size. See the [GPT-Image-2.5 prompting guide](https://developers.openai.com/api/docs/guides/image-prompting?model=gpt-image-2.5).
- If a tool with native transparency returns invalid alpha, retry with native transparency using the full brief for a new image or the approved source for an edit. If that retry fails or native alpha is unavailable, separate the background only if fine strokes and edges can be preserved. Validate the new PNG, or keep the best candidate and report the failure when reliable recovery is unavailable.
- For a strict local edit, use a mask when supported and guide the model with a narrow prompt. For pixel-level preservation, place only the inspected patch on the original canvas and verify the region outside the edit. Check that lines meet correctly, transparency is intact, and labels fit. Verify the local change before fitting any new canvas. If the user asks for an additional size, keep the verified original-size edit and export a separate fitted copy. Preserve the original file.

## Validate and deliver

1. Open the saved file. Check format, dimensions or ratio, and visible ink. For transparent output, verify real alpha and fully transparent pixels, then sample intentional blank areas outside and inside shapes. Preview over light and dark backgrounds for painted fills, halos, and lost thin strokes.
2. Compare important text character by character. Verify node order, groups, arrow endpoints, and safe margins. If a strict local edit was requested, verify that pixels outside the intended edit are preserved.
3. Give the final file path, actual pixel dimensions or ratio, and any outstanding checks. If the file or a required check is unavailable, report the output as a candidate and identify the unverified item.

If the bundled Pillow helper is installed, resolve `scripts/png_tools.py` relative to the installed `SKILL.md`. From a repository checkout, use the shared script at the repository root. Run the examples from the directory containing `scripts/`, using actual image paths. A strict patch must align to the original canvas before applying. Region bounds are `left,top,right,bottom`, with right and bottom exclusive. If the helper is unavailable, use equivalent local image tools where available.

```sh
python3 scripts/png_tools.py fit draft.png final.png --ratio 7:5
python3 scripts/png_tools.py check final.png --ratio 7:5 --transparent-point 0,0
python3 scripts/png_tools.py compare original.png edited.png --region 40,70,180,120
```

Use `--size 1800x1000` for exact pixels. Use the helper's `patch` command to copy an already aligned region into a new PNG. Fitting only changes geometry. Run the check on real blank areas of the content as well as any new transparent margin.
