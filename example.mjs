
import {
  S3Client,
  GetObjectCommand,
  ListObjectsV2Command,
} from "@aws-sdk/client-s3";

import { FetchHttpHandler } from "@smithy/fetch-http-handler";

const s3 = new S3Client({
  requestHandler: new FetchHttpHandler(),
  endpoint: "https://qubuhub.s3.hf.co",
  region: "us-east-1",
  forcePathStyle: true,
  requestChecksumCalculation: "WHEN_REQUIRED",
  responseChecksumValidation: "WHEN_REQUIRED",
});

const BUCKET = "Lmlm-bucket";

async function main() {
  // List bucket objects
  const listing = await s3.send(
    new ListObjectsV2Command({
      Bucket: BUCKET,
      MaxKeys: 20,
    })
  );

  console.log("Bucket contents:");

  for (const object of listing.Contents ?? []) {
    console.log(object.Key, object.Size);
  }

  // Download example.txt
  const response = await s3.send(
    new GetObjectCommand({
      Bucket: BUCKET,
      Key: "example.txt",
    })
  );

  console.log("\nFile contents:");
  console.log(await response.Body.transformToString());
}

main().catch((error) => {
  console.error("S3 operation failed:", error);
  process.exitCode = 1;
});
