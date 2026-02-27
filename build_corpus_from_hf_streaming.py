"""
Script to build a Bangla corpus from Hugging Face dataset using streaming.

Downloads from: hishab/titulm-bangla-corpus
Extracts: 100 text documents with document_id and text
Output: 
  - bng_text_hf.txt - Plain text corpus for text_renderer
  - bng_corpus_hf.json - Structured data with document_id
  
Uses STREAMING to avoid downloading the entire dataset!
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

def download_huggingface_corpus_streaming(
    dataset_name: str = "hishab/titulm-bangla-corpus",
    num_samples: int = 100,
    output_dir: Path = None
) -> Dict[str, any]:
    """
    Download Bangla corpus from Hugging Face dataset using streaming.
    
    Streaming allows us to read the dataset without downloading all of it.
    
    Args:
        dataset_name: Name of the Hugging Face dataset
        num_samples: Number of documents to extract (default: 100)
        output_dir: Directory to save output files (default: example_data/text/)
    
    Returns:
        Dict with paths to generated files and statistics
    """
    
    if output_dir is None:
        output_dir = Path(__file__).parent / "example_data" / "text"
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"[1/4] Loading dataset: {dataset_name}")
    print(f"      Using STREAMING (no full download needed)")
    print(f"      This may take 30-60 seconds to connect...\n")
    
    try:
        # Load with streaming to avoid downloading entire dataset
        dataset = load_dataset(
            dataset_name, 
            trust_remote_code=True,
            streaming=True
        )
    except Exception as e:
        print(f"ERROR: Failed to load dataset: {e}")
        print(f"\nTroubleshooting:")
        print(f"  1. Check internet connection")
        print(f"  2. Verify dataset exists: hishab/titulm-bangla-corpus")
        print(f"  3. Try: pip install --upgrade datasets")
        sys.exit(1)
    
    # Check available splits
    print(f"Available splits: {list(dataset.keys())}")
    
    # Use 'train' split or first available split
    if 'train' in dataset:
        split_name = 'train'
    else:
        split_name = list(dataset.keys())[0]
    
    print(f"Using split: '{split_name}'")
    print(f"Streaming first {num_samples} documents...\n")
    
    data_split = dataset[split_name]
    
    # Get first sample to check structure
    print(f"[1/4] Checking dataset structure...")
    sample = None
    for item in data_split:
        sample = item
        break
    
    if sample is None:
        print("ERROR: Could not get sample from dataset")
        sys.exit(1)
    
    print(f"Dataset fields: {list(sample.keys())}")
    print(f"\nSample structure:")
    for key, value in sample.items():
        val_str = str(value)[:80]
        print(f"  {key}: {type(value).__name__} = {val_str}")
    
    # Extract samples from stream
    print(f"\n[2/4] Extracting {num_samples} documents from stream...")
    
    documents = []
    text_lines = []
    skipped = 0
    
    # Iterate through the streaming dataset
    for i, sample in enumerate(data_split):
        if i >= num_samples:
            break
        
        # Extract text and document_id
        doc_id = None
        text = None
        
        # Try different field name combinations for document_id
        for id_field in ['document_id', 'id', 'doc_id', 'document_ID', 'url', 'title']:
            if id_field in sample and sample[id_field]:
                doc_id = sample[id_field]
                break
        
        # Try different field name combinations for text
        for text_field in ['text', 'content', 'body', 'document_text', 'data', 'passage']:
            if text_field in sample and sample[text_field]:
                text = sample[text_field]
                break
        
        # If still not found, try first substantial string field
        if text is None:
            for field, value in sample.items():
                if isinstance(value, str) and len(value) > 20:
                    text = value
                    break
        
        if doc_id is None:
            doc_id = f"doc_{i:05d}"
        
        if text is None or not text.strip():
            skipped += 1
            if skipped <= 3:  # Print only first 3 skips
                print(f"  ⚠ Sample {i}: No valid text found, skipping...")
            continue
        
        # Clean text - remove excessive whitespace
        text = ' '.join(text.split())
        
        # Only keep reasonably long documents
        if len(text) < 20:
            skipped += 1
            continue
        
        # Store document
        documents.append({
            "document_id": str(doc_id),
            "text": text,
            "length": len(text)
        })
        
        # Add to plain text corpus
        text_lines.append(text)
        
        if (i + 1) % 10 == 0:
            print(f"  ✓ Extracted {len(documents)} documents (processed {i+1}, skipped {skipped})...")
    
    actual_count = len(documents)
    print(f"\n  ✓ Total successfully extracted: {actual_count} documents")
    print(f"  ⚠ Skipped: {skipped} documents (invalid or too short)")
    
    if actual_count == 0:
        print("ERROR: No valid documents extracted!")
        sys.exit(1)
    
    # Save plain text corpus for text_renderer
    print(f"\n[3/4] Saving corpus files...")
    
    plain_text_file = output_dir / "bng_text_hf.txt"
    with open(plain_text_file, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(text_lines))
    
    print(f"  ✅ Plain text corpus: {plain_text_file}")
    print(f"     Documents: {len(text_lines)}")
    print(f"     Total size: {sum(len(t) for t in text_lines):,} characters")
    
    # Save structured JSON for reference
    json_file = output_dir / "bng_corpus_hf.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump({
            "metadata": {
                "source": dataset_name,
                "split": split_name,
                "num_documents": len(documents),
                "total_characters": sum(len(t) for t in text_lines),
                "avg_document_length": sum(d['length'] for d in documents) // len(documents) if documents else 0,
            },
            "documents": documents
        }, f, ensure_ascii=False, indent=2)
    
    print(f"  ✅ Structured JSON: {json_file}")
    
    # Print sample documents
    print(f"\n[4/4] Sample documents:")
    print("-" * 80)
    
    for i, doc in enumerate(documents[:3]):
        print(f"\nDocument {i+1} (ID: {doc['document_id']}):")
        text_preview = doc['text'][:120]
        if len(doc['text']) > 120:
            text_preview += "..."
        print(f"  Text: {text_preview}")
        print(f"  Length: {doc['length']} characters")
    
    print("\n" + "=" * 80)
    
    return {
        "plain_text": plain_text_file,
        "json": json_file,
        "num_documents": len(documents),
        "total_characters": sum(len(t) for t in text_lines)
    }


def suggest_usage():
    """Print usage suggestions for the generated corpus."""
    
    corpus_file = Path("example_data/text/bng_text_hf.txt")
    
    print("\nNEXT STEPS:")
    print("=" * 80)
    
    if corpus_file.exists():
        print(f"\n1. The corpus file is ready: {corpus_file}")
        print(f"\n2. Add to your example.py configuration:")
        print("""
   In example_data/example.py, add a new corpus function:
   
   def bng_hf_data():
       \"\"\"Bangla corpus from Hugging Face dataset\"\"\"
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
   
   Then add to configs:
   configs = [
       ...
       bng_hf_data(),  # Add this
   ]
        """)
        
        print(f"\n3. Generate dataset with:")
        print(f"   python main.py --config example_data/example.py --dataset img")
        
        print(f"\n4. View corpus statistics:")
        print(f"   python -c \"import json; data=json.load(open('example_data/text/bng_corpus_hf.json')); ")
        print(f"             print(f'Docs: {{data[\\\"metadata\\\"][\\\"num_documents\\\"]}} | ")
        print(f"             Chars: {{data[\\\"metadata\\\"][\\\"total_characters\\\"]}}')\"")


if __name__ == "__main__":
    print("=" * 80)
    print("BANGLA CORPUS BUILDER - Hugging Face Dataset (STREAMING)")
    print("=" * 80)
    print()
    
    # Parse command line arguments
    num_samples = 100
    if len(sys.argv) > 1:
        try:
            num_samples = int(sys.argv[1])
        except ValueError:
            print(f"Usage: python build_corpus_from_hf_streaming.py [num_samples]")
            print(f"Example: python build_corpus_from_hf_streaming.py 100")
            sys.exit(1)
    
    print(f"Target: Extract {num_samples} Bengali text documents\n")
    
    try:
        result = download_huggingface_corpus_streaming(num_samples=num_samples)
        
        print("SUCCESS!")
        print("=" * 80)
        print(f"\nGenerated files:")
        print(f"  1. {result['plain_text'].name}")
        print(f"     → Plain text corpus for text_renderer")
        print(f"     → {result['num_documents']} documents")
        print(f"     → {result['total_characters']:,} total characters")
        print(f"\n  2. {result['json'].name}")
        print(f"     → Structured data with document IDs")
        
        suggest_usage()
        
        print("\n" + "=" * 80)
        
    except KeyboardInterrupt:
        print("\n\n⚠ Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
