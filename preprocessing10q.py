import os
import re

def extract_text_with_ids(file_path):
    """
    Reads the file at file_path, extracts the IRS Number and CENTRAL INDEX KEY,
    then extracts one or more text sections starting at "ITEM 2 UNREGISTERED SALE"
    up to either "ITEM 3", "ITEM 4", "ITEM 5", or "ITEM 6", or after 12,000 characters.

    Returns:
        cik_number: The CENTRAL INDEX KEY (or "UNKNOWN" if not found).
        output_text: The processed text including IRS and CIK info.
        
    Raises:
        ValueError: If both IRS and CIK numbers are missing.
    """
    # Read the content of the file
    with open(file_path, 'r', encoding='utf-8') as file:
        text = file.read()

    # Extract IRS Number
    irs_pattern = re.compile(r"IRS\s*NUMBER[:\s]*([0-9]+)", re.IGNORECASE)
    irs_match = irs_pattern.search(text)
    irs_number = irs_match.group(1) if irs_match else "UNKNOWN"

    # Extract Central Index Key
    cik_pattern = re.compile(r"CENTRAL\s*INDEX\s*KEY[:\s]*([0-9]+)", re.IGNORECASE)
    cik_match = cik_pattern.search(text)
    cik_number = cik_match.group(1) if cik_match else "UNKNOWN"

    # If either IRS number or CIK number is UNKNOWN, raise an error
    if irs_number == "UNKNOWN" and cik_number == "UNKNOWN":
        raise ValueError(f"Missing IRS and CIK number in file: {file_path}")

    # Define regex pattern for the starting point: "ITEM 2 UNREGISTERED SALE"
    start_pattern = re.compile(
        r"ITEM\s*2\.?\s*UNREGISTERED\s*SALE",
        re.IGNORECASE
    )

    # Define the end condition as either "ITEM 3", "ITEM 4", "ITEM 5", or "ITEM 6"
    end_pattern = re.compile(
        r"ITEM\s*(3|4|5|6)",
        re.IGNORECASE
    )

    # Find all matches for the starting pattern
    matches = start_pattern.finditer(text)
    extracted_sections = []

    for match in matches:
        start_index = match.start()
        subsequent_text = text[start_index:]
        end_match = end_pattern.search(subsequent_text)
        end_index = start_index + 12000  # default to 12,000 characters

        if end_match:
            end_index = min(end_index, start_index + end_match.start())

        extracted_text = text[start_index:end_index].strip()

        # Only include sections with at least 20 words
        if len(extracted_text.split()) >= 20:
            extracted_sections.append(extracted_text)

    # Combine extracted sections and prepend IRS and CIK numbers
    output_text = (
        f"IRS NUMBER:\t{irs_number}\nCENTRAL INDEX KEY:\t{cik_number}\n\n" +
        "\n\n".join(extracted_sections)
    )

    return cik_number, output_text

def process_folder(input_folder, output_folder, year, quarter):
    """
    Processes all .txt files in input_folder using the extract_text_with_ids function.
    Writes the processed output into output_folder using a naming scheme based on the CIK number,
    year, and quarter. If duplicate file names occur, a counter is appended.
    
    Parameters:
        input_folder (str): Path to the folder containing the .txt files.
        output_folder (str): Path to the folder where processed files will be saved.
        year (str): The year string extracted from the folder name.
        quarter (str): The quarter string (e.g., "QTR1") extracted from the folder name.
    """
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for filename in os.listdir(input_folder):
        if filename.endswith(".txt"):
            input_path = os.path.join(input_folder, filename)
            try:
                cik_number, output_text = extract_text_with_ids(input_path)

                # Create the output filename using the extracted CIK number, year, and quarter.
                output_filename = f"{cik_number}-10Q{year}-{quarter}.txt"
                output_path = os.path.join(output_folder, output_filename)

                # Handle duplicate file names by appending (1), (2), etc.
                counter = 1
                while os.path.exists(output_path):
                    output_filename = f"{cik_number}-10Q{year}-{quarter}({counter}).txt"
                    output_path = os.path.join(output_folder, output_filename)
                    counter += 1

                # Write the processed text to the output file.
                with open(output_path, 'w', encoding='utf-8') as output_file:
                    output_file.write(output_text)

                print(f"Processed {filename} -> {output_filename}")
            except ValueError as e:
                print(e)

def process_all_subfolders(base_input, base_output):
    """
    Iterates over all subfolders in base_input. Only processes folders whose names contain "10-Q".
    For each such folder, extracts the year and quarter from the folder name,
    creates an output folder with " preproc" appended to the original folder name,
    and processes the files.
    
    Parameters:
        base_input (str): The folder that contains the sorted subfolders.
        base_output (str): The parent folder where individual preprocessed folders will be created.
    """
    if not os.path.exists(base_output):
        os.makedirs(base_output)

    # Iterate over every subfolder in the base_input folder.
    for folder in os.listdir(base_input):
        folder_path = os.path.join(base_input, folder)
        if os.path.isdir(folder_path):
            # Process only folders that contain "10-Q" (skip others)
            if "10-Q" not in folder:
                continue

            # Extract the year (assumed to be the first token) from the folder name.
            parts = folder.split()
            year = parts[0]

            # Extract the quarter (the first token starting with "QTR", case-insensitive)
            quarter = None
            for token in parts:
                if token.upper().startswith("QTR"):
                    quarter = token.upper()
                    break
            if quarter is None:
                quarter = "QTR?"  # fallback if quarter not found

            # Create the output folder with " preproc" appended to the original folder name.
            output_folder_name = f"{folder} preproc"
            output_folder = os.path.join(base_output, output_folder_name)

            print(f"Processing folder: {folder_path} -> {output_folder}")
            process_folder(folder_path, output_folder, year, quarter)

if __name__ == "__main__":
    # Set base_input to the folder containing your previously sorted folders 
    # (e.g., folders named "2011 10-Q QTR1", "2012 10-Q QTR2", etc.)
    base_input = r"D:\Code\Winter project\DATA DOWNLOAD\OUTPUT newest"
    
    # Set base_output to the parent folder where individual preprocessed folders will be created.
    base_output = r"D:\Code\Winter project\DATA DOWNLOAD\PREPROCESSED 10-Q new"
    
    # Process only the subfolders that correspond to 10-Q files.
    process_all_subfolders(base_input, base_output)
