# Data format

Schema v1.0 uses one JSON object per non-empty JSONL line:

```json
{"messages":[{"role":"user","content":"Hello"},{"role":"assistant","content":"Hi."}],"metadata":{"source":"demo"}}
```

Roles are system, developer, user, assistant, and tool. Each message needs non-empty string content. Multimodal payloads and structured tool-call formats require a declared extension/adapter; the base validator rejects them instead of flattening them.

Normalization preserves message text, carries extra top-level fields into metadata.source_fields, and adds schema_version. It does not perform semantic review.
