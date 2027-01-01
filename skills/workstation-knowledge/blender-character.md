# From a 2D character sheet to a Blender rig and animated GLB

Version 1, reviewed 31 December 2026. Owner: Studio character tools. Source: the local KitsunePanda production kit and its three user-supplied references. The workflow is reusable. The shapes, colors, proportions and joint placements in this example are specific to the character. Keep the art and output in the authorized project. The shared kit contains source and configuration only. Confirm rights before redistribution.

## Replay the tested example

From the original project root in PowerShell, with Studio Workstation under Downloads, run the following. Use an unused output directory for every attempt. The same command works in any directory containing the three exact PNGs. Pass --art a different authorized folder to separate inputs from the current project.

```powershell
$studio = Join-Path $HOME 'Downloads\Studio-Workstation'
$kit = Join-Path $studio 'Engineering\CharacterStudy'
$out = Join-Path $PWD ('work\replay-' + [guid]::NewGuid().ToString('N'))
python -I -B "$kit\replay.py" --art . --out "$out"
if ($LASTEXITCODE) { throw 'Review the failing stage before starting a new run.' }
```

Use Python 3.12 to launch. Blender 5.3.1 on Windows was tested. The launcher accepts 5.3.x. Supply --blender with the full executable path for another installation. Blender runs bpy and NumPy internally. No server, Git, external Python imaging library or add-on is required for the build. No downloads occur. The launcher checks sources.json and the reference hashes before making the output, stages only the named inputs and sources and runs these stages in new background Blender processes with --factory-startup --disable-autoexec --python-exit-code 1.

1. tools/build.py creates work/models/<timestamp>/study.blend, four transparent renders, compare.png, bounds.json and spans.json. Reopen with tools/audit_blend.py and -- --out pointing to a fresh audit.json.
2. Open that same study with tools/pose_lab.py. It relies on the saved work/models layout and the adjacent configuration snapshots. Find work/rig/<timestamp>/pose.blend, pose.png and guardian.glb. Audit the new scene separately.
3. Open pose.blend with tools/verify_import.py and pass -- followed by the absolute GLB path. It checks packed art, clears the in-memory scene, imports at 24 fps and verifies the skeleton, skin, absence of cameras and lights, clip names and lengths, joint motion and return to rest in roundtrip.json. The character file stays unchanged.

Read the run's compare.png and pose.png before accepting any appearance. Rebuilds never merge manual edits. Save artist edits separately. Preserve the last accepted checkpoint and original art. Review staging copies for retention after comparison. To recover, rerun into a new folder using the preserved source manifest and art. An already existing destination is rejected.

## 1. Interpret the PNGs and measure landmarks

Inventory dimensions and SHA-256 with Get-FileHash. Visually inspect the original sheet at full resolution and the supporting illustrations. Only the sheet drives neutral geometry. The 1536 × 1024 character-model-sheet.png gives front, anatomical right, back, three-quarter, expressions, palette and accessory notes. The lake picture guides lighting and umbrella pose. The square action picture guides expression, claws and effects. Their camera distortion and effects do not redefine neutral anatomy. references.json records all three exact filenames and digests.

Use top-left pixel origin, x right and y down. The sheet floor is row 492 and the mask tip is row 108. Use 0.65 m / 384 px, local x = sheet x minus the view center, z = 492 minus sheet y. Blender uses +Z up, −Y forward and anatomical right at −X. This absolute size is provisional. Depth comes from fitting the profile. The artist must resolve occlusion and conflicting views. The visible ear-to-collar proportion is about 60 percent.

| View | Center x | Azimuth |
|---|---:|---:|
| Front | 404 | 0° |
| Anatomical right | 717 | −90° |
| Rear | 1039 | 180° |
| Three-quarter | 1372 | +21° |

Use one 400 px orthographic scale. Pad the sheet on the right before slicing and mask the 46 px side strips to suppress neighboring artwork. In Blender load images via bpy.data.images.load, copy pixels with foreach_get into a float32 array, reshape to height × width × 4 and reverse row order. Render alpha greater than 0.5 defines the visible contour. Overlay 50 percent render and 50 percent artwork with a mint edge. Compare cheeks at y=305, paws at 418 and feet at 477. The earlier cheek sample at 268 caught a tassel.

## 2. Build the form and light it

