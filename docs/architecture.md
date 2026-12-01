# Architecture

DatasetHub is the data lifecycle layer for LMLM and is decoupled from LMLM-Core and Lmlmruntime.

Pipeline: catalog → source adapter → schema validation → normalization → quality checks/deduplication → optional tokenizer-specific preprocessing → export.

Boundaries:
- No model inference or model-weight hosting.
- No tokenizer assumptions in the core package.
- Optional integrations load lazily.
- Imported records are untrusted and never executed.
