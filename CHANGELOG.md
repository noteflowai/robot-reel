# Changelog

## Unreleased

- VLA recorders moved to LeRobot 0.7.1, Transformers 5.27.1 and PyTorch 2.13.0 for security advisories; old pins kept in `recorded/`.

## 0.19.6 — 2026-12-29

- fix: a failed LeRobot export leaves the output directory ready for a retry. A failed or interrupted 'robot-reel lerobot' export now removes the files it wrote and re-raises the original error, so the same command can be run again once the cause is fixed. This covers failures from camera encoding through the final media check, including Ctrl+C. The Space card's install pin now matches version 0.19.6.

## 0.19.5 — 2026-11-18

- fix: reject --dataset in robot-reel lerobot --verify unless --check-source is also given. robot-reel lerobot now rejects --dataset during --verify unless --check-source is also given. Before this fix, 'EXPORT --verify --dataset D' and 'EXPORT --verify --check-media --dataset D' exited 0 and never read the source dataset, so a changed source went unnoticed. Both commands now fail at argument parsing with exit status 2. stderr gets the usage line plus 'robot-reel lerobot: error: --dataset applies with --check-source; add --check-source to compare the export with that dataset'. Nothing is printed to stdout, and no export or dataset file is opened. The new rule runs after the existing check, so '--dataset' without --verify still gives the old message '--check-media, --check-source and --dataset apply with --verify'. All other commands behave as before, including '--verify --check-source --dataset D' with or without --check-media. docs/lerobot.md now says that --dataset requires --check-source and quotes the error. The install pin in the Space card (huggingface/README.md) now reads robot-reel==0.19.5, matching the package version that test_release checks.

## 0.19.4 — 2026-11-05