Use templates/asset-spec.json for the sRGB palette and metric height. In build.py the loft connects 48-point cross-sections with quads, caps the ends and subdivides. references.json supplies the head z, horizontal radius and depth radius rows. Project layered patches, irises, pupils, glints, leaves and blush onto the interpolated front surface. Local eye centers are (±55,237). Fit a separate muzzle detail, nose and mirrored smile curves. Form the torso, bib, haunches, feet, arms, ears and three luminous strokes on each visible paw. Keep component names and collection number prefixes stable for rig assignment.

Parent mask parts to a pivot at (−93,−62,331) px with −24° Z rotation. Verify viewer-left mask placement and asymmetric attachments. Use the parametric cape panels, cyan bevel curves, wave embroidery, rain lines, collar, loop clasp, bead chains and silk tassels. Inspect shoulder clearance, mask angle and profile. Keep the optional nine tails and twelve-rib umbrella outside the baseline.

Use Cycles, Standard view transform, transparent film, five samples, two bounces, denoising, 400 × 400 and world RGB (0.24,0.20,0.35). The key, fill and rim area lights have size 0.85 m and powers 32, 15 and 42 scaled by 0.43. The script stores light positions, colors and material node values. The first view direction was reversed and the original final crop overflowed the sheet. Keep the corrected positive three-quarter angle and right padding.

## 3. Attach the ten-bone test rig

Clear object parents while preserving world transforms. Convert bevel curves to meshes. Select sides by the world bounding-box center. Assign one deform group of weight 1 to each part before joining, apply location, rotation and scale, then parent to the armature and add an Armature modifier. Head and mask use Head, ear pieces use Ear_L/R, mask chain and silk use Pendant, paws and their marks follow Arm_L/R, haunches and feet follow Leg_L/R, and the cloak and body follow Chest.

| Bone | Parent | Head → tail in sheet units |
|---|---|---|
| Root | none | (0,0,0) → (0,0,57) |
| Chest | Root | (0,0,57) → (0,0,140) |
| Head | Chest | (0,0,140) → (0,0,315) |
| Pendant | Head | (−124,−48,295) → (−124,−48,214) |
| Ear_L/R | Head | (±75,12,284) → (±112,12,353) |
| Arm_L/R | Chest | (±57,−9,121) → (±87,−21,70) |
| Leg_L/R | Root | (±40,0,70) → (±37,−9,12) |

## 4. Animate and export

Create independent Blender actions with fake users. Use 24 fps, XYZ Euler rotations, zero unused channels and frames 1, 13, 25, 37 and 49. The two-second interval includes a closing rest key. The following values are degrees.

| Action | Bone and axis | Values |
|---|---|---|
| Look | Head Y | 0, 18, 0, −18, 0 |
| Look | Ear_L Z | 0, 10, 0, −7, 0 |
| Look | Pendant Z | 0, −12, 0, 12, 0 |
| Wave | Arm_R around world Y | 0, 76, 49, 76, 0 |
| Wave | Head Z | 0, 6, 4, 6, 0 |

The first wave swung inward. Transform world Y through the inverse bone rest quaternion before applying the angle and converting to Euler. Render frame 13 to confirm clearance. Return to frame 1 when saving.

Export the selected armature and skin only using GLB, ACTIONS, force sampling, skins and Y-up. After export, add Blender-only cloth sheen 0.28, roughness 0.78, object-coordinate noise scale 440/detail 2, bump strength 0.26 and distance 0.00055 m. Set gold metallic 0.72 and roughness 0.26. Eye coat is 0.38 at roughness 0.2. Pack the three reference PNGs as non-rendering image empties. Render the wave at 200 percent resolution and 16 samples. Use an absolute destination before saving the new scene to avoid a still beside the source blend.

## 5. Inspect in VS Code

In Studio Command Centre 1.4.1 with Model Viewer 1.1.0 choose Model Preview, then Open GLB and select this run's guardian.glb. The Panda shortcut follows the original project and will not find relocated runs. Animation Viewer plays the current clip. Model Preview pauses. Try front, show bones, list bones, play Wave, seek 0.5, rotate Head y 20, rest, play Look, wire on and reset as individual console commands. Drag to orbit. The viewer polls the selected export every 1.6 seconds. Re-export GLB to refresh geometry. Console changes are temporary.

