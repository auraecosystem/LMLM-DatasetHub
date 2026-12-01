# Hugging Face Storage Bucket ingestion

LMLM-DatasetHub can use Bun's built-in S3-compatible client to retrieve objects
from the QUBUHUB Hugging Face Storage Bucket. This adapter is a **read-only
download helper**: it does not upload, overwrite, or delete bucket objects.

Source: https://huggingface.co/buckets/QUBUHUB/Lmlm-bucket

## Prerequisites

- Bun with the built-in `S3Client` API.
- A Hugging Face Storage Bucket access key and secret with read/list permission.
- Credentials available as `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
  (or Bun's `S3_ACCESS_KEY_ID` and `S3_SECRET_ACCESS_KEY` variables).

Do not commit credentials or put them in source files. Bun loads supported
environment variables from the process environment and `.env` files.

## Inventory first

From the repository root:

```bash
bun run scripts/huggingface-storage-bucket.ts
```

The default prefix is `socratic/`. To inspect another configuration:

```bash
bun run scripts/huggingface-storage-bucket.ts --prefix=main/
```

The command paginates the S3 object listing and prints matching Parquet keys and
object sizes. It does not download data unless `--download` is supplied.

## Download selected Parquet objects

After reviewing the inventory:

```bash
bun run scripts/huggingface-storage-bucket.ts --download
```

To download a different configuration:

```bash
bun run scripts/huggingface-storage-bucket.ts --prefix=main/ --download
```

Files are written outside the source package under
`data/external/qubuhub-gsm8k/` by default. The script computes SHA-256 for
each downloaded file and writes `source-manifest.json`.

### Safety limits

Default limits are 25 MiB per object and 50 MiB total per invocation. Override
only after inspecting the inventory:

- `LMLM_MAX_OBJECT_BYTES`
- `LMLM_MAX_TOTAL_BYTES`
- `LMLM_DATASET_OUTPUT`

The script checks the downloaded byte count against S3's listed size. It does
not parse Parquet records, validate the dataset schema, recompute dataset
statistics, or verify the dataset license. Those checks remain pending until
the downloaded files are processed by the Python DatasetHub pipeline.

## Follow-up validation

Once downloaded, inspect the files with a Parquet reader and produce a separate
validation report. Do not mark the catalog entry as verified merely because
the S3 download and checksum succeeded. Dataset license and source permissions
must be reviewed independently.

## Runtime API reference

The implementation uses Bun's built-in `S3Client.list()`, `S3Client.file()`,
and `S3File.bytes()` APIs. See the
[Bun S3 documentation](https://bun.sh/docs/runtime/s3).
