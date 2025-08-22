#!/bin/bash

#SBATCH -J llama_extract_array3             # Job name
#SBATCH -p GPU-shared                      # Use GPU-shared partition (supports H100s)
#SBATCH --gpus=h100-80:1                   # Request 1 V100 GPU
#SBATCH -t 24:00:00                        # Time limit (20 hours)
#SBATCH --array=1-4%4                      # Run 4 jobs in parallel (for 4 folders)
#SBATCH -o /ocean/projects/ses110006p/apandey7/output/llama_extract_%A_%a.out
#SBATCH -e /ocean/projects/ses110006p/apandey7/output/llama_extract_%A_%a.err

# --------------------------------------------------------------
# Load environment
module load anaconda3/2024.10-1
conda activate /ocean/projects/ses110006p/apandey7/envs/torch_env

# --------------------------------------------------------------
# Base input/output directories
INPUT_DIR="/ocean/projects/ses110006p/apandey7/testing2"
OUTPUT_DIR="/ocean/projects/ses110006p/apandey7/2005_24_outputh100"

# Select folder for this SLURM array task
FOLDER=$(find "$INPUT_DIR" -mindepth 1 -maxdepth 1 -type d | sort -V | sed -n "${SLURM_ARRAY_TASK_ID}p")

# Error handling: no folder found
if [ -z "$FOLDER" ]; then
  echo "Error: No folder found for SLURM_ARRAY_TASK_ID=${SLURM_ARRAY_TASK_ID}"
  exit 1
fi

echo "Processing folder: $FOLDER"

# Create matching output folder
FOLDER_NAME=$(basename "$FOLDER")
OUTPUT_SUBDIR="$OUTPUT_DIR/$FOLDER_NAME"
mkdir -p "$OUTPUT_SUBDIR"

# Log how many files we’re about to process
FILE_COUNT=$(find "$FOLDER" -name '*.txt' | wc -l)
echo "Total .txt files in $FOLDER: $FILE_COUNT"

# Run your Python script
python testing2_code.py "$FOLDER" "$OUTPUT_SUBDIR"
