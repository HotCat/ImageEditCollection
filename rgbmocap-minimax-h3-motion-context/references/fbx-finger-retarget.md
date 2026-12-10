# FBX finger retargeting

Read this when preparing an RGBMoCap FBX or checking finger animation. The essential invariant is that fingers inherit the target hand's motion while their **deformation relative to the wrist** is calibrated from neutral source and target palms.

## Bone mapping

RGBMoCap source-motion FBX uses its 52-bone Hips-root hierarchy and includes finger bones. If importing it in Blender, use Scale 1, Automatic Bone Orientation off, Use Pre/Post Rotation on, Ignore Leaf Bones on, and Animation Offset 1; inspect Rest Position separately from the first animated Pose Position. For a retargeted Character FBX, use the character's own hierarchy and rest pose. Resolve namespace-suffixed names by their final bone-name component and require exactly one match. Map each side and digit explicitly:

| RGBMoCap source chain | Mixamo/OTS target chain |
| --- | --- |
| `HandThumb1/2/3` | `ThumbMetacarpal`, `ThumbProximal`, `ThumbDistal` |
| `HandIndex1/2/3` | `IndexProximal`, `IndexIntermediate`, `IndexDistal` |
| `HandMiddle1/2/3` | `MiddleProximal`, `MiddleIntermediate`, `MiddleDistal` |
| `HandRing1/2/3` | `RingProximal`, `RingIntermediate`, `RingDistal` |
| `HandPinky1/2/3` | `LittleProximal`, `LittleIntermediate`, `LittleDistal` |

Prefix every chain with `Left` or `Right`. Prefer an exact source name when present. Validate the complete finger inventory and unique target mappings before baking. Palm calibration requires the wrist, middle-1, index-1, and pinky/little-1 bones on each side; if a required anchor is absent, stop rather than emit a partial palm transform.

FlowHMR's four-frame hand sampling reduces work but interpolates intermediate hand features and can lower finger accuracy; use per-frame sampling when hand detail is critical. Optional HaMeR refines hands every frame but results vary and can remain jittery. A retarget cannot recover finger motion that was not observed in the source.

## Rotation transfer

The source export can store world rotations with per-bone export basis `B`. Undo those basis rotations before extracting the wrist-relative articulation:

```text
W_hand_native   = W_hand_export @ B_hand.T
W_finger_native = W_finger_export @ B_finger.T
R_relative      = W_hand_native.T @ W_finger_native
```

Build a right-handed source palm frame from neutral rest points: wrist-to-middle defines forward, index-minus-little defines across after removing its forward component, and their cross product defines the normal. Build the corresponding target frame using its calibrated rest positions. The calibration rotation is:

```text
C = target_palm_frame @ source_palm_frame.T
R_target_finger_world = W_target_hand @ C @ R_relative @ C.T
```

Derive neutral source points by undoing the export basis on rest offsets through the hierarchy. Use the target rig's own neutral/rest hand and finger bases. Then convert the desired target world orientations through the target parent/rest transforms into the local animated channels. In the source neutral pose, `R_relative` must be identity (within numeric tolerance), so the target keeps its own neutral hand shape. Keep quaternion signs continuous over time.

Do not align each phalanx with a single bone-vector rotation, multiply the source finger world rotation directly onto the target, or use the first motion frame as calibration. These shortcuts confuse hand travel, wrist rotation, bone roll, and finger curl.

## Verification

- Inspect the FBX bone names, hierarchy, rest axes, units, frame range, and FPS before baking.
- Confirm all expected finger bones are mapped once and that middle, index, and little anchors exist on both hands.
- Check a neutral/rest sample: no spontaneous finger curl or palm flip should appear.
- Check several motion samples including open/closed hand, wrist turn, and hands near the face/body. Verify curl direction, left/right identity, and stable wrist orientation.
- Inspect exported animation curves/FBX by reimporting into Blender or the target DCC and scrubbing the same frames. Distinguish inferred hand/finger tracking from authored target rest pose when source observations are missing or occluded.
