"""One audio clip per stop, cut from the same audio the reviewer heard.

    .venv/Scripts/python.exe -m scripts.eval_clips                          # the newest local export
    .venv/Scripts/python.exe -m scripts.eval_clips <export folder> --lecture <lecture>

It writes `data/reference/review/clips/<lecture>/<stop>.flac` (git-ignored) and, beside them,
`clips.json`: what the clips were cut from, and each clip's window and length. The viewers of the
evaluation play these files; none of them cuts audio itself (plan of 29 November 2026, section 5).

**Which audio.** The reviewers' listening copy, if its SHA-256 is the one the package names;
otherwise the original, if its SHA-256 is the package's; otherwise the lecture is refused. A clip
cut from any other file could play other words than the stop asks about.

**Which window.** The stop's `context` in the package: the stop with a few seconds either side,
which is what the review app plays.

**How it is cut.** `ffmpeg` decodes the whole file once and the clips are sample ranges of that
decoded sound. So every clip is on the clock of one full decode, and nothing is found by seeking
in the MP3's container, which is not exact. The plan asked for one `ffmpeg` run per clip with
`-ss` and `-to` after `-i`, which is the same clock; but that decodes the lecture from its start
for every clip, and one decode takes 1 to 9 seconds, so 9,764 clips would take hours.

**Checked, not assumed.** The decoded sound must be as long as the package says the audio is
(within `LENGTH_TOLERANCE`), or the lecture is refused: a different length means a different
clock. A window that runs past the end of the audio is refused too.

**Both channels are kept.** The plan said mono. Nine of the ten listening copies of the 7 December
export are stereo, and the two channels differ on eight of them: mixed to mono, the 2 to 5 kHz
band, where consonants are, falls by 8.7 dB on the arrival address and 5.7 dB on the arrival class
(measured 8 December 2026). A reviewer heard both channels, so a clip holds both. The sample rate
is the source's unless `--sample-rate` asks for another.

**Never over another result.** A lecture already cut from the same package, audio and format is
left alone. Clips cut from anything else are refused unless `--replace` is given. A folder with
clips and no `clips.json` is an unfinished cut and is done again.
"""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile

from scripts.review_import import EXPORTS
from scripts.review_package import LECTURES, OUT as PACKAGES, REPO

FORMAT = "eval-clips/0.1"
CLIPS = REPO / "data/reference/review/clips"
LISTENING = REPO / "data/reference/read-along/audio"
# How far the decoded sound's length may be from the length the package states, in seconds.
LENGTH_TOLERANCE = 0.05


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def source_audio(package: dict, listening: Path, original: Path) -> tuple[Path, str, str]:
    """(file, which, SHA-256) of the audio to cut: the listening copy, else the original.

    A file is used only if its hash is the one the package names for it.
    """
    named = package["audio"]
    tried = []
    for which, path in (("listening_copy", listening), ("original", original)):
        expected = (named.get(which) or {}).get("sha256")
        if expected is None or not path.exists():
            tried.append(f"{which}: {'not named by the package' if expected is None else f'no file at {path}'}")
            continue
        found = sha256(path)
        if found == expected:
            return path, which, found
        tried.append(f"{which}: {path} has SHA-256 {found}, the package names {expected}")
    raise ValueError(f"refused - {package['lecture']['id']}: no audio file is the one the package "
                     "names (" + "; ".join(tried) + ")")


def probe(path: Path) -> tuple[int, int]:
    """(sample rate, channels) of a file's first audio stream."""
    done = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                           "stream=sample_rate,channels", "-of", "json", str(path)],
                          capture_output=True, text=True)
    if done.returncode != 0:
        raise ValueError(f"refused - ffprobe could not read {path}: {done.stderr.strip()[-300:]}")
    stream = json.loads(done.stdout)["streams"][0]
    return int(stream["sample_rate"]), int(stream["channels"])


def decode(path: Path, sample_rate: int | None = None) -> tuple[np.ndarray, int]:
    """The whole file as 16-bit samples, shape (frames, channels), and its sample rate.

    One full decode by `ffmpeg`, channels as they are in the file.
    """
    source_rate, channels = probe(path)
    rate = sample_rate or source_rate
    command = ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-f", "s16le",
               "-acodec", "pcm_s16le", "-ar", str(rate), "-"]
    done = subprocess.run(command, capture_output=True)
    if done.returncode != 0 or done.stderr.strip():
        # ffmpeg reports a damaged frame and carries on; a clip from such a file may be shifted.
        raise ValueError(f"refused - ffmpeg did not decode {path} cleanly: "
                         f"{done.stderr.decode('utf-8', 'replace').strip()[-300:]}")
    return np.frombuffer(done.stdout, dtype=np.int16).reshape(-1, channels), rate


def made_from(sidecar: dict) -> dict:
    """What decides a lecture's clips: the package, the audio and the format."""
    return {"package": sidecar.get("package"), "format": sidecar.get("format"),
            "source": (sidecar.get("source") or {}).get("sha256")}


