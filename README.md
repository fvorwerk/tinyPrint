# TinyPrint: To-Do List Server with Thermal Printer

TinyPrint is a lightweight web-based to-do list application designed specifically for the Raspberry Pi Zero W. It allows users to create, manage, and track tasks with timestamps, status updates, and estimated completion times. The app integrates with a 58mm thermal printer (e.g., Zenjiang model) to print task details or lists directly, making it ideal for personal productivity or small team workflows in resource-constrained environments.

## Project Overview

This project consists of a Python Flask web server running on a Raspberry Pi Zero W, hosting a simple SQLite database and a responsive web interface. The server connects to a USB thermal printer for on-demand printing. It's optimized for low RAM (512MB) and CPU usage, with no heavy dependencies, ensuring smooth operation on the Pi Zero W's ARMv6 architecture.

### Key Components
- **Backend**: Flask web framework with RESTful API
- **Database**: SQLite for task storage (file-based, no server required)
- **Frontend**: HTML/CSS/JS with Bootstrap for mobile-friendly UI
- **Printer Integration**: python-escpos library for ESC/POS compatible printers
- **Deployment**: Runs on Raspberry Pi OS Lite (headless)

## Features

## Features

- **Task Management**:
  - Add tasks with title, estimated time, and automatic timestamp
  - Update task status: "to do", "working", "finished"
  - Delete tasks
  - View all tasks sorted by creation date
  - Color-coded status badges

- **Mobile-Friendly UI**:
  - Responsive design optimized for phones and tablets
  - Card-based layout with touch-friendly buttons
  - Inline status selection (no dropdown issues on mobile)
  - Icon buttons for print and delete actions
  - Auto-hiding toast notifications

- **Web Interface**:
  - Material Design using Materialize CSS
  - Drag-and-drop task reordering
  - Filter tasks by status (All, To Do, Working, Finished)
  - AJAX-powered updates without page reloads

- **Printing**:
  - Print individual tasks or entire list
  - Formatted output for 58mm thermal paper
  - Three print modes: virtual, USB, CUPS

- **Resource Optimization**:
  - Smart polling system (checks for changes every 5 sec, only fetches full data if changed)
  - Minimal memory footprint
  - No caching overhead
  - Efficient for 512MB RAM devices

## How It Works

