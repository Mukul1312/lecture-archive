"""One audio clip per stop, cut from the audio the reviewer heard.

A clip that starts a moment early or late plays other words than the stop asks about, and
nothing on a screen would show it. So the timing is tested on sound whose content is known: a
quiet tone with clicks at exact times, encoded as MP3 the way the listening copies are. The tests
pin that a clip is as long as its window, that a click sits where the window says and a click
just outside the window stays outside, that the two channels are kept apart, and that audio which
is not the audio the package names is refused.
"""

import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile

from scripts.eval_clips import cut_lecture, source_audio

RATE = 44100
SECONDS = 12.0
LECTURE = "tone-with-clicks"
# (channel, seconds): both channels click at 2.0, 5.5 and 9.25; only the right clicks at 7.0.
CLICKS = ((0, 2.0), (1, 2.0), (0, 5.5), (1, 5.5), (1, 7.0), (0, 9.25), (1, 9.25))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tone_with_clicks(folder: Path) -> Path:
    """A 12-second stereo MP3: a quiet 220 Hz tone, and one-millisecond clicks at known times."""
    t = np.arange(int(SECONDS * RATE)) / RATE
    sound = np.repeat((0.05 * np.sin(2 * np.pi * 220 * t))[:, None], 2, axis=1)
    burst = 0.9 * np.where(np.sin(2 * np.pi * 4000 * np.arange(44) / RATE) >= 0, 1.0, -1.0)
    for channel, at in CLICKS:
        start = int(round(at * RATE))
        sound[start:start + len(burst), channel] = burst
    wav = folder / "tone.wav"
    soundfile.write(wav, sound, RATE, subtype="PCM_16")
    mp3 = folder / "tone.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-codec:a", "libmp3lame",
                    "-b:a", "128k", str(mp3)], check=True)
    return mp3


def package_file(folder: Path, windows, listening_sha: str, original_sha: str = "0" * 64,
                 seconds: float = SECONDS) -> Path:
    """A package holding only what the cutter reads: the audio's hashes and each stop's window."""
    package = {
        "lecture": {"id": LECTURE, "duration_seconds": seconds},
        "package": {"id": f"{LECTURE}/v1", "version": 1},
        "audio": {"original": {"sha256": original_sha},
                  "listening_copy": {"sha256": listening_sha, "seconds": seconds}},
        "stops": [{"id": f"{LECTURE}#{serial:04d}", "context": {"start": start, "end": end}}
                  for serial, (start, end) in enumerate(windows, 1)],
    }
    path = folder / f"package-{len(list(folder.glob('package-*')))}.json"
    path.write_text(json.dumps(package), encoding="utf-8")
    return path


