import os
import re
import pandas as pd

def parse_txt_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = [line.strip() for line in f if line.strip()]

    # Step 1: Extract CIK Number
    cik_line = next((line for line in lines if line.lower().startswith("cik number")), None)
    if not cik_line:
        return None
    cik = cik_line.split(":", 1)[-1].strip()
    if not cik:
        return None

    # Step 2: Find table start (try to find header or fallback to first valid 7-column row)
    header_idx = None
    for i, line in enumerate(lines):
        if "month-year" in line.lower() and "class of shares" in line.lower():
            header_idx = i
            break

    # Step 3: Find <END_OF_TABLE>
    end_marker_pattern = re.compile(r"<\s*end\s*[_\- ]*\s*of\s*[_\- ]*\s*table\s*>", re.IGNORECASE)

    # Step 4: Extract table rows
    table_rows = []
    if header_idx is not None:
        for idx, line in enumerate(lines[header_idx+1:], start=header_idx+1):
            if end_marker_pattern.search(line):
                break
            if "|" in line:
                parts = [p.strip(" *") for p in line.split("|")]
                if len(parts) == 7:
                    table_rows.append(parts)
    else:
        # Fallback: scan lines looking for valid 7-column rows (even if no header was found)
        started = False
        for line in lines:
            if end_marker_pattern.search(line):
                break
            if "|" in line:
                parts = [p.strip(" *") for p in line.split("|")]
                if len(parts) == 7:
                    table_rows.append(parts)
                    started = True
                elif started:
                    # stop early if table started but format breaks
                    break

    # Step 5: If no valid rows found, skip
    if not table_rows:
        return None

    # Step 6: Create DataFrame
    df = pd.DataFrame(table_rows, columns=[
        "Month-Year", "Class of Shares", "Number of Shares", "Average Price per Share",
        "Dollar Value of Shares Repurchased",
        "Shares Purchased as Part of Plans",
        "Remaining Capacity Under Plans"
    ])
    df.insert(0, "CIK Number", cik)
    df["Source File"] = os.path.basename(file_path)
    return df

# ?? Process entire folder of .txt files
def process_folder(input_folder, output_csv_path):
    all_data = []
    for filename in os.listdir(input_folder):
        if filename.endswith(".txt"):
            full_path = os.path.join(input_folder, filename)
            parsed_df = parse_txt_file(full_path)
            if parsed_df is not None:
                all_data.append(parsed_df)

    if all_data:
        combined_df = pd.concat(all_data, ignore_index=True)
        combined_df["CIK Number"] = "'" + combined_df["CIK Number"]  # Keep CIK string safe for Excel
        combined_df.to_csv(output_csv_path, index=False)
        print(f"? Saved parsed data to: {output_csv_path}")
    else:
        print("?? No valid tables found in any file.")

if __name__ == "__main__":
    input_folder = "/ocean/projects/ses110006p/apandey7/testing2_output/2005_10q"  # <- Change if needed
    output_csv = "testing2_2005_10q_outputcsv.csv"

    print(f"?? Parsing files in: {input_folder}")
    process_folder(input_folder, output_csv)