1. **Server Startup**: The Flask app initializes the SQLite database and starts a web server on port 5000 (or 80 for production).
2. **Web Access**: Users connect via local network (e.g., http://raspberrypi.local) to the web interface.
3. **Task Operations**: Frontend sends AJAX requests to API endpoints for CRUD operations.
4. **Printing**: On print requests, the app formats data and sends ESC/POS commands to the USB printer.
5. **Data Persistence**: All tasks are stored in a local `tasks.db` SQLite file.

## Requirements

- **Hardware**:
  - Raspberry Pi Zero W (32-bit ARMv6, 512MB RAM)
  - 58mm thermal printer (USB interface, ESC/POS compatible, e.g., Zenjiang)
  - MicroSD card (8GB+), power supply (2A recommended)

- **Software**:
  - Raspberry Pi OS Lite (32-bit, headless)
  - Python 3.7+
  - Dependencies: Flask, python-escpos

- **Network**: WiFi-enabled for local access (no internet required)

## Installation

### Development Setup (on Linux/Mac/Windows)
1. Clone the repository:
   ```
   git clone <repository-url> tinyPrint
   cd tinyPrint
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Run the app:
   ```
   python -m src.app
   ```

4. Open http://localhost:5000 in your browser.

### Raspberry Pi Zero W Setup
1. **Flash Raspberry Pi OS Lite (32-bit)**:
   - Use Raspberry Pi Imager.
   - Enable SSH and WiFi in advanced options.

2. **Initial Setup**:
   - Boot the Pi, connect via SSH: `ssh pi@raspberrypi.local`
   - Update system: `sudo apt update && sudo apt upgrade`
   - Install Python and pip: `sudo apt install python3 python3-pip`

3. **Deploy the App**:
   - Clone repo: `git clone <repo> tinyPrint`
   - Install deps: `pip3 install -r requirements.txt`
   - Connect printer via USB.

4. **Run the App**:
   - For testing: `python3 -m src.app`
   - For production: Use Gunicorn: `pip install gunicorn`, then `gunicorn -w 1 -b 0.0.0.0:80 src.app:app`
   - Access at http://raspberrypi.local

5. **Auto-start (Optional)**:
   - Create a systemd service for auto-launch on boot.

## Usage

### Web Interface
- **Home Page**: Lists all tasks with add form at top.
- **Add Task**: Enter title and optional estimated time, click "Add".
- **Edit Status**: Use dropdown to change status.
- **Delete**: Click "Delete" button.
- **Reorder**: Drag tasks to reorder (visual only, no DB persistence yet).
- **Filter**: Click filter buttons to show specific statuses.
- **Print**: Click "Print" on a task or "Print All" for the list.

### API Endpoints
- `GET /`: Render web interface
- `GET /tasks`: Get all tasks (JSON)
- `POST /tasks`: Add new task (JSON body: {title, status, estimated_time})
- `PUT /tasks/<id>`: Update task (JSON body: fields to update)
- `DELETE /tasks/<id>`: Delete task
- `GET /print/<id>`: Print single task
- `GET /print/all`: Print all tasks

### Printer Configuration
- Update `src/printer.py` with your printer's USB VID/PID (e.g., `Usb(0x04b8, 0x0202)`).
- Test printing: Ensure printer is powered and connected before running print commands.

## Configuration

- **Database**: Auto-created as `tasks.db` in the app root.
- **Port**: Default 5000; change in `src/app.py` for production.
- **Printer**: Edit VID/PID in `src/printer.py`. For serial printers, modify to use Serial class.
- **Security**: No auth by default; add Flask-Login if needed for multi-user.

## Troubleshooting

- **Import Errors**: Ensure `pip install -r requirements.txt` and `__init__.py` exists in `src/`.
- **Printer Not Working**: Check USB connection, power, and VID/PID. Run `lsusb` on Pi to find IDs.
- **High RAM Usage**: Monitor with `htop`; avoid large task lists.
- **Network Issues**: Ensure WiFi is configured; use `hostname -I` to check IP.
- **App Won't Start**: Check Python version (3.7+); run `python -m src.app` from project root.

## Development

- Run tests: `python -m unittest tests.test_models`
- Comprehensive test setup: `python test_setup.py` (starts server, GUI, and opens browser)
- Add features: Edit `src/app.py` for backend, `templates/index.html` for UI.
- Optimize: Profile with `cProfile` for performance.

### Virtual Printer Testing
For testing without hardware, set `VIRTUAL_PRINTER = True` and `PRINT_MODE = 'virtual'` in `src/app.py`. Prints are rendered as images and text.

- Run `python virtual_printer_gui.py` to view prints in console.
- Access virtual prints at http://localhost:5001/virtual_prints (image) or /virtual_prints_text (text).
- Live preview at http://localhost:5001/preview (opens in new tab).
- Clear prints: http://localhost:5001/clear_virtual

### Print Modes
- `virtual`: For testing, renders to memory.
- `usb`: Direct USB with ESC/POS (set VID/PID in printer.py).
- `cups`: Uses CUPS system (requires CUPS setup and pycups).

## API Endpoints

### Tasks
- `GET /tasks`: Get all tasks (JSON)
- `POST /tasks`: Add new task
- `PUT /tasks/<id>`: Update task
- `DELETE /tasks/<id>`: Delete task

### Printing
- `GET /print/<id>`: Print single task
- `GET /print/all`: Print all tasks
- `GET /virtual_prints_text`: Get text of last virtual print
- `GET /print_status`: **Smart polling** - Returns hash of current print state (changes only if new print)

### UI
- `GET /`: Main to-do interface
- `GET /preview`: Live thermal print preview tab

## Resource Optimization

The app is optimized for Raspberry Pi Zero W's limited resources:

**Smart Polling System**: Instead of polling `/virtual_prints_text` every 2 seconds (wasteful), the UI now:
1. Calls `/print_status` every 5 seconds (lightweight JSON with just hash and count)
2. Only fetches `/virtual_prints_text` when hash changes
3. Reduces API calls by ~80% compared to continuous polling

**Memory Efficient**:
- SQLite for filename-based storage (no server process)
- Lazy imports for heavy libraries (escpos only loaded when needed)
- In-memory virtual prints storage with automatic cleanup
- No request caching or sessions (stateless design)

## Contributing

Fork the repo, make changes, submit a PR. Focus on keeping it lightweight.

## License

MIT License - Free to use and modify.