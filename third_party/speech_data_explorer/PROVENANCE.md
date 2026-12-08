# Speech Data Explorer: where this copy came from and what was changed

NVIDIA's Speech Data Explorer, one file, kept here by Mukul's decision of 8 December 2026 and
started by `scripts/eval_sde.py`. It shows the evaluation's stops as a table to filter and sort,
with each stop's clip to play. Plan: `docs/plan-evaluation-dashboard-2026-11-29.md`, section 6.

## Source

| | |
|---|---|
| Repository | <https://github.com/NVIDIA/NeMo> |
| File | `tools/speech_data_explorer/data_explorer.py` |
| Commit | `db3dce2031bdee3236b6afb476de771e6e1515ec`, 19 November 2026 ("Fix Speech Data Explorer failing to load manifests with predictions (#16665)") |
| Fetched | 8 December 2026, from `https://raw.githubusercontent.com/NVIDIA/NeMo/db3dce2031bd/tools/speech_data_explorer/data_explorer.py` |
| Licence | Apache-2.0: `LICENSE` here, the repository's own, fetched from the same commit. NeMo has no NOTICE file at that commit |
| SHA-256 as fetched | `2539b36a92a825f6987291e3f6a71462ea66025dae5b936c6bda2d891cf7f2b4` (2,913 lines) |
| SHA-256 as kept here | `10a0d7fcec2b753c05c6603cfb93c085d51c2982ff5fbf8e74a4172d207de95c`, with LF line endings. `scripts/eval_sde.py` refuses to start a file with any other hash, line endings set aside |

Its `requirements.txt` at that commit lists boto3, braceexpand, dash, dash_bootstrap_components,
diff_match_patch, kaldialign, librosa, numpy, pandas, plotly, requests, SoundFile and tqdm. `.venv-eval`
has all but boto3 and braceexpand, which only its S3 and sharded-manifest paths use.

## What was changed, and why

Twenty-one lines in, fourteen out. Check with
`git diff --no-index <the file as fetched> third_party/speech_data_explorer/data_explorer.py`.

1. **A notice that the file was changed** (five comment lines after the licence header), as
   Apache-2.0 section 4(b) asks of a modified file.
2. **The player plays both channels** (Mukul, 8 December 2026). As fetched, every audio load goes
   through `librosa.load(path, sr=None)`, whose default is `mono=True`, so the player played the
   mean of the two channels. Measured on an arrival-address clip: the loaded signal equals the mean
   of the channels exactly. A mono mix loses 8.7 dB of the 2 to 5 kHz band on that lecture and
   5.7 dB on the arrival class (plan, section 2d). Changed:
    - `load_audio_data` takes `mono=True` and passes it to its three `librosa.load` calls;
    - both `update_player` callbacks call it with `mono=False`, slice an `offset` along the last
      axis (`signal[..., a:b]`), and write `signal.T`, the shape soundfile expects.

   Measured after the change, by running the player's code on a real clip: the WAV it sends equals
   the FLAC sample for sample, two channels at 44.1 kHz; and on Cc. Ādi 7.108-109, the one mono
   lecture, one channel, also identical. **The waveform and spectrogram still draw the mix of the
   two channels**: the two `plot_signal` callbacks are unchanged.
3. **The stylesheet is served from this machine.** As fetched, the page loads Bootstrap from
   `https://cdn.jsdelivr.net/npm/bootstrap@5.3.6/dist/css/bootstrap.min.css` every time it opens,
   against the plan's rule that no page loads anything from the internet (section 3, rule 9).
   `external_stylesheets=[dbc.themes.BOOTSTRAP]` became `external_stylesheets=[]`, and Dash serves
   `assets/bootstrap.min.css` itself, as it serves any CSS in a folder of that name beside the app.
4. **It listens on 127.0.0.1**, not `0.0.0.0` (last line of the file).
5. **The stops table sorts and filters columns with empty values** (Mukul, 8 December 2026). As
   fetched, `update_datatable` sorts with `sorted(..., key=lambda x: x[col])` and filters with
   `operator.lt` and the rest, which raise `TypeError` when a column holds numbers and nulls. The
   evaluation's export has four such columns (`folded_letter_errors`, empty on English stops;
   `near_indic`; `confidence_min`; `published`). With debug off the error is not shown: the table
   simply does not change, so a sort looks done when it is not. Measured before the change:
   sorting any of the four either way, and the filter `{confidence_min} < -1`, each answered HTTP
   500. Changed: the sort puts rows with no value last, in either direction; a comparison filter
   leaves them out. Only the stops table's callback; the word list's own sort is unchanged, its
   columns have no empty values. Measured after: all six sorts and the filter answer, nulls last.

## The stylesheet

| | |
|---|---|
| File | `assets/bootstrap.min.css`, Bootstrap 5.3.6, the version `dash_bootstrap_components` 2.0.4 names |
| Fetched | 8 December 2026, from the address above |
| SHA-256 | `a31a97d0b41c95bbebb09b7c2329a4c672129f8369d96cb6ad8f638e84250c48` |
| Licence | MIT: `LICENSE-bootstrap`, from <https://github.com/twbs/bootstrap/blob/v5.3.6/LICENSE> |

Unchanged. Its `url(...)` entries are all inline `data:` images; the `www.w3.org` addresses in
them are SVG namespaces, not fetches. Its last line names a source map, which a browser asks this
machine's server for only when its developer tools are open, and gets a 404.

## Checked on 8 December 2026

- On a ten-row manifest from the real export it starts, listens on `127.0.0.1:8051` only (netstat),
  and its first page names no `http` or `https` address: every script comes from
  `/_dash-component-suites/` and the stylesheet from `/assets/`.
- On the export's 7,948 rows its own `kaldialign.edit_distance` between `text` and `pred_text`
  equals the tables' `strict_wrong + strict_missing + strict_extra` on every row.
