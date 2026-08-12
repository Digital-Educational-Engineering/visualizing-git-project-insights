#!/bin/bash

# Exit immediately if any command fails
set -e

# Store the absolute workspace root path
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

REPO_DIR=""

ANONYMIZE_FLAG=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --repo-dir|-r)
            if [[ $# -lt 2 ]]; then
                echo "Error: --repo-dir requires a path argument."
                exit 1
            fi
            REPO_DIR="$2"
            shift 2
            ;;
        --repo-dir=*)
            REPO_DIR="${1#*=}"
            shift
            ;;
        --anonymize|-a)
            ANONYMIZE_FLAG="--anonymize"
            shift
            ;;
        *)
            echo "Error: unknown option '$1'."
            exit 1
            ;;
    esac
done

CODEPARSER_ARGS=()
if [[ -n "$REPO_DIR" ]]; then
    CODEPARSER_ARGS+=("-Dexec.args=\"$REPO_DIR\"")
fi

echo "=========================================================="
echo "=== Step 1: Building and Running CodeParser (Java) ==="
echo "=========================================================="

if [ -d "$ROOT_DIR/CodeParser" ]; then
    cd "$ROOT_DIR/CodeParser"
    mvn clean compile
    
    echo "Running CodeParser AST generation..."
    mvn exec:java -Dexec.mainClass="codeparser.Main" "${CODEPARSER_ARGS[@]}"
    
    echo "Copying generated CSV datasets to DataVisualizer..."
    mkdir -p "$ROOT_DIR/DataVisualizer/data"
    
    # Find all *_csvs output directories and copy them to the visualizer data directory
    for dir in *_csvs; do
        if [ -d "$dir" ]; then
            echo "Moving metrics folder: $dir -> DataVisualizer/data/"
            cp -r "$dir" "$ROOT_DIR/DataVisualizer/data/"
        fi
    done
else
    echo "Error: CodeParser directory not found!"
    exit 1
fi

echo "=========================================================="
echo "=== Step 2: Installing requirements & Running DataVisualizer ==="
echo "=========================================================="

if [ -d "$ROOT_DIR/DataVisualizer" ]; then
    cd "$ROOT_DIR/DataVisualizer"
    
    echo "Installing Python library dependencies..."
    pip3 install -r requirements.txt --quiet
    
    echo "Executing DataVisualizer plot generation..."
    PYTHONPATH=. python3 main.py $ANONYMIZE_FLAG
    
    echo "=========================================================="
    echo "Analysis successfully completed! Plots are generated in:"
    echo "  $ROOT_DIR/DataVisualizer/plots"
    echo "=========================================================="
else
    echo "Error: DataVisualizer directory not found!"
    exit 1
fi
