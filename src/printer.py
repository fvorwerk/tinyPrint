# from escpos.printer import Usb
# from escpos.image import ImagePrinter
import io
from PIL import Image, ImageDraw, ImageFont
import os

# Global variable to store virtual prints
virtual_prints = []
virtual_texts = []

def print_task(task, mode='virtual'):
    if mode == 'virtual':
        _print_task_virtual(task)
    elif mode == 'usb':
        _print_task_usb(task)
    elif mode == 'cups':
        _print_task_cups(task)

def print_all_tasks(tasks, mode='virtual'):
    if mode == 'virtual':
        _print_all_tasks_virtual(tasks)
    elif mode == 'usb':
        _print_all_tasks_usb(tasks)
    elif mode == 'cups':
        _print_all_tasks_cups(tasks)

def _print_task_usb(task):
    from escpos.printer import Usb
    try:
        p = Usb(0x04b8, 0x0202)  # Replace with actual VID/PID for Zenjiang 58mm
        p.text(f"Task: {task.title}\n")
        p.text(f"Status: {task.status}\n")
        p.text(f"Estimated: {task.estimated_time} min\n")
        p.text(f"Created: {task.created_at}\n")
        p.cut()
        p.close()
    except Exception as e:
        print(f"Print error: {e}")

def _print_task_cups(task):
    import cups
    conn = cups.Connection()
    printers = conn.getPrinters()
    if not printers:
        print("No CUPS printers found")
        return
    printer_name = list(printers.keys())[0]  # Use first printer
    text = f"Task: {task.title}\nStatus: {task.status}\nEstimated: {task.estimated_time} min\nCreated: {task.created_at}\n"
    conn.printFile(printer_name, text.encode('utf-8'), "Task Print", {})

def _print_all_tasks_cups(tasks):
    import cups
    conn = cups.Connection()
    printers = conn.getPrinters()
    if not printers:
        print("No CUPS printers found")
        return
    printer_name = list(printers.keys())[0]
    text = "To-Do List\n\n"
    for task in tasks:
        text += f"- {task.title} ({task.status})\n"
    conn.printFile(printer_name, text.encode('utf-8'), "All Tasks Print", {})

def _print_task_virtual(task):
    text = f"Task: {task.title}\n"
    if task.description:
        text += f"Description: {task.description}\n"
    text += f"Status: {task.status}\nEstimated: {task.estimated_time} min\nCreated: {task.created_at}\n"
    _add_virtual_print(text)

def _print_all_tasks_virtual(tasks):
    text = "To-Do List\n\n"
    for task in tasks:
        text += f"- {task.title} ({task.status})\n"
    _add_virtual_print(text)

def _add_virtual_print(text):
    # Create a simple image with text
    img = Image.new('1', (384, 600), 1)  # 58mm width ~384px at 203dpi
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 20)
    except:
        font = ImageFont.load_default()
    draw.text((10, 10), text, font=font, fill=0)
    virtual_prints.append(img)
    virtual_texts.append(text)

def get_virtual_prints():
    return virtual_prints

def get_virtual_texts():
    return virtual_texts

def clear_virtual_prints():
    global virtual_prints, virtual_texts
    virtual_prints = []
    virtual_texts = []