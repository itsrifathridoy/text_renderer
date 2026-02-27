"""
Script to download and build a Bangla corpus from Hugging Face dataset.

Downloads from: hishab/titulm-bangla-corpus
Extracts: 100 text documents with document_id and text
Output: 
  - bng_text_hf.txt - Plain text corpus for text_renderer
  - bng_corpus_hf.json - Structured data with document_id
"""

import json
from pathlib import Path
from typing import List, Dict
import sys

# Ensure datasets library is installed
try:
    from datasets import load_dataset
except ImportError:
    print("ERROR: datasets library not installed")
    print("Install with: pip install datasets")
    sys.exit(1)

def download_huggingface_corpus(
    dataset_name: str = "hishab/titulm-bangla-corpus",
    num_samples: int = 100,
    output_dir: Path = None
) -> Dict[str, Path]:
    """
    Download Bangla corpus from Hugging Face dataset.
    
    Args:
        dataset_name: Name of the Hugging Face dataset
        num_samples: Number of documents to extract (default: 100)
        output_dir: Directory to save output files (default: example_data/text/)
    
    Returns:
        Dict with paths to generated files
    """
    
    if output_dir is None:
        output_dir = Path(__file__).parent / "example_data" / "text"
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"[1/4] Loading dataset: {dataset_name}")
    print(f"      (This may take a minute on first run...)")
    
    try:
        dataset = load_dataset(dataset_name, trust_remote_code=True)
    except Exception as e:
        print(f"ERROR: Failed to load dataset: {e}")
        print(f"Make sure the dataset exists and you have internet connection")
        sys.exit(1)
    
    # Check available splits
    print(f"\nAvailable splits: {list(dataset.keys())}")
    
    # Use 'train' split or first available split
    if 'train' in dataset:
        split_name = 'train'
    else:
        split_name = list(dataset.keys())[0]
    
    print(f"Using split: '{split_name}'")
    
    data_split = dataset[split_name]
    total_samples = len(data_split)
    
    print(f"Total samples available: {total_samples}")
    
    if num_samples > total_samples:
        print(f"WARNING: Requested {num_samples} samples but only {total_samples} available")
        print(f"Using all {total_samples} samples")
        num_samples = total_samples
    
    # Check dataset structure
    print(f"\nDataset features: {data_split.column_names}")
    
    # Determine which fields contain document_id and text
    sample = data_split[0]
    print(f"\nSample data structure:")
    for key, value in sample.items():
        print(f"  {key}: {type(value).__name__} = {str(value)[:100]}")
    
    # Extract samples
    print(f"\n[2/4] Extracting {num_samples} documents...")
    
    documents = []
    text_lines = []
    
    for i in range(min(num_samples, total_samples)):
        sample = data_split[i]
        
        # Extract text and document_id
        # Try common field names
        doc_id = None
        text = None
        
        # Try different field name combinations
        for id_field in ['document_id', 'id', 'doc_id', 'document_ID']:
            if id_field in sample:
                doc_id = sample[id_field]
                break
        
        for text_field in ['text', 'content', 'body', 'document_text']:
            if text_field in sample:
                text = sample[text_field]
                break
        
        # If still not found, try first string field for text and any field for id
        if text is None:
            for field, value in sample.items():
                if isinstance(value, str) and len(value) > 10:
                    text = value
                    break
        
        if doc_id is None:
            doc_id = f"doc_{i:05d}"
        
        if text is None or not text.strip():
            print(f"  WARNING: Sample {i} has no valid text, skipping...")
            continue
        
        # Clean text
        text = text.strip()
        
        # Store document
        documents.append({
            "document_id": str(doc_id),
            "text": text
        })
        
        # Add to plain text corpus
        text_lines.append(text)
        
        if (i + 1) % 20 == 0:
            print(f"  Extracted {i + 1} documents...")
    
    print(f"  Total extracted: {len(documents)} documents")
    
    # Save plain text corpus for text_renderer
    print(f"\n[3/4] Saving corpus files...")
    
    plain_text_file = output_dir / "bng_text_hf.txt"
    with open(plain_text_file, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(text_lines))
    
    print(f"  ✅ Plain text corpus: {plain_text_file}")
    print(f"     Size: {len(text_lines)} paragraphs")
    print(f"     Total chars: {sum(len(t) for t in text_lines):,}")
    
    # Save structured JSON for reference
    json_file = output_dir / "bng_corpus_hf.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump({
            "metadata": {
                "source": dataset_name,
                "split": split_name,
                "num_documents": len(documents),
                "num_paragraphs": len(text_lines)
            },
            "documents": documents
        }, f, ensure_ascii=False, indent=2)
    
    print(f"  ✅ Structured JSON: {json_file}")
    
    # Print sample documents
    print(f"\n[4/4] Sample documents:")
    print("-" * 80)
    
    for i, doc in enumerate(documents[:3]):
        print(f"\nDocument {i+1}:")
        print(f"  ID: {doc['document_id']}")
        print(f"  Text: {doc['text'][:150]}...")
        print()
    
    return {
        "plain_text": plain_text_file,
        "json": json_file,
        "num_documents": len(documents)
    }


