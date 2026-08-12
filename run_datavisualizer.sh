#!/bin/bash

# Exit immediately if any command fails
set -e

# Store absolute workspace root path
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

ANONYMIZE_FLAG=""
DATA_DIR=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --anonymize|-a)
            ANONYMIZE_FLAG="--anonymize"
            shift
            ;;
        --data-dir|-d)
            if [[ $# -lt 2 ]]; then
                echo "Error: --data-dir requires a path argument."
                exit 1
            fi
            DATA_DIR="$2"
            shift 2
            ;;
        --data-dir=*)
            DATA_DIR="${1#*=}"
            shift
            ;;
        *)
            echo "Error: unknown option '$1'."
            echo "Usage: ./run_datavisualizer.sh [--data-dir PATH] [--anonymize]"
            exit 1
            ;;
    esac
done

if [[ -n "$DATA_DIR" ]]; then
    MAIN_ARGS=("$DATA_DIR")
else
    MAIN_ARGS=()
fi

if [[ -n "$ANONYMIZE_FLAG" ]]; then
    MAIN_ARGS+=("$ANONYMIZE_FLAG")
fi

if [ -d "$ROOT_DIR/DataVisualizer" ]; then
    cd "$ROOT_DIR/DataVisualizer"
    echo "Installing Python library dependencies..."
    pip3 install -r requirements.txt --quiet
    
    echo "Executing DataVisualizer plot generation..."
    PYTHONPATH=. python3 main.py "${MAIN_ARGS[@]}"
else
    echo "Error: DataVisualizer directory not found!"
    exit 1
fi
