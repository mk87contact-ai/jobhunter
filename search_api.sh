#!/bin/bash
TARGET_FILE="$1"

if [ -f "$TARGET_FILE" ]; then
    echo "Szukanie klucza API w pliku: $TARGET_FILE"
    # Użycie grep do wyfiltrowania linii zawierających 'api' lub 'key'
    grep -iE "api[_-]?key" "$TARGET_FILE"
else
    echo "Brak danych: Plik $TARGET_FILE nie istnieje."
fi