The optional viewer source and lockfile are in viewer/. From the staged project run npm --prefix viewer ci --ignore-scripts, npm --prefix viewer run build and python viewer/package.py. These optional steps need npm package access, Node, esbuild 0.25.10 and Three.js 0.180.0. Install the resulting VSIX in the same profile as Command Centre. See CommandCentre/README.md in Studio for the extension host test. Use node viewer/check.cjs followed by the GLB path to generate the offline WebGL check beside the GLB. The staged console mock selects the newest replay GLB.

## Acceptance and adaptation

A clean Windows replay on 31 December 2026 gave 65 neutral mesh objects, one skinned mesh, 110839 vertices, 216544 evaluated triangles, ten bones and two 1–49 actions. Signed scan differences were (+5,−2), (−1,+1) and (0,0) px. Replay guardrails are 6, 2 and 1 px per edge respectively. A repeat export preserved positions, oriented triangles, joint data and animation. Triangle order and a few normal components differed by under 0.000084 in the normal values. Compare geometry and movement in addition to file hashes.

For a different character fork the staged source, measure new art, replace the palette, geometry, projection functions, side and binding rules, rest skeleton, timing, clips and test baselines together. Review first, then record new hashes in a separate version. Changing filenames alone cannot reconstruct a new subject. This study uses rigid weights and intersecting volumes. Profile depth, deformation, continuous topology, collision, engine budget, Unity scale and runtime playback remain open. Keep those checks separate from the diagnostic pass.

## Model Preview 1.2.0 | 31 December 2026

Studio Command Centre 1.4.2 supersedes the sidebar layout above. Only Agent Orchestration and Model Preview appear. Animation Viewer and Animal Cursor Studio remain palette commands. In a trusted local workspace use Model Preview, Asset library, Browse or an absolute folder path and Scan subfolders. Links are skipped. Select a trusted .blend to create a temporary visible GLB via Windows Blender 5.3 with autoexec disabled. Other formats may require an associated app.

The companion viewer project owns the 1.2.0 source. The checksummed CharacterStudy replay still stages the earlier viewer. From the companion project with its pinned Three.js and esbuild dependencies run npm --prefix viewer run build and run viewer/package.py with Blender Python. Install the resulting VSIX alongside Command Centre, then reload VS Code. Verify node viewer/test-library.cjs, node viewer/test-correct.mjs and node viewer/test-brief.cjs. Use node viewer/test-console.cjs viewer <trusted-rig-folder> with pose.blend and pose.png. Use node viewer/test-board.cjs <GLB> to generate a private browser check under work. Expect PASS with a pose image and pin. The board test embeds the asset. Keep it private.

Sketch & Create captures the current pose, accepts reference images and collects numbered prompts, whole-body or part scope and ordered strokes. Correction fits basic geometry only. Save brief creates work/sketch-* with JSON and PNGs. Send to Codex requires explicit confirmation and a signed-in Windows Codex extension. It starts a separate workspace-write task. Inspect Output, Model Preview. If unavailable retain the local packet. Tested on Node 26.14, Blender 5.3.1 and VS Code with installed extensions, including conversion, browser interaction, sidebar, playing and paused states. CLI arguments tested with a process double only. No live submission verified. Reinstall the previous viewer 1.1.0 and Centre 1.4.1 VSIX files to roll back.


## Model Preview 1.3.0 | 31 December 2026

The companion viewer project owns this update. Use the 1.2.0 build and regression commands above with viewer/studio-model-viewer-1.3.0.vsix. The earlier checksummed replay remains versioned separately. Command Centre 1.4.2 is compatible. In Model Preview open Asset library and scan a local folder. Single-click to switch models or media in place. The pane retains the search while open. Rescan for new files. Keep confirmation for external formats and Blender conversion.

Sketch & Create fills the viewport. Wheel zooms at the pointer, Space-drag or middle drag pans, Pan and Pen switch tools, and Fit all finds every pose. Keep strokes and pins in world coordinates and invert the viewport transform on input. Correct strokes in screen pixels. Use one fitted transform across the sequence to export all marks to the existing 1000 by 600 PNG and JSON coordinates. Distant marks reduce preview detail. Drafts are panel-local. Save before reloading.