- LeRobot replay: the frame slider now carries `aria-valuetext` ("Frame 10 of 26,
  1.000 s"), so a screen reader reads the frame and time instead of a bare number,
  and **Previous** / **Next** put the new frame in the page's status line
  (`role="status"`). Playback and slider drags do not announce every frame.
  Found in a VoiceOver check of the offline page (macOS, Chrome); axe-core 4.14.0
  reported no violations before the change.

## 0.19.3 — 2026-10-25

- fix: name the camera in LeRobot v3 camera export errors. robot-reel lerobot now reports three LeRobot v3.0 camera failures in one line on stderr, with exit status 2 and no traceback. Each message names the camera key, the dataset-relative file and a repair step. (1) A corrupt or unreadable camera video gives 'KEY: cannot read camera video SRC (CAUSE). Check that the file plays in a video player; re-download the dataset or re-encode this camera.' Any absolute input path or output path in ffmpeg's last error line is replaced by the dataset-relative source and the cameras/NAME.mp4 clip name. (2) An episodes parquet row without videos/KEY/chunk_index, file_index or from_timestamp gives 'KEY: meta/episodes/... has no videos/KEY/COLUMN for episode E', with a hint to re-run the v3.0 conversion. Before, this was a bare KeyError column name. (3) An image feature declared in meta/info.json but missing from the data file is now reported before any output is written. Before, this was a raw pyarrow field error. Cases 2 and 3 fail before the output folder is created. ffmpeg now always gets a closed or piped stdin, so a failed decode returns at once. Successful exports, episode.json, manifest.json, the viewer, --verify and the existing 'Missing dataset file: videos/...' message are unchanged.

## 0.19.2 — 2026-10-21

- Recording: `Capture` reads the MuJoCo model and data through strands-robots'
  public read-only accessors (`mj_model`, `mj_data`) instead of its private
  `_world` object, so the recorder no longer depends on that library's internals.
  The objects are identical (checked for `so100` and `unitree_g1` with
  strands-robots 0.5.1); recordings are unchanged. A missing MuJoCo world now
  fails with a clear error.
- Hugging Face Space card installs the current release (its pin had stayed at
  0.18.4 through 0.19.0 and 0.19.1); a release test now checks it.
- Install guides and the citation point to 0.19.2.

## 0.19.1 — 2026-10-09

- LeRobot replay: a folder marked with `--mark` now shows its sealed finding in
  the offline page. The panel gives the note, frame, timestamp and recorded
  values, plus a keyboard-accessible **Go to frame N** button that uses the
  existing seek. A dashed marker appears on the signal charts. The finding is
  embedded in `index.html` as one inert JSON line (`<` escaped) and displayed
  only as text; a finding that disagrees with the page's episode data is shown
  as an error. `--verify` requires the embedded copy to equal `finding.json`,
  rejects an embedded finding without a listed `finding.json`, and reports
  `finding_embedded` (a copy is in the page) and `viewer_reader_signature` (the
  page script contains the reader's text: a static substring check, not proof of
  display); `--mark` prints the same two fields. Folders marked by 0.19.0 still
  verify, with both false.
  Unmarked exports and `#frame=N` links are unchanged. Marking now also updates
  the `index.html` hash; it edits the page as bytes, keeping its line endings. A
  failed mark removes `finding.json` and restores the original page bytes; this
  is best effort, not crash atomicity: after a second I/O failure files can
  remain, and `--verify` rejects the folder (exit 2).
- First-use trial and dataset-review guides install 0.19.1.

## 0.19.0 — 2026-10-04

- seal one frame/channel finding into a LeRobot replay bundle. robot-reel lerobot EXPORT_DIR --mark FRAME --signal KEY/NAME [--signal ...] --note TEXT adds one hashed finding.json to an existing LeRobot replay export. Before writing, it verifies the export. The finding records the episode, the zero-based frame, timestamps[frame], 1 to 8 key/name/value signals read from episode.json, the note, the episode.json hash, the package version and a fixed limitations statement. Only the finding.json hash is added to manifest.json; every other hash stays the same. --verify (also with --check-media, --check-source or both) prints the sealed finding in its result. It exits 2 and names the problem when finding.json was edited without re-hashing, when it is present but not listed in the manifest, when the manifest lists it but the file is missing, when episode.json or a clip changed, or when a re-hashed finding disagrees with episode.json or breaks the input rules. Invalid --mark arguments, an already-marked export and any verify failure exit 2 and leave every file unchanged. If replacing the manifest fails, the finding.json placed during that run is removed.
- Reply to each first-use trial report with what was read from its form and
  whether it counts (`.github/workflows/trial-receipt.yml`); excluded reports
  now state their reason. Issue forms validated against the GitHub schema.
- Add an RR-01 first-use trial kit: a 20-minute guide that times install and
  export (`docs/first-use-trial.md`), a structured issue form, and
  `scripts/collect_first_use_trials.py`, which turns confirmed non-maintainer
  reports into `docs/validation/external-trials.json` (0 reports so far).

## 0.18.4 — 2026-10-01

- LeRobot replay: when `action` and `observation.state` have different channel
  names or counts, the page now says so and that no mapping is guessed; camera
  headers drop the `observation.images.` prefix. Found by a first-use sweep of
  seven public datasets ([record](docs/validation/first-use-2026-10-01.json)).

## 0.18.3 — 2026-10-01

- Check the 25 numbers written into the prose of 13 lab pages (LIBERO-Plus
  outcomes, cloth and pendulum setup, sample counts, rates) against their
  evidence files.
- Check headline numbers on the landing page, the Hugging Face Space card and
  page, and the results dataset card against the same evidence (21 phrases).
- Extend the claims inventory to the Chinese README (same numbers as the
  English wording) and add a per-lab scope table: task, sample, seeds,
  runtime and comparison, each read from the evidence files.

## 0.18.2 — 2026-10-01

- Add a claims inventory (`docs/claims.md`, `scripts/claims_inventory.py`,
  roadmap RR-03): 23 README headline numbers across 10 labs, each recomputed
  from its evidence file and labelled by evidence kind; tested in CI.
- Correct the Factory Twin explanation of the two pairs where closing the loop
  lowered output: both shadow failures came late in the shift, not "late or
  not at all".
- Publish the Factory Twin tables as a Hugging Face dataset
  (`glayguo/robot-reel-factory-twin`: pairs, seeds, samples, decisions),
  exported from the verified lab by `scripts/build_hf_factory_twin.py`.

## 0.18.1 — 2026-09-30

- fix: name the first bad frame in LeRobot timeline errors. robot-reel lerobot now names the first frame that breaks an episode's timeline. It still stops with exit status 2 and writes no output. Each message gives the dataset-relative data file, the episode and the first bad frame_index: a missing frame (with the next recorded one), a repeated frame, an unexpected value (negative, null, NaN or non-numeric), a frame with no finite timestamp, or a timestamp that is not after the previous frame's (both values shown). Frame indices are now checked before the metadata length check, so a frame dropped mid-episode is reported as a gap instead of a count mismatch. A missing final frame keeps the old 'Episode metadata lists' message. Every timeline message ends by saying Robot Reel does not reorder, fill or interpolate frames. The same episodes are accepted and rejected as before, including float frame_index columns equal to 0..length-1. docs/lerobot.md gains a 'Timeline errors' section.
- Publish a 24-second Cycles flythrough of the Factory Twin campus with
  `film.json`, which maps every film frame to one recorded sample and pins the
  checked Blender project (`scripts/render_factory_twin_film.py`,
  `scripts/build_factory_twin_film.py --verify`).
- Host the Factory Twin Lab in the Hugging Face Space.
- Fetch `factory-twin-blender.zip` from a pinned dataset revision in release
  builds, verify it against `blender-check.json` and list it in `SHA256SUMS`.
- Add Open Graph and Twitter card metadata to the Factory Twin page.

## 0.18.0 — 2026-09-30

- Add the Factory Twin Lab and `robot-reel factory-twin`: a closed-loop
  digital twin of a simulated factory and campus. The plant (six-station line,
  AMRs, hall climate, PV, EV charging and 15-minute billed demand) emits noisy,
  lossy, delayed telemetry; the twin syncs from it, estimates hidden spindle
  wear with an EKF, forward-simulates 14 maintenance plans, forecasts demand
  and actuates commands. Every run is paired with a shadow twin that only
  advises. `--verify` re-executes plant and twin with the standard library and
  replays the twin from telemetry alone; `--all-seeds` re-executes 12 pairs.
- Model the campus procedurally in Blender 5.2 LTS
  (`scripts/build_factory_twin_blender.py`), animate it from the recorded
  samples, check every channel at every frame and read the OpenUSD export back
  (`scripts/check_factory_twin_blender.py`), and render Cycles stills and a
  time-lapse. The `.blend` and `.usdc` projects ship as a release asset.

## 0.17.1 — 2026-09-29

- Add `robot-reel stress SOURCE --paired-exact` for exact two-sided paired sign
  tests and Holm-adjusted p values on the recorded Stress Lab seed pairs.
  Keep the existing paired export and published offline experiment unchanged.
  The [method addendum](docs/stress-exact.md) reports the observed fractions
  and the smallest attainable p values for this small experiment.

## 0.17.0 — 2026-09-27

- stall-threshold sensitivity for recorded step-limit failures. Adds --stall-sweep T1,T2,... to python -m robot_reel.stress. It re-labels verified recorded step-limit traces at up to eight stall thresholds in metres and reports per-threshold counts, changed and stable trials, and threshold-dependent boundaries against the unchanged 1 mm reference. No policy is re-run and no threshold is validated.

## 0.16.0 — 2026-09-25

- Add `robot-reel review-claims` to compare structured model claims with recorded VLA outcomes, action counts and frame labels without inference. Unknown claims remain unassessed; visual explanations are never automatically verified.
- Publish a Qwen3.8-27B-FP8 review of three existing SmolVLA episodes with six original outputs, exact image inputs, both prompt modes, paired playback and a complete offline download.
- Preserve pinned source media, runtime loading diagnostics, all model outputs and reproducible fact checks.

## Unreleased

## 0.15.0 — 2026-09-25

- Replay any LeRobotDataset episode offline with `robot-reel lerobot REPO_OR_PATH
  --episode N`: v3.0 and v2.x, Hub or local, without importing LeRobot. Each
  camera is cut at the episode's recorded offset into an H.264 clip of exactly
  its frames; `action` and `observation.state` channels that share names are
  paired per joint with a jump to their largest difference. The export pins the
  Hub commit and every source file's SHA-256. `--verify`, `--check-media` and
  `--check-source` check the folder, count every decoded frame and re-read the
  dataset value by value. New optional extra: `lerobot` (pyarrow,
  huggingface_hub).
- Publish episode 0 of `lerobot/svla_so101_pickplace` (real SO-101, Apache-2.0)
  as the example replay at `docs/lerobot/`, linked from the homepage and READMEs.

## 0.14.0 — 2026-09-25

- Record Butterfly Lab sweeps of 2–512 isolated Newton worlds on `cpu` or
  `cuda:0` with `python -m robot_reel.chaos --worlds N --device cuda:0`. The
  trace records its width, device and device name; verification enforces both.
  Viewer text, USD metadata, preview notices and centered presentation offsets
  follow the recording. A 48-world L40S export check includes an offline viewer
  and OpenUSD/Blender readback. The published twelve-world CPU run is unchanged.
- Re-encode the sixty Stress Lab camera MP4s at `quality=8`: 46.7 MiB to
  28.7 MiB with all 7,110 frames. Traces, policy-input hashes, controls,
  telemetry, outcomes and trial posters keep their bytes; the videos are lossy
  viewing derivatives. The preview, Space thumbnail and six-video Rerun
  recording (6.61 MB to 4.48 MB) were rebuilt from the new media.
- This release's `robot-reel-stress-experiment.zip` carries the re-encoded
  media and current methodology. The hosted Stress Lab links to the matching
  `stress-evidence-20260920-q8` snapshot; deploying main now requires that
  public download to match the source, and a test keeps the bundled METHODS
  copy identical to `docs/stress.md`.
- Homepage and README downloads follow the latest release, including Solver Lab.
  Document the five consumers of published trial videos for future re-encodes.
- Link a 36-attempt independent-source SWE workflow review and a six-attempt
  pinned-skill handoff, with uncertain and failed outcomes retained. Organize
  the Hugging Face Space methods and reuse terms into a readable panel.

## 0.13.0 — 2026-09-19

- Scene Lab replays two recorded Microduck simulations on the captured original
  and edited terrain: full floating-root poses, recorded camera, trajectory,
  measured contacts, 362 source frames and synchronized source/Blender videos.
- Export a selected frame and independently verify its source identity, original
  physics clock, camera and Blender frame using the dependency-free scene CLI.
- Native motion OpenUSD and portable Blender projects retain every body and
  visual transform. Full native/browser readback and relocated-project checks
  cover all frames; both falls/slides remain in the published record.
- Add lazy full geometry, body-bounds/proxy and video modes, with measured
  fallback and WebGL failure handling. Publish separate L40S/SwiftShader
  measurements, including load bytes, render FPS and sampled process memory.

## 0.12.1 — 2026-09-15

- Bind Microduck view links to the recorded trace fingerprint and model revision. Restore in-page navigation; reject mismatched or ambiguous links without changing the current view. Label legacy links explicitly. Source-file verification remains available through the offline CLI.
- Derive the Hugging Face experiment count and package version at build time; the seven hosted labs no longer advertise four or five experiments.

## 0.12.0 — 2026-09-14

- Inspect failure classifications in Stress Lab and jump to each recorded final motion window without dropping experiment totals. Show measured travel in millimetres and keep causal limits explicit.
- Accept original released stress packs that predate `reliability.json`; new packs still seal and independently recompute it.
- Reject identical-input claims when a repeat lacks consumed frames or both records lack camera hashes.

- Say what a failure was, not only that it happened: split step-limit failures by whether the arm was still moving at the cut-off. All 14 recorded failures were still in motion, under the stated motion threshold; continued movement does not establish progress or success with a larger action budget.
- Measure whether a repeat of the identical plan agrees, on the same L40S, at every level: 30/30 outcomes, action counts, numerically equal recorded robot states and actions, and 360/360 renders on the frames a policy call consumed. Report renders on consumed frames apart from recorded-only frames, because only the former can change an outcome. One recorded-only frame of 3,195 differed and did not propagate.
- Seal the failure taxonomy inside the experiment pack and recompute it on verification, rather than only checking its hash. Keep the reproducibility aggregate beside the pack, since it is a property of two collections and belongs to neither.

- Verify draft assets against local checksums and GitHub SHA-256 digests, retry
  missing uploads individually, and retain uploads whose response was lost.
  Preserve existing public releases and drafts; document recovery using the
  original tested CI artifacts. Record the completed 0.10.0 publication.

## 0.11.0 — 2026-09-14

- Add Scene Lab: CC0 captured geometry, 25,000 mesh-derived surface Gaussians, separate collision heightfield, two actual L40S OptiX renders, bounded edit recipes and independent native Blender readback.
- Add the official LIBERO-Plus adapter and source-linked SmolVLA replay: paired baseline, camera viewpoint ID 609 and lighting ID 2124. Outcomes are success at 77 actions, step limit at 220, and success at 87. This is a diagnostic subset, not a benchmark score.
- Add an OpenEnv 0.4.2 verifiable creation environment. Numeric actions build and independently reopen a native scene; completion claims do not earn reward.
- Add a pinned Cosmos Policy recorder/access preflight. Actual Cosmos inference remains unavailable until the account receives access to its gated NVIDIA dependency. No prediction results are claimed.
- Link all 27 cross-project skill trials from the homepage and Hugging Face Space; improve mobile layouts, video seeking and lazy Gaussian loading.



## 0.10.0 — One launch, six recorded futures

- Add Solver Lab: six independent L40S/CUDA ballistic flights from Genesis 1.4.1
  and Newton 1.6.0 at 30, 120 and 480 integration steps per second. Preserve all
  366 position/velocity samples, including each initial state.
- Compare recorded trajectories, velocity errors and specific-energy drift with
  the constant-gravity analytic solution. Inspect every run, scrub or replay,
  select the largest error, share a view and export full-precision JSON/CSV.
- Reopen all Genesis native trajectories and read back every recorded state;
  export all six trajectories to editable OpenUSD with native sample checks.
- Ship a self-contained offline ZIP and installed `solver-lab` verifier/exporter.
  Verification recomputes metrics and checks source files; native-check receipts
  describe earlier reads, with optional fresh USD validation.
- Add the fifth Hugging Face lab, a homepage showcase and bilingual methods.

This is a no-contact, no-drag integration experiment, not a benchmark ranking or
real-world validation. Existing policy, cloth and Microduck recordings are unchanged.

## 0.9.1 — A more usable Motion Lab

- Keep playback beside the schematic, with links between the recording and its
  controls, four keyboard-operable orbit buttons, larger touch targets and
  spoken frame/time values. Disable stepping past the first or last frame.
- Recover unavailable videos in place while preserving the selected frame and
  usable joint data. Ignore superseded playback promises after changing runs.
- Expose clipboard fallback focus and download failure feedback.
- Synchronize the complete Microduck template while preserving its embedded
  recording verbatim, then refresh manifests and the offline ZIP. Test markup
  drift as well as script drift so new controls reach every distribution.

The two original walks and their numerical evidence are unchanged.

## 0.9.0 — Microduck evidence you can hand off

- Ship `robot-reel microduck-review` in the wheel. Verify an extracted Motion Lab
  ZIP and optional browser frame JSON without a source checkout, GPU, simulation
  dependencies or model download. Reconstruct all derived poses and metrics from
  the two bundled raw recordings and check their manifests and frame facts.
- Publish the original Microduck experiment ZIP and a matching frame JSON with
  checksums alongside the existing Cloth and Stress labs. Test successful and
  altered frame inputs from an installed wheel outside the checkout.
- Share the verifier with the source builder; reject ambiguous JSON, non-finite
  numbers, symlink files and non-regular inputs with structured error output.
- Synchronize Microduck telemetry to the video clock on pause, including when
  browser animation frames are throttled. Exercise that case explicitly.
- Include the interactive Microduck Motion Lab, frame exchange and agent-review
  workflow developed since 0.8. The two original recordings remain unchanged.

Verification checks bundled evidence consistency, not producer authenticity,
a fresh MuJoCo run, physical hardware or the correctness of agent commentary.

## 0.8.0 — Portable outcome reports and sample exchange

- Ship the paired policy outcome explorer in the installed package and complete
  offline Stress Lab. Retain gains and losses, all seed groups and the full
  experiment denominator. Export and independently verify the complete report.
- Include `robot-reel-paired-outcomes.json` as a checksummed release asset.
  Generate it with the installed wheel outside the checkout, reject an altered
  report, and compare the offline browser's filtered-view export with those
  exact bytes at desktop and mobile sizes.
- Publish the descriptive 30-trial / 20-pair result tables on Hugging Face with
  a source manifest and a reproducible export script. The recorded experiment
  is unchanged; this release adds inspection and distribution tools.

- Preserve Space homepage symbols and the Chinese link with HTML entities after
  public readback caught a UTF-8 character damaged at the hosting boundary.
- Connect the Space and both READMEs to a curated Hugging Face model/data
  collection and the public feedback thread. Credit the exact recording sources.
- Verify uploads anonymously against the tested CI artifact: every Git/LFS
  object plus the public manifest, homepage, three viewers and thumbnail.
  Bound CDN retries, reject stale or changed deployments and preserve unrelated
  remote files.
- Host Cloth, Stress and Butterfly labs as a native Hugging Face static Space,
  with original recordings, a dedicated landing page and model/dataset credits.
  Publish the exact browser-tested artifact after the current main commit's
  checks pass; verify its full inventory and source identity before upload.
- Make sample links visible and directly openable when embedded browsers deny
  clipboard access. Preserve the selected frame, condition and camera.
- Open Cloth Lab sample JSON files, verify their source facts and restore their
  sample and camera offline. Reject changed or ambiguous files without moving
  the current view. Add `cloth --verify-sample` for independent standard-library
  checks against a verified source bundle.
- Export Cloth Lab samples as 1920 × 1080 PNG figures with original mesh geometry,
  measured deformation, source clocks and a positions fingerprint, plus portable
  JSON records with full-precision metrics. Both work offline. Shared links now
  preserve camera rotation; failed PNG encoding can be retried.
- Point the homepage, both READMEs and the published Stress viewer at the
  verified 0.7.1 downloads, installation guide and checksums.

## 0.7.1 — Reliable offline export recovery

- Stage Stress Lab exports beside their destination and publish only after media,
  telemetry, manifest and archive verification succeeds. Failed or interrupted
  exports can be retried without removing a partial output. Reject overlapping
  input/output paths, symlink destinations and occupied outputs; preserve files
  another writer creates before publication.
- Connect the homepage and both READMEs to the verified 0.7.0 release files,
  with direct downloads for both offline labs and the editable cloth scene.

## 0.7.0 — GPU cloth and portable deformable experiments

- Ship Cloth Lab in the installed package and release downloads. Export a checked
  recording and its complete offline ZIP without a source checkout, Newton or a
  GPU. Preserve the original data and native reports; request native USD readback
  separately. Package the method and license, protect existing input/output
  directories, and publish only a fully validated export.
- Test both installed-wheel archives offline at desktop and mobile sizes, and
  publish those exact files with checksums. Keep citation, package and release
  versions aligned. Existing recordings and earlier release assets are preserved.

- Add Cloth Lab: three independent Newton VBD cloth simulations recorded on
  NVIDIA L40S, with original float32 positions and velocities, shared-clock
  mesh comparison, orbit/overlay replay and a portable offline experiment.
  Check every deforming vertex and velocity through OpenUSD, and every imported
  mesh vertex through Blender. Publish a source-mapped preview and document
  the numerical settings, diagnostics and material-validation limits.

- Point the homepage, READMEs and published Stress Lab at the verified 0.6.0
  offline bundle. Add a homepage download section with the sample review, guide
  and checksums after the release assets are publicly available.

## 0.6.0 — Portable reviews and a complete offline lab

- Deliver the complete Stress Lab ZIP, a source-checked sample review and a
  start guide alongside the wheel, source distribution and native Rerun recording.
  Publish the exact archive exported by the installed wheel and tested offline
  in Chromium. Keep these assets separate from the Python distributions and
  include every downloadable file in SHA256SUMS.

- Export selected Stress Lab moments as portable JSON and readable Markdown with
  separate user notes. Import and compare facts before restoring a selection;
  verify reviews against a complete local collection with the standard-library
  CLI. Preserve source clocks, held/final observations, active inference records,
  checkpoint identity and the complete experiment's counts.

- Guide first-time visitors from a selected paired outcome to native inspection
  and full-experiment reproduction. Add purpose filters with shareable URLs,
  keyboard controls, browser history and offline/no-JavaScript fallbacks.
- Load homepage motion only after an explicit play action. Preserve the original
  Butterfly preview's 61 source samples and clock in a checked H.264 derivative;
  pause when the preview leaves view, the tab is hidden or reduced motion changes.
- Synchronize the complete static landing template, including its markup and
  styles, while retaining script-only synchronization for recorded replay pages.

## 0.5.0 — Paired policy inspection and verified distributions

- Bundle Stress export notices, license and methods as package resources. Build
  a wheel from the source distribution, install it in a fresh environment, and
  export all thirty trials outside the checkout, checking videos, MCAP records
  and the complete offline archive.
- Gate Pages and tagged releases on the same six validation jobs. Require
  matching tag, package and changelog versions; publish the tested distributions
  and native Rerun recording with SHA-256 checksums. PyPI publishing is opt-in
  after trusted-publisher setup.
- Run the Docker image as an unprivileged user with a regular package install.
  Check the default command, writable output, and an actual storyboard export
  through a bind mount using a different UID/GID.

- Add a native Rerun inspection workspace: select a paired seed, open six embedded
  videos alongside measured 3D paths, applied controls and inference timings, or
  download the portable RRD. Read back native poses, controls, source JSON, video
  byte streams and clocks; retain terminal semantics and the full experiment's
  denominator. Feature the verified seed-09 recording on the landing page and in
  both READMEs. Rerun 0.37.2 remains an isolated optional dependency.

- Synchronize replay scripts, matching offline ZIP members and dependent manifest
  hashes together. Integration tests update real VLA, Chaos and Stress packs,
  verify their evidence and archives, and check that repeated syncs change nothing.

- Keep the Stress Lab's offline-archive link in its template. Custom builds
  default to their own `experiment.zip`; `--archive-href` explicitly selects the
  published Release asset. Tests cover the complete published page, local build
  downloads and CLI overrides.

- Encode every recorded video at one quality. Two recorders had drifted to
  imageio-ffmpeg quality 9 (crf 5) and wrote the heaviest media in the
  repository; a test now holds all eight writers to the same value.

- Hold every published page inside a compressed transfer budget, measured the
  way GitHub Pages serves them. The Stress Lab page is 1.26 MiB of the 1.50 MiB
  limit.

- Document opening the Stress Lab's MCAP telemetry in Foxglove, with FoxQL
  expressions for paired conditions, controls and inference timing, and record
  what Rerun decodes today. A test resolves every documented expression and
  message count against the real telemetry.

- Ship the Stress Lab's 56 MB offline archive as a release asset instead of a
  tracked file, verify a published site without it, and fail the tests when any
  tracked file exceeds 25 MB. The archive was removed from the repository
  history as well, so existing clones must be re-cloned or hard-reset.

- Check that every relative link and heading anchor in the Markdown docs and the
  landing page resolves, with the standard library.
- Add launch copy for the landing page, Stress Lab and Butterfly Lab to the
  maintainer notes.

- Publish a landing page at the site root that indexes all twelve recorded demos,
  with a stdlib quick start and a copy button; the Microduck replay keeps its
  own page. The landing template lives in `scripts/landing.html` and is covered
  by the viewer script check.
- Move the quick start to the top of both READMEs, add live-demo, Python and
  stars badges, a Colab notebook and a Dockerfile for the stdlib checks, and a
  section on how Robot Reel differs from LeRobot, MuJoCo Playground, Isaac Lab,
  Genesis, Newton, Rerun and Foxglove.
- Add a 1280×640 social preview built from the Butterfly Lab poster, issue and
  pull request templates, a code of conduct, a security policy, a citation file,
  an `examples/` guide and a tag-triggered release workflow that builds the
  package and publishes it to PyPI through trusted publishing.
- Move maintainer launch notes out of the published `docs/` tree into `notes/`.

- Type-check each replay template's inline viewer script, and check the published
  pages still carry it. Copying a template into its pages re-records the affected
  bundle hashes along the manifest chain.

- Add the Stress Lab: thirty closed-loop SmolVLA CUDA trials on NVIDIA L40S across ten paired
  initial states and three native lighting/camera conditions. Preserve the
  locked plan, every result and interruption history, input/noise hashes,
  initial physics and separate policy/simulation timings.
- Add synchronized paired replay, an all-trial outcome matrix, source-aware
  final-frame holding, inference/outcome navigation and measured end-effector
  separation on the shared recording prefix.
- Export the complete offline experiment, CSV and lossless JSON telemetry in
  MCAP; verify every message on readback, all sixty camera videos and published
  summary/HTML against the source traces.
- Add a source-mapped homepage preview and a dated Chinese research roadmap.

- Add the Butterfly Lab: twelve isolated CPU Newton worlds with a 0.05° release
  sweep, interactive motion overlays and time sculptures, source-derived
  separation metrics, a portable offline bundle and a native-checked OpenUSD
  animation retaining all 14,424 body samples.
- Feature the new experiment in both GitHub READMEs with a source-mapped GIF
  and a reduced-motion poster.
- Redesign the English and Chinese GitHub homepages around a recorded-motion
  cover, a reduced-motion fallback, scene cards and direct demo/download links.
- Add Physics → Cinema: an interactive divider between the original MuJoCo
  comparison and its Blender replay, with shared sample stepping, contact
  navigation and source consistency checks.
- Preserve detailed recording and development instructions in dedicated guides.

## 0.4.0 — Recorded policies and agent-directed films

- Record a real SmolVLA CPU rollout in LIBERO with pinned checkpoint, backbone
  and assets; publish the successful seeded bowl-to-plate episode with both
  policy-input camera views, all 76 applied controls and a terminal observation.
- Inspect language tasks, normalized actions, inference chunk provenance,
  measured robot state and task outcomes on a shared browser timeline.
- Export an agent's typed MCP storyboard into an editable Blender film with
  four camera choices, captions and sample-preserving half-speed playback.
- Check all 420 vehicle samples, camera cuts, tracking and constant sample
  holds in the saved director project; publish its seven-second rendered film.
- Add portable downloads, frame links, mobile/offline checks, MCP protocol
  checks and semantic validation beyond file hashes.
- Isolate the LeRobot/MuJoCo environment from the original recording packs.

- Record Newton 1.6 CPU rigid-body poses and export a self-contained animated
  OpenUSD scene, with an offline 3D browser replay and per-sample sharing.
- Check all 362 body samples through OpenUSD and actual Blender 5.2.1 import;
  explicitly preserve the 30 fps time base when importing into Blender.
- Export verified braking captures/comparisons into editable Blender 5.2 scenes
  with procedural geometry, two cameras, source-driven keyframes and telemetry.
- Check the exported JSON against source traces and the saved `.blend` against
  every vehicle sample, including constant interpolation between frames.
- Add a downloadable Blender scene and browser replay of its rendered motion.
- Keep simulation/video dependencies out of validator imports so the complete
  unit suite runs with only the Python standard library.

## 0.2.0 — Physical-AI replay packs

- Official Microduck ONNX policy recording in CPU MuJoCo, pinned model/policy
  revisions, all 50 Hz actions, and an explicitly labeled PD-actuator fallback.
- Repeatable early/late braking comparison with raw contact and state evidence.
- Browser replay with frame stepping, shot navigation, selectable telemetry,
  reference curves, local-file support and timestamp sharing.
- Four-shot JSON arm plans, including a browser plan exporter.
- Required evidence hashes and action/frame, policy/frame and contact-summary checks.
- Microduck media attribution and asset-license separation.

## 0.1.0 — Initial preview

- SO-100 agent-directed or scripted arm recording and G1 kinematic showcase.
- Landscape/portrait films, synthesized music, raw recordings and traces.
