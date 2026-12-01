#!/usr/bin/env bun
/**
 * Read-only Hugging Face Storage Bucket inventory/download helper.
 *
 * Default: list Parquet objects under the selected prefix.
 * Pass --download to download matching objects and write a SHA-256 manifest.
 */
import { S3Client } from "bun";
import { createHash } from "node:crypto";
import { mkdir, writeFile } from "node:fs/promises";
import { basename, join } from "node:path";

const bucketName = "Lmlm-bucket";
const endpoint = "https://qubuhub.s3.hf.co";
const prefixArg = process.argv.find((arg) => arg.startsWith("--prefix="));
const prefix = prefixArg?.slice("--prefix=".length) ?? "socratic/";
const shouldDownload = process.argv.includes("--download");
const outputDir = process.env.LMLM_DATASET_OUTPUT ?? "data/external/qubuhub-gsm8k";
const maxObjectBytes = Number(process.env.LMLM_MAX_OBJECT_BYTES ?? 25 * 1024 * 1024);
const maxTotalBytes = Number(process.env.LMLM_MAX_TOTAL_BYTES ?? 50 * 1024 * 1024);

if (!Number.isSafeInteger(maxObjectBytes) || maxObjectBytes <= 0 ||
    !Number.isSafeInteger(maxTotalBytes) || maxTotalBytes <= 0) {
  throw new Error("Download size limits must be positive safe integers.");
}

const bucket = new S3Client({
  endpoint,
  bucket: bucketName,
  region: "us-east-1",
});

type ListedObject = { key: string; size?: number };
const parquetObjects: ListedObject[] = [];
let continuationToken: string | undefined;

do {
  const page = await bucket.list({
    prefix,
    maxKeys: 1000,
    ...(continuationToken ? { continuationToken } : {}),
  });

  for (const object of page.contents ?? []) {
    if (object.key?.toLowerCase().endsWith(".parquet")) {
      parquetObjects.push({ key: object.key, size: object.size });
    }
  }

  continuationToken = page.isTruncated
    ? page.nextContinuationToken
    : undefined;

  if (page.isTruncated && !continuationToken) {
    throw new Error("Bucket listing is truncated but returned no continuation token.");
  }
} while (continuationToken);

console.log(JSON.stringify({
  bucket: bucketName,
  endpoint,
  prefix,
  parquet_objects: parquetObjects,
  download_enabled: shouldDownload,
}, null, 2));

if (!shouldDownload) {
  console.log("\nInventory only. Re-run with --download to retrieve these Parquet files.");
  process.exit(0);
}

if (parquetObjects.length === 0) {
  throw new Error(`No Parquet objects found under prefix: ${prefix}`);
}

const totalListedBytes = parquetObjects.reduce((sum, item) => sum + (item.size ?? 0), 0);
if (totalListedBytes > maxTotalBytes) {
  throw new Error(
    `Selected objects total ${totalListedBytes} bytes, above the ${maxTotalBytes}-byte limit. ` +
    "Narrow --prefix or explicitly raise LMLM_MAX_TOTAL_BYTES after reviewing the inventory.",
  );
}

await mkdir(outputDir, { recursive: true });
const manifestEntries: Array<{
  key: string;
  file: string;
  size_bytes: number;
  sha256: string;
}> = [];

for (const object of parquetObjects) {
  if (object.size !== undefined && object.size > maxObjectBytes) {
    throw new Error(
      `Refusing ${object.key}: ${object.size} bytes exceeds ${maxObjectBytes}-byte object limit.`,
    );
  }

  const data = await bucket.file(object.key).bytes();
  if (object.size !== undefined && data.byteLength !== object.size) {
    throw new Error(
      `Size mismatch for ${object.key}: expected ${object.size}, received ${data.byteLength}.`,
    );
  }

  const fileName = basename(object.key);
  if (!fileName || fileName === "." || fileName === "..") {
    throw new Error(`Unsafe object key: ${object.key}`);
  }

  const sha256 = createHash("sha256").update(data).digest("hex");
  await writeFile(join(outputDir, fileName), data);

  manifestEntries.push({
    key: object.key,
    file: fileName,
    size_bytes: data.byteLength,
    sha256,
  });

  console.log(`Downloaded ${object.key} (${data.byteLength} bytes; sha256 ${sha256})`);
}

const manifest = {
  dataset_id: "qubuhub-gsm8k-socratic",
  source_url: "https://huggingface.co/buckets/QUBUHUB/Lmlm-bucket",
  endpoint,
  bucket: bucketName,
  prefix,
  retrieved_at: new Date().toISOString(),
  verification: {
    object_size_checked: true,
    sha256_computed: true,
    parquet_records_inspected: false,
    license_verified: false,
  },
  files: manifestEntries,
};

await writeFile(
  join(outputDir, "source-manifest.json"),
  JSON.stringify(manifest, null, 2) + "\n",
  "utf8",
);

console.log(`\nWrote ${manifestEntries.length} files and source-manifest.json to ${outputDir}`);
