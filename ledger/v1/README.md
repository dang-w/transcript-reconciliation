# Ledger version 1, as a file

`ledger.json` is the data file of `python -m ledger.export` (schema 1), built at the commit that the file names in
its field `commit`, with all logs on disk. `SHA256SUMS` holds its SHA-256; check it with `shasum -a 256 -c SHA256SUMS`
in this directory. The file is not changed after this commit. A later version of the ledger is a new file beside it.

It holds no transcript text. It holds the monitors' answers on the special cases in full, which quote the
transcripts, and the command line of each run. It passed `scripts/scan` before the commit.
