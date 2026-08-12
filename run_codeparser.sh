#!/bin/bash

# Exit immediately if any command fails
set -e

# Store absolute workspace root path
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

REPO_DIR=""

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

if [ -d "$ROOT_DIR/CodeParser" ]; then
    cd "$ROOT_DIR/CodeParser"
    echo "Compiling Java codebase..."
    mvn clean compile
    
    echo "Running CodeParser AST generation..."
    mvn exec:java -Dexec.mainClass="codeparser.Main" "${CODEPARSER_ARGS[@]}"
else
    echo "Error: CodeParser directory not found!"
    exit 1
fi
