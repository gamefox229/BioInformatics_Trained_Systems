
from pathlib import Path

def inspect_case_file():
    current_script_dir = Path(__file__).resolve().parent
    project_root = current_script_dir.parent
    folder_path = project_root / "data" / "parkinsons_cases"

    if not folder_path.exists():
        print(f"[Error] Folder not found at: {folder_path}")
        print("Make sure you run your dataset generator first to create the cases for the dataset")
        return



search_word = "rs"

print(f"=== Inspecting files in: {folder_path} ===")

for file_path in folder_path.iterdir():
    if file_path.is_file() and file_path.suffix == ".txt"
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                content = file.read()

            if search_word in content:
                print(f"\n--- Found match in: {file_path.name} ---")
              for line in content.splitlines():
                  line=line.strip()
                  if line.startswith("#") or not line:
                      continue
                        parts = line.split()
                        if len(parts) >= 4:
                            rsid, chrom, pos, genotype = parts[:4]

                            # Separate base pairs (e.g., 'AG' -> 'A' and 'G')
                            allele_1 = genotype[0] if len(genotype) > 0 else ""
                            allele_2 = genotype[1] if len(genotype) > 1 else ""

                            stored_gene_data.append(
                                {
                                    "file": file_path.name,
                                    "rsid": rsid,
                                    "chromosome": chrom,
                                    "position": pos,
                                    "allele_1": allele_1,
                                    "allele_2": allele_2,
                                }
                            )

                    print(f"Stored {len(stored_gene_data)} variants so far.")

        except (UnicodeDecodeError, PermissionError):
            continue


return stored_gene_data


if __name__ == "__main__":
   gene_data = inspect_case_file()