def update_example_config(corpus_file: Path):
    """
    Update example.py to use the new Hugging Face corpus.
    
    Args:
        corpus_file: Path to the new corpus file
    """
    example_file = Path(__file__).parent / "example_data" / "example.py"
    
    if not example_file.exists():
        print(f"\nWARNING: Could not find {example_file}")
        return
    
    # Read current content
    with open(example_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check if we should add a new configuration
    if "bng_text_hf.txt" not in content:
        print(f"\nTo use the new corpus, update example.py to reference: {corpus_file.name}")
        print(f"Example configuration:")
        print("""
def bng_hf_data():
    return base_cfg(
        inspect.currentframe().f_code.co_name,
        corpus=CharCorpus(
            CharCorpusCfg(
                text_paths=[TEXT_DIR / "bng_text_hf.txt"],
                filter_by_chars=True,
                chars_file=CHAR_DIR / "bng.txt",
                length=(5, 10),
                char_spacing=(-0.3, 1.3),
                use_harfbuzz=True,
                script="Beng",
                language="bn",
                **font_cfg
            ),
        ),
    )

# Then add to configs list:
configs = [
    ...
    bng_hf_data(),
]
        """)


if __name__ == "__main__":
    print("=" * 80)
    print("BANGLA CORPUS BUILDER - Hugging Face Dataset")
    print("=" * 80)
    
    # Parse command line arguments
    num_samples = 100
    if len(sys.argv) > 1:
        try:
            num_samples = int(sys.argv[1])
        except ValueError:
            print(f"ERROR: Invalid number of samples: {sys.argv[1]}")
            sys.exit(1)
    
    print(f"\nTarget: {num_samples} documents\n")
    
    try:
        result = download_huggingface_corpus(num_samples=num_samples)
        
        print("\n" + "=" * 80)
        print("SUCCESS!")
        print("=" * 80)
        print(f"\nGenerated files:")
        print(f"  1. Plain text corpus: {result['plain_text']}")
        print(f"     Use this for text_renderer")
        print(f"\n  2. Structured JSON: {result['json']}")
        print(f"     Contains document_id and text for each document")
        print(f"\nTotal documents extracted: {result['num_documents']}")
        
        # Offer to update config
        update_example_config(result['plain_text'])
        
        print("\n" + "=" * 80)
        print("NEXT STEPS:")
        print("=" * 80)
        print("""
1. Use the new corpus in your configuration:
   
   TEXT_DIR / "bng_text_hf.txt"

2. Regenerate dataset with the new corpus:
   
   python main.py --config example_data/example.py --dataset img

3. View the corpus structure:
   
   python -c "import json; data = json.load(open('example_data/text/bng_corpus_hf.json')); \\
             print(f'Documents: {len(data[\"documents\"])}'); \\
             print('Sample:', data['documents'][0])"
        """)
        
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
