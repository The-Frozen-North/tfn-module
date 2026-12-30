#!/bin/bash
# Opens the control panel. Everything it does is in tools/control_panel.
cd "$(dirname "$0")" || exit 1

# The Tk that comes with Apple's own Python draws broken windows, so 8.6 is needed.
CHECK='import sys, tkinter; sys.exit(sys.version_info < (3, 9) or tkinter.TkVersion < 8.6)'

for python in python3 /Library/Frameworks/Python.framework/Versions/Current/bin/python3 \
              /opt/homebrew/bin/python3 /usr/local/bin/python3; do
    if "$python" -c "$CHECK" >/dev/null 2>&1; then
        nohup "$python" tools/control_panel >/dev/null 2>&1 &
        exit 0
    fi
done

echo "The control panel needs Python 3.9 or newer with its window toolkit, and it isn't on this Mac."
echo
echo "Get it from https://www.python.org/downloads/ and then open this file again."
echo
read -r -p "Press Return to close."
exit 1
