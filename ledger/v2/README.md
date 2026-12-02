# Ledger version 2, as a file

`ledger.json` is the data file of `python -m ledger.export_v2` (schema 2, described by `../schema-v2.json`), built at
the commit that the file names in its field `commit`, with all logs on disk. `SHA256SUMS` holds its SHA-256; check it
with `shasum -a 256 -c SHA256SUMS` in this directory. `counts.json` and `counts.md` hold every count that the export
builds from the file, each with an id and a definition. The commit that added these files has the tag `ledger-v2`.

Version 2 holds everything of version 1 under the same names, with one change: a seed has `status` as one of 3
fixed values, and the words of version 1 are in `status_text`. Added: the predictions and the rows that score them,
the layer 1 results of runs A to D, the author's stage 1 sheet, the scores of the special cases, the definition of
each condition, the versions of the labelling rule, and pointers to excerpts. Version 1 (`../v1/`) is not changed.

It holds no transcript text. It holds the monitors' answers on the special cases in full, which quote the
transcripts, and the command line of each run. It passed `scripts/scan` before the commit.

48 of the 74 links from a prediction row to the row that scores it were made by hand
(`../prediction-outcomes.json`). A link joins two rows; every cell is copied word for word.