Run node viewer/test-board.cjs <GLB> as above. Load its private page with #library for the inline OBJ preview and #swap to return to the GLB and test capture, wheel zoom, offscreen drawing, undo, redo, fit, pins and two-frame export. Expect PASS with both strokes visible in Chrome at 1250 by 850. A short combined test stalled at Preparing brief. The combined test passed with --virtual-time-budget=25000. Defer ResizeObserver work to requestAnimationFrame to prevent resize warnings. Host messages are simulated. Node checks also passed for discovery, conversion, correction, brief and console. Verified installed VS Code runtime hashes. Roll back with the 1.2.0 VSIX and reload.


## Model Preview 1.4.0 | 31 December 2026

Studio character tools. Use the companion project build and Node checks above with viewer/studio-model-viewer-1.4.0.vsix. In Sketch & Create choose Standing / rest, Current pose or a sampled clip percentage. Use + Model pose repeatedly. Move and Orbit 3D use drag. Rotate sets page roll. Replace preserves placement. Copy adds another reference. Duplicate creates the next sequence frame. Show previous overlays poses and strokes. The rest stance depends on the asset. Grid and the two scrollbars are editing guides. Saved briefs include per-model joint and layout metadata and fitted composite images. Editable sessions remain local to the panel. No animation tracks are written.

Use Three.js SkeletonUtils.clone on a clean bind clone or current rig. Sample the clip with an independent AnimationMixer. Share a transparent offscreen WebGL renderer, caching separate 768-square images and updating on orbit. Keep the view transform separate from the figure transforms. From the companion root run node viewer/test-board.cjs <GLB> with an animated rig. Append #poses to the private test URL for two figures, one rotated 90 degrees. Append #swap for the combined test. Expect PASS after scroll, orbit, replacement, export and pin checks. Chrome offline and Node checks passed with simulated host messages. Installed runtime hashes matched. Roll back with the 1.3.0 VSIX.

## Model Preview 1.5.0 | 31 December 2026

Studio character tools maintains this revision from the reviewed companion viewer. It supersedes the earlier replay viewer and left library layout. From a staged CharacterStudy root with Node 26.14, locked Three.js 0.180 and esbuild available run npm --prefix viewer run build and python viewer/package.py with Blender 5.3 bundled Python. Use a fresh stage. No automatic installation. The portable sample follows the first trusted local workspace's work/rig directory. Open GLB works elsewhere.

In a trusted local window, Asset library lists supported siblings of the previewed model or media on the right. Scan subfolders remains explicit. On a sampled animated GLB choose a named joint, Adjust clip and a zero-based frame. Isolate selects triangles by majority dominant skin influence. Full body restores the complete rig. Movement uses parent axes scaled by model size and local rotation multiplies the sampled quaternion. Blend 1 edits one sample. Larger radii ease offsets between neighboring keys. Original toggles comparison. Delete key removes an offset. Save adjusted GLB writes only a fresh copy. Save before changing models. Edits are baked and do not update Blender actions. Check contacts and extension-specific data on reimport.

Run node viewer/test-adjust.mjs, node viewer/test-library.cjs, node viewer/test-brief.cjs, node viewer/test-correct.mjs and node viewer/test-console.cjs viewer <trusted-rig-folder> after staging a sample rig. For the companion regression only, run node viewer/test-board.cjs <authorized-GLB> and open the private page with #adjust and #adjust-solo. It expects Arm_L, Root, ten joints and at least 107 samples. Keep embedded test pages private. A zero-time assumption initially shifted keys. Use the first track timestamp across the clip as frame zero, and retain original float timestamps. On the 211-sample 30 fps fixture beginning at 1/30 s, sample 106 changed while remaining arm rotation and translation samples and all root translations matched within 1e-5. Joint count and first primitive index count were preserved. Chrome visual checks and host doubles passed on the companion. Irregular timing, blended seams, unsupported glTF extensions and engine import need review. Reopen the source to discard edits. Revert to an approved 1.4.0 package if required.

## Model Preview 1.6.0 | 31 December 2026

Studio character tools updated the companion and staged viewer. Use the 1.5.0 build commands and requirements above. With an animated GLB open, the timeline shows frame, elapsed seconds relative to the earliest sample, duration, percent and playback state. Jump via a diamond or type the frame. Adjust clip records offsets. Key pose at frame records the selected joint rotation from ordinary pose mode. Preview full clip leaves isolation, selects edited playback, plays once and holds the last sample. Back to restores the saved frame, joint and isolation. Save adjusted GLB requires a fresh filename. Cancellation or a collision leaves edits unsaved. Reopen the source to discard edits or use an approved 1.5.0 package to roll back.

