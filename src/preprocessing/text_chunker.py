import json
from pathlib import Path


REQUIRED_CHUNK_FIELDS = { 
    "claim_id",
    "chunk_id",
    "chunk_index",
    "source_file",
    "text",
    "text_length"
    }

def create_text_chunks(text:str, chunk_size:int = 1000, overlap:int = 100) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if (overlap < 0 or overlap >= chunk_size):
        raise ValueError("overlap must be greater than or equal to 0 and less than chunk_size")

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start = end - overlap

    return chunks

def build_chunk_records(claim_id:str, source_file:str, chunks:list[str]) -> list[dict]:

    chunk_records = []
    for index, chunk in enumerate(chunks, start=1):
        chunk_record = {
            "claim_id": claim_id,
            "chunk_id": f"{claim_id}_chunk_{index:03d}",
            "chunk_index": index,
            "source_file": source_file,
            "text": chunk,
            "text_length": len(chunk)
        }
        chunk_records.append(chunk_record)

    return chunk_records

def chunk_cleaned_claims(
        processed_dir: Path,
        chunk_size: int = 1000,
        overlap: int = 150
) -> list[Path]:
    cleaned_claims_dir = processed_dir / "cleaned_claims"
    chunks_output_dir = processed_dir / "chunks"
    chunks_output_dir.mkdir(parents=True, exist_ok=True)
    chunk_files = []

    if not cleaned_claims_dir.exists():
        print(f"No Cleaned claims directory found: {cleaned_claims_dir}")
        return chunk_files

    cleaned_files = sorted(cleaned_claims_dir.glob("*.txt"))

    if not cleaned_files:
        print(f"No cleaned claim files found in: {cleaned_claims_dir}")
        return chunk_files

    for cleaned_file in cleaned_files:
        claim_id = cleaned_file.stem
        output_path = chunks_output_dir / f"{claim_id}_chunks.json"


        if output_path.exists():
            print(f"Skipping already chunked claim text: {output_path}")
            chunk_files.append(output_path)
            continue

        cleaned_text = cleaned_file.read_text(encoding="utf-8")
        chunks = create_text_chunks(text=cleaned_text, chunk_size=chunk_size, overlap=overlap)
        chunk_records = build_chunk_records(claim_id=claim_id, source_file=cleaned_file.name, chunks=chunks)

        output_path.write_text(json.dumps(chunk_records, indent=2), encoding="utf-8")

        chunk_files.append(output_path)
        print(f"Chunk file created: {output_path} with {len(chunk_records)} chunks.")

    return chunk_files

def validate_chunk_records(chunk_records: list[dict]) -> dict:

    missing_metadata_count = 0
    empty_text_count = 0
    chunk_lengths = []

    for chunk_record in chunk_records:
        missing_fields = REQUIRED_CHUNK_FIELDS - set(chunk_record)
        
        if missing_fields:
            missing_metadata_count += 1

        chunk_text = chunk_record.get("text", "")

        if not chunk_text:
            empty_text_count += 1

        chunk_lengths.append(len(chunk_text))

    return {
        "chunk_count": len(chunk_records),
        "min_chunk_length": min(chunk_lengths) if chunk_lengths else 0,
        "max_chunk_length": max(chunk_lengths) if chunk_lengths else 0,
        "avg_chunk_length": round(sum(chunk_lengths) / len(chunk_lengths), 2)
        if chunk_lengths
        else 0,
        "missing_metadata_count": missing_metadata_count,
        "empty_text_count": empty_text_count,
        "is_valid": missing_metadata_count == 0 and empty_text_count == 0,
    }


def validate_chunk_files(processed_dir: Path) -> list[Path]:
    chunks_dir = processed_dir / "chunks"
    reports_dir = processed_dir / "chunk_reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    report_files = []

    if not chunks_dir.exists():
        print(f"No chunks directory found: {chunks_dir}")
        return report_files

    chunk_files = sorted(chunks_dir.glob("*_chunks.json"))

    if not chunk_files:
        print(f"No chunk json files found in: {chunks_dir}")
        return report_files

    for chunk_file in chunk_files:
        output_path = reports_dir / f"{chunk_file.stem}_report.json"

        if output_path.exists():
            print(f"Skipping existing chunk validation report: {output_path}")
            report_files.append(output_path)
            continue

        chunk_records = json.loads(chunk_file.read_text(encoding="utf-8"))
        report = validate_chunk_records(chunk_records)
        report["chunk_file"] = chunk_file.name

        output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        report_files.append(output_path)

        print(f"Chunk validation report created: {output_path} (valid: {report['is_valid']})")

    return report_files


   