def click_at(channel: np.ndarray) -> float:
    return float(np.argmax(np.abs(channel))) / RATE


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                     "ffmpeg and ffprobe are needed to decode the audio")
class ClipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = Path(tempfile.mkdtemp())
        cls.addClassCleanup(shutil.rmtree, cls.folder, ignore_errors=True)
        cls.audio = tone_with_clicks(cls.folder)
        cls.other = cls.folder / "other.mp3"       # not the audio any package here names
        cls.other.write_bytes(cls.audio.read_bytes() + b"\0")

    def cut(self, windows, name, **options):
        package = package_file(self.folder, windows, sha256(self.audio))
        target = self.folder / name
        return cut_lecture(package, self.audio, self.other, target, **options), target

    def read(self, target: Path, serial: str) -> np.ndarray:
        sound, rate = soundfile.read(target / f"{serial}.flac", always_2d=True)
        self.assertEqual(rate, RATE)
        return sound

    def test_a_clip_is_as_long_as_its_window(self):
        sidecar, target = self.cut([(4.0, 8.0), (0.0, 3.25)], "length")
        for serial, seconds in (("0001", 4.0), ("0002", 3.25)):
            self.assertAlmostEqual(len(self.read(target, serial)) / RATE, seconds, delta=0.02)
        self.assertEqual([(clip["stop"], clip["start"], clip["end"]) for clip in sidecar["clips"]],
                         [("0001", 4.0, 8.0), ("0002", 0.0, 3.25)])

    def test_a_click_sits_where_the_window_says(self):
        _, target = self.cut([(4.0, 8.0), (1.0, 3.0), (8.5, 12.0)], "position")
        for serial, start, click in (("0001", 4.0, 5.5), ("0002", 1.0, 2.0), ("0003", 8.5, 9.25)):
            left = self.read(target, serial)[:, 0]
            self.assertGreater(np.abs(left).max(), 0.3, serial)
            self.assertAlmostEqual(click_at(left), click - start, delta=0.02, msg=serial)

    def test_a_click_just_outside_the_window_stays_outside(self):
        # The left channel clicks at 5.5 and 9.25: 100 ms before this window and 50 ms after it.
        _, target = self.cut([(5.6, 9.2)], "outside")
        self.assertLess(np.abs(self.read(target, "0001")[:, 0]).max(), 0.15)

    def test_the_two_channels_are_kept_apart_not_mixed_into_one(self):
        # Only the right channel clicks at 7.0. A mono mix would put half of it in both.
        _, target = self.cut([(5.6, 9.2)], "channels")
        sound = self.read(target, "0001")
        self.assertEqual(sound.shape[1], 2)
        self.assertAlmostEqual(click_at(sound[:, 1]), 7.0 - 5.6, delta=0.02)
        self.assertLess(np.abs(sound[:, 0]).max(), 0.15)

    def test_the_sidecar_says_what_was_cut_from_what(self):
        sidecar, target = self.cut([(4.0, 8.0)], "sidecar")
        self.assertEqual(json.loads((target / "clips.json").read_text(encoding="utf-8")), sidecar)
        self.assertEqual(sidecar["lecture"], LECTURE)
        self.assertEqual(sidecar["source"]["which"], "listening_copy")
        self.assertEqual(sidecar["source"]["sha256"], sha256(self.audio))
        self.assertEqual((sidecar["format"]["sample_rate"], sidecar["format"]["channels"]),
                         (RATE, 2))
        clip = sidecar["clips"][0]
        info = soundfile.info(target / clip["file"])
        self.assertEqual(clip["seconds"], round(info.frames / info.samplerate, 3))
        self.assertEqual(clip["bytes"], (target / clip["file"]).stat().st_size)

    def test_audio_that_is_not_the_package_s_is_refused(self):
        package = package_file(self.folder, [(4.0, 8.0)], "1" * 64)
        with self.assertRaisesRegex(ValueError, "refused"):
            cut_lecture(package, self.audio, self.other, self.folder / "wrong-hash")
        self.assertFalse((self.folder / "wrong-hash").exists())

    def test_the_original_is_used_when_the_listening_copy_is_not_the_package_s(self):
        package = json.loads(package_file(self.folder, [(4.0, 8.0)], "1" * 64,
                                          original_sha=sha256(self.audio)).read_text())
        path, which, digest = source_audio(package, self.other, self.audio)
        self.assertEqual((path, which, digest), (self.audio, "original", sha256(self.audio)))

    def test_a_window_past_the_end_of_the_audio_is_refused(self):
        with self.assertRaisesRegex(ValueError, "refused.*0001"):
            self.cut([(10.0, 14.0)], "past-the-end")

    def test_audio_of_another_length_than_the_package_states_is_refused(self):
        package = package_file(self.folder, [(4.0, 8.0)], sha256(self.audio), seconds=20.0)
        with self.assertRaisesRegex(ValueError, "refused.*20"):
            cut_lecture(package, self.audio, self.other, self.folder / "other-length")

    def test_cutting_again_from_the_same_inputs_changes_nothing(self):
        first, target = self.cut([(4.0, 8.0)], "again")
        stamp = (target / "0001.flac").stat().st_mtime_ns
        package = package_file(self.folder, [(4.0, 8.0)], sha256(self.audio))
        second = cut_lecture(package, self.audio, self.other, target)
        self.assertEqual(second, first)
        self.assertEqual((target / "0001.flac").stat().st_mtime_ns, stamp)

    def test_cutting_differently_over_existing_clips_is_refused_unless_replace_is_given(self):
        _, target = self.cut([(4.0, 8.0)], "differently")
        package = package_file(self.folder, [(4.0, 8.0)], sha256(self.audio))
        with self.assertRaisesRegex(ValueError, "refused"):
            cut_lecture(package, self.audio, self.other, target, sample_rate=16000)
        sidecar = cut_lecture(package, self.audio, self.other, target, sample_rate=16000,
                              replace=True)
        self.assertEqual(sidecar["format"]["sample_rate"], 16000)
        sound, rate = soundfile.read(target / "0001.flac", always_2d=True)
        self.assertEqual(rate, 16000)
        self.assertAlmostEqual(len(sound) / rate, 4.0, delta=0.02)
        self.assertAlmostEqual(float(np.argmax(np.abs(sound[:, 0]))) / rate, 1.5, delta=0.02)


if __name__ == "__main__":
    unittest.main()
