# MiniMax H3 motion-context prompts

Use this reference to plan and write prompts after probing and reviewing the complete clay-motion clip.

## Build an action map first

Record an action map with absolute source timestamps and target chunk ranges. For every range, note the dominant body orientation, arm and hand path, footwork, level changes, turns, pauses, and the motion already underway at the end. Inspect near every boundary as well as the start/middle/end. Write only actions visible in the clip; mark uncertain or occluded movement instead of inventing it.

The target timeline determines chunk count and boundaries. For target duration `D` seconds, timeline FPS `F`, and chosen segment duration `S` seconds:

```text
N = ceil(D / S)
segment i: [i*S, min((i+1)*S, D)) seconds
task frames: [round(start*F), round(end*F))
```

Use the matching source time interval for each segment. The final clip ends at the requested duration; never loop the beginning to cover a short source tail. If a source is shorter than the requested generation and exact correspondence is required, ask whether to shorten the output or permit a deliberate loop/hold.

## Prompt structure

Use the workflow's available reference labels consistently; for example `<Picture 1>` for the character sheet, `<Picture 2>` for the background, and `<Video 1>` for that segment's motion chunk. Each task prompt should cover:

1. **Character authority:** one person, with face, hair, body proportions, and clothing taken from `<Picture 1>`.
2. **Setting authority:** location, lighting, and relevant background character taken from `<Picture 2>`.
3. **This segment's action:** a distinct, timestamped description from the action map, including orientation, movement path, arm/hand gesture, steps, turns, and pace. Explicitly direct H3 to transfer the matching movement in `<Video 1>` to the character.
4. **Continuity:** preserve one character, wardrobe, scene, scale, and full-body camera framing. Continue the action in progress across a segment boundary; do not restart, freeze, or repeat a previous segment's motif.
5. **Constraints:** no clay figure, extra dancer, duplicated limbs, abrupt cuts, unrelated gestures, or off-screen feet/hands.

Do not tell every segment to “dance continuously” without describing what changes in its own reference interval. Avoid incompatible action prose (for example, claiming the dancer holds a pose when the reference is turning). Keep the clips non-shared and timeline-aligned so segment 3 cannot accidentally receive segment 1's opening motion.

## Example prompt pattern

```text
<Picture 1> defines the identity and exact wardrobe of one character.
<Picture 2> defines the [specific visual details of the] location and lighting.
For this [start–end] second segment, transfer the motion visible in <Video 1>:
[only the observed orientation, ordered gestures, steps, turn/level changes,
timing and transition into the next segment]. Keep the whole character visible
in one continuous full-body view. Continue the movement through the final
frames without restarting or repeating the preceding segment. Preserve one
consistent identity, outfit, body scale, scene and lighting. Replace the clay
performer completely; show no clay, extra dancer or duplicate limbs.
```

Replace the bracketed text with details from the reviewed clip. A generic prompt is not a substitute for examining the reference.
