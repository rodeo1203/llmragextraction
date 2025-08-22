import os
import re

def extract_text_with_ids(file_path):
    # Read the content of the file
    with open(file_path, 'r', encoding='utf-8') as file:
        text = file.read()

    # Define regex pattern to extract IRS Number
    irs_pattern = re.compile(r"IRS\s*NUMBER[:\s]*([0-9]+)", re.IGNORECASE)
    irs_match = irs_pattern.search(text)
    irs_number = irs_match.group(1) if irs_match else "UNKNOWN"

    # Define regex pattern to extract Central Index Key
    cik_pattern = re.compile(r"CENTRAL\s*INDEX\s*KEY[:\s]*([0-9]+)", re.IGNORECASE)
    cik_match = cik_pattern.search(text)
    cik_number = cik_match.group(1) if cik_match else "UNKNOWN"

    # If either IRS number or CIK number is UNKNOWN, raise an error
    if irs_number == "UNKNOWN" and cik_number == "UNKNOWN":
        raise ValueError(f"Missing IRS and CIK number in file: {file_path}")

    # Define regex pattern for the starting point
    start_pattern = re.compile(
        r"PART\s*(II|2)\.?\s*ITEM\.?\s*5",
        re.IGNORECASE
    )

    # Define the end condition as either when it encounters "ITEM 6" or "ITEM 7" or 12000 characters 
    # (12000 characters are inline with around 4000 tokens, which is a good input size for the Llama 8B model)

    end_pattern = re.compile(r"ITEM\s*(6|7)", re.IGNORECASE)

    # Find all matches for the starting pattern
    matches = start_pattern.finditer(text)
    extracted_sections = []

    for match in matches:
        start_index = match.start()

        # Search for "ITEM 6" or "ITEM 7" from the match point
        subsequent_text = text[start_index:]
        end_match = end_pattern.search(subsequent_text)
        end_index = start_index + 12000  # Default to 12000 characters 

        if end_match:
            end_index = min(end_index, start_index + end_match.start())

        # Extract the relevant text
        extracted_text = text[start_index:end_index].strip()

        # Filter out sections smaller than 20 characters
        if len(extracted_text.split()) >= 20:
            extracted_sections.append(extracted_text)

    # Combine all sections into a single text variable and prepend IRS and CIK Numbers
    output_text = f"IRS NUMBER:\t{irs_number}\nCENTRAL INDEX KEY:\t{cik_number}\n\n" + '\n\n'.join(extracted_sections)

    return cik_number, output_text

def process_folder(input_folder, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for filename in os.listdir(input_folder):
        if filename.endswith(".txt"):
            input_path = os.path.join(input_folder, filename)
            try:
                cik_number, output_text = extract_text_with_ids(input_path)

                # Define the base output file name
                output_filename = f"{cik_number}-10K2023.txt"
                output_path = os.path.join(output_folder, output_filename)

                # Handle duplicate file names by appending (1), (2), etc.
                counter = 1
                while os.path.exists(output_path):
                    output_filename = f"{cik_number}-10K2023({counter}).txt"
                    output_path = os.path.join(output_folder, output_filename)
                    counter += 1

                # Save the extracted content to the output file
                with open(output_path, 'w', encoding='utf-8') as output_file:
                    output_file.write(output_text)

                print(f"Processed {filename} -> {output_filename}")
            except ValueError as e:
                print(e)

# Example usage
input_folder = 'D:/Code/Winter project/Data/10-k'  # Replace with the path to your input folder
output_folder = 'D:/Code/Winter project/Data/10-K 2023 preproc'  # Replace with the path to your output folder
process_folder(input_folder, output_folder)