Run node viewer/test-board.cjs <authorized-GLB> on the specific 211-sample fixture described above and open the private generated page with #adjust-run in Chrome. Companion 1.6.0 passed playback from frame 0 through 210 at 100 percent and returned to frame 106 at 3.53 of 7.00 seconds. Checked marker navigation, comparison, root preservation, export, host double and overwrite rejection. Installed runtime matched tested build. The live VS Code save dialog and engine playback were not tested.

## Viewer 1.8.1 head rotation | 31 December 2026

Owner Studio character tools. Use the 1.8.0 build steps below with the updated replay source. Three.js XYZ decomposition folds Y past 90 degrees and can flip X and Z by 180 degrees. Preserve the entered Euler angles per joint while its quaternion is unchanged. Invalidate on reset or animation replacement. Choose an equivalent nearby branch when recording offsets. Run node viewer/test-adjust.mjs for all integer Y values from -180 to 180. Check the private test-board.cjs page with #adjust-run. Chrome passed head input across both singularities with fixed X and Z, reset, playback and export. Live editor interaction unverified. Roll back to the approved 1.8.0 package if needed.

For apparent head separation check the evaluated torso and chin in chest space, including any animated lift used to avoid garment collisions. A valid parent alone does not close a skin gap. On a versioned copy with an existing rounded torso, blend the upper torso cap from chest to head using a smooth height falloff. Keep weights normalized. The companion repair retained the rest geometry, collar and animation. Check close-up renders and reimport each GLB. Both local clips cleared a 2 mm minimum vertical overlap threshold at the sampled torso core over 421 samples each. This tests the authored motion only. Distinct surfaces remain. Recheck geometry, twist limits and garment contact per rig. Keep project-specific scripts and assets local.

## Motion Studio 1.8.0 | 31 December 2026

Studio character tools. This revision supersedes the 1.7.0 viewer for new replays. Follow the build, prerequisites and local media restrictions below. Use the staged viewer/README.md for the fixture command. Fit 1,200 samples from the chosen start for long videos. Analyse, preview a take and scrub either timeline. Source time uses the study start and sample rate. Map elapsed target seconds over the inserted duration, including tempo. Queue the latest video seek until the decoder finishes. Review all three panes. A red joint has low visibility or a held pose. A keyed channel alone cannot prove motion fidelity. Missing roles need mapping or another rig. Reset to original removes edits and accepted takes from memory. Undo reset works before the next edit or model load.

Chrome with a host double passed video capture, 35 points including two derived centres, linked stepping in both directions, reset and undo for keys and applied takes, clip playback and export. Test with a short local one-person video at 12 FPS. Check sample 2 at 2/12 seconds and unchanged original clip count after reset. The near-static fixture cannot certify complex motion. Live VS Code playback remains unverified. Roll back with the approved 1.7.0 package. No additional dependencies or media in the replay.

## Motion Studio 1.7.0 | 31 December 2026

Owner Studio character tools. Reviewed companion viewer and local Blender 5.3.1 diagnostics. This replaces the 1.6.0 viewer in staged replays. Use the staged viewer/README.md for build inputs. The source kit deliberately excludes third-party binaries, model weights, images and test media. With separate approval install locked dependencies via npm --prefix viewer ci --ignore-scripts. Supply the pinned Pose Landmarker Lite v1 task and Apache licence at the documented paths, then run npm --prefix viewer run build and use Blender bundled Python -I -B viewer/package.py in a fresh stage. Package creation verifies the task checksum. No installation or trust is implied by a replay.

Open a named-bone target GLB. Study clip or import an authorised local video, numbered images, GLB, FBX, BVH or saved library. YouTube references are metadata. Check visibility, time and rig mapping before preview. Save the study JSON before switching sources. Drop a range on the playhead or preview an independent take. Inspect baseline contacts and apply or discard. The viewer approximates body direction, root motion, load and contact. Prefer torso orientation from hips to shoulders. A nose-driven chest failed visual review. For a stylised rig without elbows or knees flag missing roles and test new deform segments on a separate copy. Weight gradually along each limb. Keep IK optional, check the evaluated sole and adjust its proximal leg track before rebaking. Validate against neutral-region contacts. The prototype recovered 23 deform bones after import, kept four optional IK controls in Blender, and added no new region pairs over the 31-sample diagnostic. Neutral contacts remained.

