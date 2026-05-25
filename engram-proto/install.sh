#!/bin/bash
# Installation script for engram-proto auto-start
# Run this once to install the system with auto-start

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLIST_FILE="$SCRIPT_DIR/com.engramproto.service.plist"
LAUNCH_DAEMON_PATH="$HOME/Library/LaunchAgents/com.engramproto.service.plist"

echo "Engram Proto Installation"
echo "========================="
echo ""

# Make main.py executable
chmod +x "$SCRIPT_DIR/main.py"

# Make all Python files executable
for file in "$SCRIPT_DIR"/*.py; do
    chmod +x "$file"
done

# Copy plist to LaunchAgents with path replacement
echo "Installing launch daemon..."
sed "s|INSTALL_PATH|$SCRIPT_DIR|g" "$PLIST_FILE" > "$LAUNCH_DAEMON_PATH"

# Load the launch daemon
echo "Loading launch daemon..."
launchctl load "$LAUNCH_DAEMON_PATH"

# Start the service
echo "Starting service..."
launchctl start com.engramproto.service

echo ""
echo "Installation complete!"
echo "Engram Proto is now running automatically in the background."
echo ""
echo "To check status:"
echo "  launchctl list | grep engramproto"
echo ""
echo "To view logs:"
echo "  tail -f /tmp/engramproto.log"
echo ""
echo "To stop the service:"
echo "  launchctl stop com.engramproto.service"
echo ""
echo "To uninstall:"
echo "  launchctl unload com.engramproto.service"
echo "  rm $LAUNCH_DAEMON_PATH"