def cut_lecture(package_path: Path, listening: Path, original: Path, target: Path, *,
                sample_rate: int | None = None, replace: bool = False) -> dict:
    """Cut one clip per stop of a package into `target`, and return the sidecar written there."""
    package = json.loads(package_path.read_text(encoding="utf-8"))
    lecture = package["lecture"]["id"]
    path, which, digest = source_audio(package, listening, original)
    source_rate, channels = probe(path)
    rate = sample_rate or source_rate
    sidecar = {
        "schema": FORMAT, "lecture": lecture,
        "package": {"version": package["package"]["version"], "sha256": sha256(package_path)},
        "source": {"which": which, "sha256": digest, "sample_rate": source_rate,
                   "channels": channels},
        "format": {"codec": "flac", "bits": 16, "sample_rate": rate, "channels": channels},
    }
    sidecar_path = target / "clips.json"
    if sidecar_path.exists():
        before = json.loads(sidecar_path.read_text(encoding="utf-8"))
        if made_from(before) == made_from(sidecar):
            absent = [clip["file"] for clip in before["clips"]
                      if not (target / clip["file"]).exists()]
            if absent:
                raise ValueError(f"refused - {target} lists clips that are not there "
                                 f"({absent[0]} and {len(absent) - 1} more); give --replace to "
                                 "cut the lecture again")
            return before
        if not replace:
            changed = [key for key, value in made_from(sidecar).items()
                       if made_from(before)[key] != value]
            raise ValueError(f"refused - {target} holds clips cut differently (what differs: "
                             f"{', '.join(changed)}); give --replace to cut them again")

    sound, rate = decode(path, sample_rate)
    seconds = len(sound) / rate
    stated = (package["audio"].get(which) or {}).get("seconds") \
        or package["lecture"]["duration_seconds"]
    if abs(seconds - stated) > LENGTH_TOLERANCE:
        raise ValueError(f"refused - {lecture}: the decoded audio is {seconds:.3f} s long and the "
                         f"package says {stated} s; the two are not on one clock")
    windows = []
    for stop in package["stops"]:
        serial = stop["id"].rsplit("#", 1)[1]
        start, end = stop["context"]["start"], stop["context"]["end"]
        first, last = round(start * rate), round(end * rate)
        if start < 0 or last <= first or last > len(sound) + round(LENGTH_TOLERANCE * rate):
            raise ValueError(f"refused - {lecture}: stop {serial} asks for {start} to {end} s of "
                             f"audio that is {seconds:.3f} s long")
        windows.append((serial, start, end, first, min(last, len(sound))))

    target.mkdir(parents=True, exist_ok=True)
    sidecar_path.unlink(missing_ok=True)       # no sidecar while the clips are being written
    clips = []
    for serial, start, end, first, last in windows:
        name = f"{serial}.flac"
        soundfile.write(target / name, sound[first:last], rate, format="FLAC", subtype="PCM_16")
        clips.append({"stop": serial, "file": name, "start": start, "end": end,
                      "seconds": round((last - first) / rate, 3),
                      "bytes": (target / name).stat().st_size})
    sidecar["source"]["seconds"] = round(seconds, 3)
    sidecar["clips"] = clips
    sidecar["seconds"] = round(sum(clip["seconds"] for clip in clips), 3)
    sidecar["bytes"] = sum(clip["bytes"] for clip in clips)
    sidecar_path.write_bytes((json.dumps(sidecar, ensure_ascii=False, indent=1) + "\n")
                             .encode("utf-8"))
    return sidecar


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("export", nargs="?", help="a local export folder; default is the newest "
                        "under data/reference/review/exports/")
    parser.add_argument("--lecture", action="append", help="cut only this lecture; may be given "
                        "more than once")
    parser.add_argument("--sample-rate", type=int, help="resample to this rate; default is the "
                        "source's own")
    parser.add_argument("--replace", action="store_true",
                        help="cut again over clips made from another package, audio or format")
    args = parser.parse_args(argv)
    folders = sorted(path for path in EXPORTS.glob("*") if path.is_dir())
    export = Path(args.export) if args.export else (folders[-1] if folders else None)
    if export is None or not export.is_dir():
        print("no export folder found; fetch one with scripts.review_import first", file=sys.stderr)
        return 2
    lectures = {path.name.removesuffix(".accepted.json"):
                json.loads(path.read_text(encoding="utf-8"))["package"]["version"]
                for path in sorted(export.glob("*.accepted.json"))}
    unknown = [name for name in args.lecture or [] if name not in lectures]
    if unknown:
        print(f"refused - not in export {export.name}: {', '.join(unknown)}", file=sys.stderr)
        return 2
    total_seconds = total_bytes = total_clips = 0
    for lecture, version in lectures.items():
        if args.lecture and lecture not in args.lecture:
            continue
        try:
            sidecar = cut_lecture(PACKAGES / lecture / f"v{version}.json",
                                  LISTENING / f"{lecture}.mp3", LECTURES / lecture / "audio.mp3",
                                  CLIPS / lecture, sample_rate=args.sample_rate,
                                  replace=args.replace)
        except ValueError as refusal:
            print(refusal, file=sys.stderr)
            return 2
        total_clips += len(sidecar["clips"])
        total_seconds += sidecar["seconds"]
        total_bytes += sidecar["bytes"]
        form = sidecar["format"]
        print(f"{lecture}: {len(sidecar['clips'])} clips from the {sidecar['source']['which']}, "
              f"{sidecar['seconds'] / 3600:.2f} h, {sidecar['bytes'] / 1e6:.0f} MB "
              f"({form['sample_rate']} Hz, {form['channels']} ch)")
    print(f"all: {total_clips} clips, {total_seconds / 3600:.2f} h, {total_bytes / 1e9:.2f} GB "
          f"under {CLIPS.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
