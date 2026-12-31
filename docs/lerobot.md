# Replay a LeRobot dataset episode

`robot-reel lerobot` turns one episode of any
[LeRobotDataset](https://huggingface.co/docs/lerobot/lerobot-dataset-v3) into a
folder you can open offline, attach to an issue or publish on GitHub Pages. It
reads the dataset's own files and does not import or install LeRobot.

**[Open the SO-101 example ↗](https://noteflowai.github.io/robot-reel/lerobot/)**:
episode 0 of [`lerobot/svla_so101_pickplace`](https://huggingface.co/datasets/lerobot/svla_so101_pickplace),
the real SO-101 pick-and-place data used to fine-tune SmolVLA. Two cameras, six
joints, 303 frames at 30 fps.

[![Two SO-101 camera views on one clock above commanded versus measured joint curves.](lerobot/poster.png)](https://noteflowai.github.io/robot-reel/lerobot/)

Looking for new data to replay? [Physical AI Radar](https://noteflowai.github.io/physical-ai-radar/en/) lists newly
released robotics datasets; its LeRobot picks come with the command to replay them.

## Quick start

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install 'robot-reel[lerobot]==0.19.6'

# Any public Hub dataset; only the files this episode needs are downloaded.
robot-reel lerobot lerobot/svla_so101_pickplace --episode 0 --output artifacts/so101

# Or a dataset on disk, e.g. one you just recorded with lerobot-record.
robot-reel lerobot ~/.cache/huggingface/lerobot/you/your_dataset --episode 3 --output artifacts/mine
```

Open `artifacts/so101/index.html` directly from disk. The SO-101 export above
took 29.3 seconds in a maintainer check on 2026-09-29 with an empty Hub cache;
package installation took another 164.6 seconds in a new Python 3.12 environment
using the host's existing pip cache. These are one-machine measurements, not
a prediction for other networks or datasets; no GPU is used for this workflow.
Private or gated Hub datasets use your existing `hf auth login` token.

A Hub failure exits with status 2 and an `error:` line that names the dataset
and the next step: check the spelling or sign in (not found), request access
(gated), fix `--revision`, or check the network and `HF_HUB_OFFLINE`. A Hub
export needs the network even when its files are cached. To work offline, pass a
local dataset directory.

For a pinned dataset revision, expected verification counts and an offline
collaborator handoff, follow [First dataset review](first-dataset-review.md).

## What the replay shows

- **Every camera on one clock.** Each `video` feature is cut from its source
  file at the episode's recorded offset (`from_timestamp` in v3.0 files that
  hold many episodes) and re-encoded to H.264, so the clip holds exactly the
  episode's frames and plays in any browser. `image` features stored inside the
  parquet file (PNG or JPEG) are encoded the same way.
- **Commanded versus measured.** When `action` and `observation.state` share
  channel names, as LeRobot follower arms do, each joint gets its own panel with
  both curves and a link to the frame with the largest recorded difference.
  When the names or channel counts differ (for example an end-effector delta
  `action` beside joint `observation.state`), both are plotted separately and
  the page says why; Robot Reel never guesses which channels correspond.
  Other numeric features (rewards, `next.done`, extra sensors up to 64 values
  per frame) are plotted on their own.
- **The language task**, episode length and frame rate, plus frame stepping,
  playback speed, keyboard control (← → Space Home End) and shareable
  `#frame=N` links.
- **Provenance.** `episode.json` holds every exported value, the Hub commit the
  export was pinned to (a branch or tag given with `--revision` is resolved to
  its commit) and the SHA-256 of each source file used. The folder's
  `manifest.json` fingerprints the page, the data and every clip.

Floating-point values are written as the shortest decimal that reads back to
the same source number, so `episode.json` can be compared with the parquet file
exactly. Features the viewer cannot plot are listed under `skipped` with the
reason. Units are the dataset's own; Robot Reel does not rescale them.

## Verify an export

```bash
# Standard library only: manifest, schema and the page's embedded data.
robot-reel lerobot artifacts/so101 --verify

# Count every decoded camera frame against the episode length.
robot-reel lerobot artifacts/so101 --verify --check-media

# Re-read the pinned source dataset and compare every exported value and file hash.
robot-reel lerobot artifacts/so101 --verify --check-source
robot-reel lerobot artifacts/mine --verify --check-source --dataset ~/path/to/your_dataset
```

`--dataset` is read only by the source check, so it requires `--check-source`.
`--verify --dataset DIR` without it exits with status 2 before any file is read:
`robot-reel lerobot: error: --dataset applies with --check-source; add --check-source to compare the export with that dataset`.

CI runs all three checks against a fresh export of the published example, and
the unit tests cut the second episode out of a shared v3.0 video and a v2.1
per-episode video, then decode each clip frame to confirm it came from that
episode, in order.

### Seal one observation for a teammate

Instead of a separate note beside the folder, record the frame and channels you
examined inside the export. `--mark` needs robot-reel 0.19.0 or later, for the
sender and the recipient.

```bash
# Sender: edits the verified export in place (mark a copy to keep the original).
robot-reel lerobot artifacts/so101 --mark 239 \
  --signal action/shoulder_pan.pos --signal observation.state/shoulder_pan.pos \
  --note "Command and measurement diverge while the gripper approaches the box"

# Recipient, on any machine and at any path:
robot-reel lerobot received/so101 --verify --check-media
```

`--mark` first runs `--verify`, reads each value at that frame from
`episode.json`, writes `finding.json` (episode, frame, timestamp, each
`{key, name, value}`, the note, the `episode.json` hash and the Robot Reel
version) and adds its SHA-256 to `manifest.json`. In 0.19.0 every other hash is
unchanged. 0.19.1 and later also insert the finding into `index.html` as one
inert JSON line and update that hash, so the page can show it (see below).
On the SO-101 example it records 45.14706 (`action`) and 61.75649
(`observation.state`). The recipient's `--verify` output then contains a
`finding` object with the same values and note. A recorded null is kept as
null and listed under `no_recorded_value`.

Rules: `FRAME` is zero-based (0..length-1); each `--signal` is a series key
and channel name from `episode.json`, split at the last slash; 1 to 8 distinct
signals; a note of 1 to 2000 characters without control characters other than
newline. A wrong frame or channel exits with status 2, names the valid range or
lists the available channels, and writes nothing. So do `--mark` combined with
`--verify`, `--output`, `--revision`, `--episode` or `--crf`, a tampered
export, and an export that already carries a finding (one per bundle).

`--verify` exits with status 2 when:

- `finding.json` changed without its manifest entry: `Hash mismatch: finding.json`.
- `episode.json` or a clip changed: `Hash mismatch: FILE`.
- A re-hashed finding disagrees with the episode: `Finding disagrees with episode.json: FIELD`.
- A re-hashed finding breaks the rules above or the fixed schema: `Invalid finding: FIELD`.
- `finding.json` exists but is not in the manifest, for example after an
  interrupted `--mark`. Delete `finding.json` and mark again, or re-mark a fresh copy.
- From 0.19.1: the finding embedded in `index.html` differs from `finding.json`,
  is unreadable, appears twice, or appears without a listed `finding.json`.

A finding records an observation. It is not a failure label, a calibrated
threshold or a signature. The hashes show the files are unchanged since marking,
not who wrote them, and a rewrite that is re-hashed and stays consistent with
`episode.json` (another valid note, another version string, or another frame
with its matching values) is not detected. `FRAME` is an index into
`episode.json`, so check the timestamp and values printed by `--mark` against
what you saw before handing off.

**In the page.** A folder marked by 0.19.1 or later opens with a *Sealed
finding* panel above the cameras. It shows the note, frame, timestamp and each
recorded value, and a **Go to frame N** button that uses the normal frame
seek, so it works from the keyboard. The signal charts get a dashed marker at
that frame. `#frame=N` links still open at their own frame. The page treats the
note and names as plain text. It compares the finding with its own embedded
episode data and shows an error instead of the panel if they disagree. It does
not run `--verify`, check hashes or identify the author; run `--verify` for that.
For a marked folder, `--verify` and `--mark` report two fields. Both are static
checks of the files; neither opens a browser:

- `finding_embedded`: `index.html` carries a copy equal to `finding.json`.
  It is false for folders marked by 0.19.0.
- `viewer_reader_signature`: the page's own inline script contains the text of
  the finding reader. This is a substring check. It does not show that the reader runs or that
  the panel is visible; a comment quoting that text would also match. It is false
  for exports made by 0.19.0 or earlier, whose page ignores the embedded copy.

That the panel actually renders and the button reaches the frame is covered by
the browser tests, not by these fields. If the page has no panel, step to the
printed frame with the frame controls, or re-export with the newer release and
mark again. 0.19.0 output has neither field; the names
`finding_in_viewer` and `viewer_shows_finding`, which appeared only in unreleased
drafts, were replaced because they implied display.

robot-reel 0.18.x and earlier report a marked export as `Incomplete LeRobot
replay manifest`; upgrade to 0.19.0 or later to read it. To return an export to
its unmarked form, keep a copy from before marking. For a folder marked by
0.19.0, deleting `finding.json` and its one entry in `manifest.json` is enough.
Later releases also add one line to `index.html` (`<script id="finding-data" …>`);
removing that line restores the original page bytes and its original hash.

If `--mark` fails while writing, it removes `finding.json` and restores the
original `index.html` bytes before exiting. This is best effort, not crash
atomicity: if the restore itself fails (a second I/O error) or the process is
killed mid-way, changed files can remain. `--verify` then rejects the folder
with exit status 2 and names the first problem it finds, for example
`finding.json is present but not listed in manifest.json`. Use the unmarked copy
you kept, or re-export.

## Supported datasets and limits

- LeRobotDataset **v3.0** (current) and **v2.0 / v2.1**. Older v1.x datasets
  should be converted with LeRobot's own conversion script first.
- One episode per export, up to 20,000 frames. Numeric features with more than
  64 values per frame (for example embeddings or depth arrays stored in parquet)
  are skipped and listed.
- Clips are lossy H.264 viewing copies (`--crf 23` by default; lower values are
  larger and closer to the source). The source videos' hashes are recorded,
  not their pixels.
- Checked beyond the SO-101 example on 2026-10-01: episode 0 of seven other
  public datasets (PushT, xArm, ALOHA sim and real, Unitree H1, Columbia PushT,
  Berkeley UR5; one to four cameras, 25 to 1,100 frames) exported and passed all
  three checks with 0.18.3. [Record](validation/first-use-2026-10-01.json).
- Tried it on your own data? [Report the attempt](first-use-trial.md), including failures.
- The replay shows what the dataset recorded. It does not judge success,
  calibrate units or infer contacts.

### Retrying a failed export

If an export fails or you interrupt it (Ctrl+C) while it is encoding, writing or
running its final frame-count check, it removes the files it wrote. Fix the
reported cause and rerun the same command. An `--output` directory that was
already there, empty, is kept. Files that the export did not write are left in
place, and so is their directory. Parent directories created for a nested
`--output` may remain.

Cleanup is best effort. A process that is killed outright, a power loss or a
second filesystem error can still leave files behind, as can a failed export from
an earlier release. In that case use a fresh `--output` or delete the directory
yourself.

### Timeline errors

Every frame must carry `frame_index` 0..length-1 exactly once, with a finite
timestamp later than the previous frame's. A damaged episode stops the export
with exit status 2 before any file is written. The message names the data file
(relative to the dataset root), the episode and the first bad value:

- `Episode 3 in data/chunk-000/episode_000003.parquet is missing frame_index 57 (next recorded frame_index is 58); frames must be 0..length-1 without gaps.`
  A dropped final frame is still reported as `Episode metadata lists N frames but … holds N-1`.
- `Episode E in DATA repeats frame_index R; each frame must appear once.`
- `Episode E in DATA has frame_index R where I was expected.` (a negative,
  null, NaN or non-numeric value)
- `Episode E in DATA has no finite timestamp at frame_index I.`
- `Episode E in DATA: timestamp at frame_index I (B s) is not after frame_index I-1 (A s).`

The numbers are `frame_index` values, not row numbers in the file (v3.0 files
hold many episodes, and rows may be stored unsorted). Filter the episode for
that `frame_index` to find the frame. Float or boolean indices numerically
equal to 0..length-1 (0.0, 1.0, …) are still accepted. Only the first problem
is reported. Each of these messages ends with `Robot Reel does not reorder, fill
or interpolate frames; repair or re-export the episode.` Robot Reel refuses a
damaged episode; it never repairs one. Timestamp columns with more than one
value per frame keep the generic `Timestamps are missing or not increasing`.

### Camera errors

For LeRobotDataset v3.0, a camera problem stops the export with exit status 2
and one message that starts with the camera key and names the file relative to
the dataset root. It never prints an absolute host path or a Hub cache directory:

- `KEY: meta/episodes/chunk-000/file-000.parquet has no videos/KEY/from_timestamp for episode E; …`
  The episode row lacks a `chunk_index`, `file_index` or `from_timestamp` for
  that video camera (the first missing column is named). Re-run LeRobot's v3.0
  conversion, or remove the camera from `meta/info.json` features. Nothing is written.
- `KEY: meta/info.json declares an image feature but DATA has no KEY column; …`
  Remove the feature from `meta/info.json` or re-record the episode with images
  embedded. Nothing is written.
- `KEY: cannot read camera video videos/KEY/chunk-000/file-000.mp4 (CAUSE). …`
  The video exists but ffmpeg cannot decode it (truncated download, wrong file).
  `CAUSE` is ffmpeg's last error line. Check that the file plays in a video
  player, then re-download the dataset or re-encode that camera. The failed
  export removes what it wrote, so run the same command again.

A video that is absent is still reported as `Missing dataset file: videos/…`
before any file is written. Per-frame image errors (`frame i has no embedded
image bytes`, `is not a PNG or JPEG like the other frames`) are unchanged.

Rerun 0.38 added a reader that streams LeRobot datasets into its native viewer; use that
for live, multi-episode exploration, and this export when you need a single
self-contained folder that opens anywhere and carries its own checksums. The
[Hugging Face LeRobot visualizer](https://huggingface.co/spaces/lerobot/visualize_dataset)
browses public Hub datasets online; each exported page links to its episode there.
