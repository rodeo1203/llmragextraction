import os
import shutil

def process_files(source_base, dest_base, target_year):
    """
    Processes files from a specified year folder in source_base and copies them 
    into new destination folders based on the quarter and whether they are 
    10-K (or 10-KT) or 10-Q (or 10-QT). Files containing the substrings
    '_10-Q-A_' or '_10-K-A_' are excluded.

    Parameters:
      - source_base: Path to the directory that contains year folders (e.g., 2011, 2012, …).
      - dest_base: Path where the new output folders will be created.
      - target_year: The year folder to process (as a string, e.g., "2011").
    """
    
    # Define the substrings that determine which group a file belongs to.
    patterns_10k = ["_10-K", "10-KT"]  # Files matching these go to the 10-K group.
    patterns_10q = ["_10-Q", "10-QT"]  # Files matching these go to the 10-Q group.

    # Define the quarter folders we expect inside each year folder.
    quarters = ["QTR1", "QTR2", "QTR3", "QTR4"]

    # Build the path to the target year folder.
    year_path = os.path.join(source_base, target_year)
    if not os.path.exists(year_path):
        print(f"Year folder {year_path} does not exist. Skipping {target_year}.")
        return

    # Loop over each quarter folder.
    for quarter in quarters:
        quarter_path = os.path.join(year_path, quarter)
        if not os.path.exists(quarter_path):
            print(f"Quarter folder {quarter_path} does not exist. Skipping {quarter}.")
            continue

        # Process each .txt file in the quarter folder.
        for filename in os.listdir(quarter_path):
            if not filename.endswith(".txt"):
                continue  # Skip non-txt files

            # Exclude files that contain the unwanted patterns.
            if "_10-Q-A_" in filename or "_10-K-A_" in filename:
                continue

            file_path = os.path.join(quarter_path, filename)
            
            # Determine which group this file belongs to by checking its filename.
            if any(pattern in filename for pattern in patterns_10k):
                group = "10-K"
            elif any(pattern in filename for pattern in patterns_10q):
                group = "10-Q"
            else:
                # Skip files that do not match any of the desired patterns.
                continue

            # Create the destination folder name, e.g., "2011 10-K QTR1" or "2011 10-Q QTR2".
            dest_folder_name = f"{target_year} {group} {quarter}"
            dest_folder_path = os.path.join(dest_base, dest_folder_name)
            os.makedirs(dest_folder_path, exist_ok=True)

            # Copy the file into the appropriate destination folder.
            shutil.copy(file_path, os.path.join(dest_folder_path, filename))
            print(f"Copied {filename} to {dest_folder_path}")

if __name__ == "__main__":
    # Use raw strings to avoid issues with backslashes on Windows.
    source_base = r"D:\Code\Winter project\DATA DOWNLOAD\10-X_C_2024"
    dest_base   = r"D:\Code\Winter project\DATA DOWNLOAD\OUTPUT newest"

    # Process files for each year from 2011 to 2015 (adjust the range as needed).
    for year in range(2024,2026):  # This processes years 2011, 2012, 2013, 2014, and 2015.
        process_files(source_base, dest_base, target_year=str(year))
