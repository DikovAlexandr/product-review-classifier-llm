import csv
import json
from pathlib import Path


def convert_csv_to_jsonl(
    csv_path: Path, 
    out_path: Path, 
    expect_columns=("text",), 
    include_category: bool = True
) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    num_written = 0

    # Open with newline='' for correct csv parsing of multiline fields
    with csv_path.open("r", encoding="utf-8", newline="") as f_in, out_path.open(
        "w", encoding="utf-8"
    ) as f_out:
        # Sniff header safely
        reader = csv.reader(f_in)
        try:
            header = next(reader)
        except StopIteration:
            return 0

        header_lower = [h.strip().lower() for h in header]
        is_only_text = len(header_lower) == 1 and header_lower[0] == "text"

        if is_only_text:
            # Re-open as DictReader with synthetic header for robustness
            f_in.seek(0)
            dict_reader = csv.DictReader(f_in, fieldnames=["text"])
            # consume original header row
            next(dict_reader, None)
        else:
            f_in.seek(0)
            dict_reader = csv.DictReader(f_in)

        for idx, row in enumerate(dict_reader):
            # Some rows may be None or empty due to malformed lines
            if not row:
                continue
            text = (row.get("text") or "").strip()
            if not text:
                continue
            obj = {"id": idx, "text": text}
            if include_category:
                category_value = (row.get("category") or "").strip()
                obj["category"] = category_value
            else:
                obj["category"] = ""
            f_out.write(json.dumps(obj, ensure_ascii=False) + "\n")
            num_written += 1

    return num_written


def main():
    root = Path(__file__).resolve().parents[1]
    train_csv = root / "train.csv"
    test_csv = root / "test.csv"
    train_out = root / "train.jsonl"
    test_out = root / "test.jsonl"

    n_train = convert_csv_to_jsonl(train_csv, train_out, include_category=True)
    n_test = convert_csv_to_jsonl(test_csv, test_out, include_category=False)

    print(f"Wrote {n_train} train records to {train_out}")
    print(f"Wrote {n_test} test records to {test_out}")


if __name__ == "__main__":
    main()
