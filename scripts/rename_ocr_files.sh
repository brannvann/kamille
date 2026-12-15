#!/usr/bin/env bash

# Каталог с PDF-файлами (по умолчанию — текущий)
dir="${1:-.}"
if [[ ! -d "$dir" ]]; then
    echo "error: folder '$dir' is not found."
    exit 1
fi

# Рекурсивно ищем файлы *_ocr.pdf
find "$dir" -type f -name '*_ocr.pdf' -print0 |
while IFS= read -r -d '' file; do
    new_file="${file%_ocr.pdf}.pdf"

    if [[ -e "$new_file" ]]; then
        echo "Skipping: '$new_file' already exists"
        continue
    fi

    mv -- "$file" "$new_file"
    echo "Renamed: '$file' -> '$new_file'"
done