Run node viewer/test-motion-core.mjs and the private test-motion.cjs flow in the staged README. The companion passed local video and pose sequences, FBX, BVH and GLB imports, mapping, preview, report reload, corrective edits and GLB export in Chrome with a host double. A headless MediaRecorder fixture was empty. Use a decodable local silent clip instead. Blender command for a private work folder containing a single baked preview.glb is blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python viewer/motion_check.py -- <folder> <last-sample>. Inspect intersections.json. Disable imported custom bone shapes to avoid a false floor. Up to 31 evaluations test inter-region triangles and ground, excluding same-region and continuous intersections. Recheck after corrections. A nine-sample fixture improved from 5.3 mm to under 0.5 mm penetration. Complex camera motion, arbitrary creatures, live editor interaction and engine playback remain unverified. Roll back by discarding the take, reopening the source and using an approved 1.6.0 VSIX.

### Garment contact regression | 31 December 2026

Studio character tools, Blender 5.3.1. Correction to the articulation check above. Unchanged region pairs can conceal severe existing penetration. In a 31-frame local study, a bent arm had 2,211 intersecting triangle pairs with the costume despite no new region pairs. Compare absolute triangle counts for forbidden contacts at neutral, maximum bend, turn and landing. Include trim. Separate bead attachments from cloth contact.

For a single skinned garment, keep the collar pinned, blend adjacent hem bones by angle and height and give embroidery the same field. Drive damped panels from local gravity, attachment acceleration and limb reach. Pivot hanging thread at the beads, retaining rigid hardware. Limit downward panel movement by the minimum world height of its affected rest vertices under the animated chest. An unconstrained spin sank 23.7 mm through the floor. Rebake after edits.

From a private project root use blender --background --factory-startup --disable-autoexec <review-copy.blend> --python-exit-code 1 --python <reviewed-rig-specific-bake.py>. Write a new blend, GLB and JSON. Reimport GLB at source fps without bone shapes, use evaluated triangles and BVHTree.overlap at every key and midpoint. Require zero forbidden arm, leg or head to costume pairs, zero thread to cloth pairs and less than 0.1 mm floor depth for these fixtures. Two reimports passed 61 and 421 samples respectively, worst depth 0.026 mm. These thresholds are fixture-specific. Sampling cannot prove continuous clearance or detect every self-contact. Keep rig-specific scripts and assets in the source project. Roll back by reopening the unchanged original.

## Viewer 1.9.0 target isolation | 31 December 2026

Studio character tools. See Engineering/CharacterStudy/viewer/README.md for controls, classifier download and restrictions. Use the locked viewer dependencies and the 1.8.0 build sequence with the 1.9.0 VSIX. Keep the EfficientNet classifier, MediaPipe assets, local rig and source media outside shared records. Run node viewer/test-motion-core.mjs and node viewer/test-motion.cjs <211-frame-silk-rig.glb> <pose.jpg> <short.mp4> in a staged project. Open the generated private board.html in local Chrome. Expect PASS for both discard paths, restore, pose classification, human tracking and copy export. Synthetic movement, flow and lost target checks passed. Live editor interaction remains unverified.

For a two-second local video test set TARGET_TEST to JSON containing box [left,top,right,bottom] and pins mapping each role to [x,y] in normalised image coordinates. Select the first frame at 12 fps. Check a sampled preview.glb with blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P viewer/motion_check.py -- <fresh-preview-folder> 23. An early transfer lost clearance and crossed the floor. Preserve bind-relative anchor offsets, limit unsafe joint swings, check sole support and drive weighted hem and attached objects separately. A 24-sample articulated fixture had zero limb to garment pairs. Head/collar and fringe/hardware hits still need review. Screen motion is approximate. Invisible air, hidden anatomy and full cloth simulation are unsupported. Discard restores the GLB session while Review offers preview-only rejection. Roll back with 1.8.1.

## Shared model library for Motion Studio 1.10.0 | 31 December 2026

