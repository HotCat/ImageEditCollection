---
name: rgbmocap-minimax-h3-motion-context
description: Turn RGBMoCap dance motion into a finger-aware clay-motion reference and a segmented MiniMax H3 Motion Context character-replacement video using a supplied character sheet and background. Use when a user wants this RGBMoCap-to-ComfyUI motion-transfer pipeline.
---

# RGBMoCap to MiniMax H3 Motion Context

Use this workflow to reconstruct a dancer with RGBMoCap, export and verify a humanoid FBX with calibrated finger motion, then transfer that performance to one supplied character in a supplied setting with the MiniMax H3 Motion Context workflow.

Keep each stage's source and result. Do not overwrite user video, FBX, character image, background, ComfyUI workflow, or prior project output. For a live ComfyUI project, do not submit a second run that writes to the same project until the active run has finished.

## Inputs and deliverables

Resolve:

- source dance video and the intended person;
- RGBMoCap project/model workflow (use `dance_flowhmr_comparison` when that is the user's selected comparison workflow);
- target humanoid FBX/rig or RGBMoCap clay-preview FBX;
- a character sheet and background image;
- requested output duration, if shorter than the source.

Deliver a verified clay-motion reference video, a patched copy of the supplied MiniMax H3 workflow, and the rendered MP4 (or the current run status and prompt ID if rendering remains active). Preserve the original workflow JSON.

## Workflow

1. **Reconstruct and export in RGBMoCap.** Use the native RGBMoCap UI and its selected project/model. For a single-video dance, use FlowHMR when available because it reconstructs SMPL-H fingers; check 4-frame hand sampling and optional HaMeR refinement against the user's finger-accuracy needs. Confirm the intended actor/take, full frame range, FPS, and hand observations. Apply any pending correction before export. Use **File → Export → FBX** for the 52-bone source skeleton, keeping **Add T-pose before motion** off so source timestamps stay aligned. If the requested deliverable is an animated target rig, import that humanoid in the Characters workspace, choose **Retarget**, inspect the result, then **Export Character**; do not confuse this rigged-character export with the source-skeleton export. Retain the source project and create new exports. Render a clay-style motion reference from the animated skeleton/character with the whole body, including both hands and feet, inside frame throughout. Match the render's frame range and timing to the export. Probe both files and visually compare representative poses before using the clay render in H3. When RGBMoCap documentation is present, read `docs/AGENT_GUIDE.md`, `docs/USER_GUIDE.md`'s FBX/Blender section, and `docs/models/FLOWHMR.md` for UI and model-specific controls.

2. **Retarget finger rotations with neutral-palm calibration.** Read [references/fbx-finger-retarget.md](references/fbx-finger-retarget.md) when exporting or validating animated fingers. Map every source finger chain to a unique target chain, resolve rest-pose bases, calibrate source and target palm frames from the wrist plus middle/index/little finger anchors, then transfer wrist-relative finger deformation. Never copy raw source Euler angles or use an animated frame as the rest pose. Stop and report unmapped or ambiguous bones rather than silently dropping them or guessing axes. If the source model has no finger observations, preserve the target's authored neutral fingers and state that limitation.

3. **Measure, trim, and segment the motion reference.** Run `ffprobe` on the clay video and record duration, frame rate, frame count, dimensions, and audio presence. Honor the user's requested duration and available source range. Split the selected interval into consecutive clips aligned one-to-one with the H3 task segments; use `scripts/segment_motion_reference.py` to make CFR, video-only chunks and a manifest. Use the target workflow FPS for chunk encoding. Each chunk must contain the motion interval represented by its corresponding task segment. Do not attach a long source as one shared reference: Easy-Media versions may cap shared video references to the opening 15 seconds, causing later segments to repeat the opening choreography.

4. **Choose the output aspect ratio from the motion video.** Unless the user specifies a ratio or exact size, compare the source width/height ratio to the available workflow presets (`1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `9:16`, `16:9`, `21:9`) and select the closest. Prefer a supported resolution preset at that ratio. Keep the full dancer visible; choose a fit/pad resize mode when crop would cut hands, feet, or travel. Ask only if a required exact size conflicts with preserving the motion framing.

5. **Patch the supplied MiniMax H3 workflow.** Use `/home/hotcat/Downloads/MINIMAX+H3+Motion+Context+V2.json` as the baseline when that is the supplied workflow. Preserve graph nodes, links, IDs, and unrelated settings; repair a malformed unused editor node only in a working copy and only as needed for the workflow inspector. Create consecutive task intervals totaling the requested duration. Add the character sheet and background to every task as fixed private image references, and put the matching motion chunk on the same timeline interval in a non-shared video segment. Use `context_drift` for the character replacement/continuity tasks. Keep image identity, wardrobe, and the environment consistent across segments.

6. **Write prompts from the observed choreography.** Read [references/h3-motion-prompts.md](references/h3-motion-prompts.md). Review the entire motion reference, make a timestamped action map, and write a distinct action description for each chunk. Prompts must tell H3 to transfer only the clay performer's visible pose sequence, timing, direction changes, arm paths, hand articulation, balance, and footwork to exactly one character. Describe the supplied character sheet as identity/wardrobe authority and the background as scene authority. Preserve full-body framing and prohibit duplicate people, clay residue, frozen or looping gestures, and invented choreography. Do not give every segment the same generic “dance continuously” prompt.

7. **Validate before running.** Verify chunk durations and ordering, exact timeline coverage, matching chunk/task boundaries, images and paths, project name/save mode, sampling mode, and resolution. Use the Easy-Media workflow patch/inspect/submit helpers if installed. Submit through ComfyUI's frontend workflow route; do not hand-build an API-format prompt. Record request ID and prompt ID. Confirm ComfyUI actually queued the workflow and monitor it to success or failure; queueing alone is not completion.

8. **Check and deliver.** Confirm every requested segment exists, inspect joins and the regenerated motion for identity, finger articulation, aspect ratio, and motion correspondence, then identify the final combined video from ComfyUI history/output. For a weak single segment, the project can be rerun with `segment_start_number` set to that segment's 1-based number and `segment_count: 1`; use a positive count with `project_save: override` to replace only that segment. Ensure its preceding context latent exists and wait until another run writing to that project is finished.

## Important behavior

- Source video as motion evidence is not the same as source-audio locking. Lock or reuse audio only if the source contains audio and the user wants it to drive the output.
- H3 segment prompts should be individually specific, but the task timeline must remain contiguous. Do not duplicate, overlap, or stretch a chunk to fill a different interval.
- If runtime or generation fails, report the failing segment and preserve completed segments. Do not automatically restart the full project when a single-segment rerun is available.
- Explain material limits: model hand tracking can be uncertain under occlusion; H3 may not exactly reproduce subtle finger poses even with a correctly mapped and segmented reference.
