#!/bin/sh
for exe in python3 python; do
    if "$exe" -c 'import sys; sys.exit(sys.version_info < (3,10))' 2>/dev/null; then
        exec "$exe" "$(dirname "$0")/doctor.py" "$@"
    fi
done
echo 'MISSING Python 3.10+ (runs the helpers). Install it and rerun.'
cat "$(dirname "$0")/python-fix.md"
exit 2
