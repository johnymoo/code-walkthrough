#!/bin/bash
#
# Extract and document a specific module or file
# Usage: ./extract_module.sh <file-or-directory> [output-file]

set -e

MODULE_PATH="$1"
OUTPUT_FILE="${2:-walkthrough.md}"

if [ -z "$MODULE_PATH" ]; then
    echo "Usage: $0 <file-or-directory> [output-file]"
    echo "Example: $0 internal/handler walkthrough.md"
    exit 1
fi

if [ ! -e "$MODULE_PATH" ]; then
    echo "Error: '$MODULE_PATH' not found"
    exit 1
fi

# Get module name from path
MODULE_NAME=$(basename "$MODULE_PATH")

echo "Extracting module: $MODULE_NAME"
echo "Output: $OUTPUT_FILE"

# Add section header
showboat note "$OUTPUT_FILE" "

## Module: $MODULE_NAME

Location: \`$MODULE_PATH\`
"

if [ -d "$MODULE_PATH" ]; then
    # It's a directory
    echo "Directory detected, listing contents..."
    showboat exec "$OUTPUT_FILE" bash "ls -la $MODULE_PATH/"
    
    # Find and show main files
    echo "Extracting key files..."
    find "$MODULE_PATH" -maxdepth 1 -type f \( \
        -name "*.go" -o \
        -name "*.py" -o \
        -name "*.js" -o \
        -name "*.ts" -o \
        -name "*.rs" -o \
        -name "*.java" \
    \) | head -5 | while read -r file; do
        filename=$(basename "$file")
        echo "Adding: $filename"
        showboat note "$OUTPUT_FILE" "
### File: $filename
"
        # Show first 80 lines
        showboat exec "$OUTPUT_FILE" bash "head -80 $file"
    done
    
elif [ -f "$MODULE_PATH" ]; then
    # It's a file
    echo "File detected, extracting content..."
    
    # Show file size
    showboat exec "$OUTPUT_FILE" bash "wc -l $MODULE_PATH"
    
    # Show the file content (first 100 lines)
    showboat exec "$OUTPUT_FILE" bash "head -100 $MODULE_PATH"
fi

echo "✅ Module extraction complete"