Studio character tools. Supersedes viewer-local weight paths for new builds. From Studio run `node Engineering/CharacterStudy/viewer/test-library.cjs` and `node -e "require('./Engineering/CharacterStudy/viewer/library.cjs').motionModels()"`. See Engineering/CharacterStudy/viewer/README.md for official MediaPipe v1 downloads and the root override. Keep vision/efficientnet_lite0.tflite and human-motion/pose_landmarker_lite.task in ignored Ai-Tools/Local-LLM/models. Only create additional capability folders with approved content. The Node host, local tests and packager share fixed paths and SHA-256 validation. Missing, relative or corrupt sources fail closed. Tested with 5434517 and 5777746 bytes respectively. Keep weights outside replay sources and new VSIX packages. The recovery models inventory now includes .task and .tflite. Older locks may report additions. Review drift before creating a new lock. Locks contain hashes only. Restore weights from trusted 1.9.0 VSIX or reinstall that self-contained version to roll back. For private test cleanup archive only generated pages locally with relative paths, compare each SHA-256 before removing loose copies, preserve renders and source assets. Never publish page archives.

## Movement views | 31 December 2026

Studio character tools, Model Viewer 1.11.1. See Engineering/CharacterStudy/viewer/README.md for source controls, shared weights and limitations. After staging with locked dependencies run `node viewer/test-motion-core.mjs` and the prior private TARGET_TEST procedure. Two named rectangles must switch by label and list, keep pins independent and export both descriptors. One view drives each study. For side right use camera X as rig +Z and rotate animal pin axes consistently while preserving UV overlays. For moving cameras or direction changes analyse separate ranges. The 1.11.0 profile test had hand to cloth intersections on 4 of 24 samples. Limiting guarded Silk profile arm and elbow swing to 45 percent of the front limit removed these in the repeat test with Blender 5.3.1. Head and trim contacts remain possible. Review every new clip. Roll back with the prior 1.10.0 package. Preserve private footage and generated tests locally.

## Video understanding and animal joints | 31 December 2026

Studio character tools 1.12.0. Follow Engineering/CharacterStudy/viewer/README.md for exact files, provenance, permissions, versions and private Chrome test flags. Verified Qwen3-VL-4B Q4_K_M with Q8 projector via offline llama.cpp 13709 using a forced video seek at Start (immediate loadeddata capture previously returned black). Test found three subjects and returned six sampled action labels. Check overlapping objects manually. Apache-labelled AP-10K RTMPose replaced academic-only SuperAnimal for the selected use. LiteRT 2.6.0 uses a local WASM blob via locateFile. Direct wasmBinary failed. Standalone animal test suggested 13 joints with no full dropout in 24 samples. The synchronized front and side option estimates depth, tested on synthetic landmarks only. GVHMR requires separately registered body models and 3D-Fauna needs a separate compatible runtime. Keep checkpoints, imagery, generated pages and package dependencies outside the replay kit. Verify local weight checksums and restore 1.11.1 for rollback.

## Replay checkout integrity | 31 December 2026

Preserve the scoped Engineering/CharacterStudy/.gitattributes when publishing the source kit. With core.autocrlf enabled an isolated Windows checkout changed 35 of 35 hashes. The kit uses * -text to preserve exact bytes. From Studio run `git check-attr text -- Engineering/CharacterStudy/viewer/README.md` and expect unset. In a fresh checkout recompute every sources.json SHA-256 before replay. Restore original bytes on mismatch. Never regenerate hashes to conceal drift. Apply this rule only to the replay kit.

## Blender sidebar memory and viewer cache isolation

For Studio Codex . Blender, use Second Brain and enable **Use notes in replies**. Ask about the previous chat, check the title and confirm before sending. The excerpt includes up to eight messages of 750 characters each from another chat on the same provider in this file. Unsaved windows share the inbox. Disable notes to opt out. Run `python -I -B verify_library.py` in the sidebar repository to check recall, cancellation and isolation. Restart Blender after saving work to load an update.

Model Viewer 1.27.1 uses each job directory for Blender reconstruction and conversion, and separate preview and motion folders. Older installations can use the viewer cache isolation patch in Studio Workstation. Verify both JavaScript files with Node syntax checks and run `node viewer/test-allreconstruct.cjs --plan` from the kit. A directory containing .thumbnails/large and .thumbnails/fail/blender is consistent with Blender cache creation. Verify paths and contents before relocating anything. The cause of a malformed profile path remains unconfirmed. Roll back using the previous package. Live UI and cache recurrence checks are separate from offline tests.
