#!/usr/bin/env bash
# Download Phi-3-mini or Gemma-2B GGUF model
# Usage: bash scripts/download_model.sh [phi3|gemma]

set -e
MODEL=${1:-phi3}
mkdir -p models

if [ "$MODEL" = "phi3" ]; then
    echo "Downloading Phi-3-mini-4k-instruct Q4..."
    huggingface-cli download \
        microsoft/Phi-3-mini-4k-instruct-gguf \
        Phi-3-mini-4k-instruct-q4.gguf \
        --local-dir ./models
    echo "MODEL_PATH=./models/Phi-3-mini-4k-instruct-q4.gguf" > .env
    echo "MODEL_NAME=Phi-3-mini-4k-instruct" >> .env

elif [ "$MODEL" = "gemma" ]; then
    echo "Downloading Gemma-2B-it Q4..."
    huggingface-cli download \
        google/gemma-2b-it-GGUF \
        gemma-2b-it.Q4_K_M.gguf \
        --local-dir ./models
    echo "MODEL_PATH=./models/gemma-2b-it.Q4_K_M.gguf" > .env
    echo "MODEL_NAME=Gemma-2B-it" >> .env

else
    echo "Unknown model: $MODEL. Use 'phi3' or 'gemma'."
    exit 1
fi

echo "Done! Model saved to ./models/"
