#!/usr/bin/env bash

# Каталог с PDF-файлами (по умолчанию — текущий)
DIR="${1:-.}"
if [[ ! -d "$DIR" ]]; then
    echo "error: folder '$DIR' is not found."
    exit 1
fi

# Создаём каталог для результатов
OUTDIR="$DIR/ocr"
mkdir -p "$OUTDIR"

count=0
success=0
failed=0

shopt -s nullglob nocaseglob

for input in "$DIR"/*.pdf; do
    [[ "$input" == *_ocr.pdf ]] && continue

    filename="${input##*/}"
    filename="${filename%.*}"
    output="$OUTDIR/${filename}_ocr.pdf"
    if [[ -f "$output" ]]; then
        echo "skip $filename: $output is already exist"
        continue
    fi

    count=$((count + 1))

    echo
    echo "processing: $input"
    echo "result:  $output"

    if ocrmypdf -l rus --deskew --rotate-pages --clean "$input" "$output"; then
        echo "success!"
        success=$((success + 1))
    else
        echo "error while processing: $input"
        failed=$((failed + 1))
    fi
done

echo
echo "========== Summary =========="
echo "Processed: $count"
echo "Success:    $success"
echo "Errors:     $failed"