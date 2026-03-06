#!/usr/bin/env python3
"""
Comprehensive Test Setup for TinyPrint
Starts the Flask server and virtual printer GUI for testing.
"""

import subprocess
import sys
import time
import webbrowser
import threading

def start_server():
    """Start the Flask server in a subprocess."""
    print("Starting Flask server...")
    return subprocess.Popen([sys.executable, "-m", "src.app"], cwd=".")

def start_gui():
    """Start the virtual printer GUI in a subprocess."""
    print("Starting virtual printer GUI...")
    return subprocess.Popen([sys.executable, "virtual_printer_gui.py"], cwd=".")

def open_browser():
    """Open the web interface in the default browser."""
    time.sleep(2)  # Wait for server to start
    print("Opening web interface in browser...")
    webbrowser.open("http://localhost:5001")

def main():
    print("TinyPrint Test Setup")
    print("====================")
    print("This will start:")
    print("- Flask server on http://localhost:5001")
    print("- Virtual printer GUI")
    print("- Web browser with the interface")
    print("Press Ctrl+C to stop all.")

    # Start server
    server_proc = start_server()
    time.sleep(1)

    # Start GUI
    gui_proc = start_gui()
    time.sleep(1)

    # Open browser in a thread
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.start()

    try:
        # Wait for processes
        server_proc.wait()
        gui_proc.wait()
    except KeyboardInterrupt:
        print("\nStopping...")
        server_proc.terminate()
        gui_proc.terminate()
        server_proc.wait()
        gui_proc.wait()
        print("All stopped.")

if __name__ == "__main__":
    main()