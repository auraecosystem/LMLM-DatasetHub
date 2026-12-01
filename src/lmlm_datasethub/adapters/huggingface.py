"""Optional Hugging Face Datasets adapter."""
class HuggingFaceAdapter:
    def iter_records(self, source: str, split: str = "train"):
        try:
            from datasets import load_dataset
        except ImportError as exc:
            raise RuntimeError('Install with: pip install -e ".[huggingface]"') from exc
        for record in load_dataset(source, split=split):
            yield dict(record)
