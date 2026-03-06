from flask import Flask, render_template, request, jsonify, send_file, Response
from src.models import Task
from src.printer import print_task, print_all_tasks, get_virtual_texts, clear_virtual_prints
import io
import time
import hashlib
import json

app = Flask(__name__, template_folder='../templates', static_folder='../static')

# Set to True for virtual printer testing
VIRTUAL_PRINTER = True
PRINT_MODE = 'virtual'  # 'virtual', 'usb', 'cups'

# Track last sent print state (for SSE efficiency)
last_print_hash = None

@app.route('/')
def index():
    tasks = Task.get_all()
    return render_template('index.html', tasks=tasks)

@app.route('/tasks', methods=['GET'])
def get_tasks():
    tasks = Task.get_all()
    return jsonify([{
        'id': t.id,
        'title': t.title,
        'description': t.description,
        'status': t.status,
        'estimated_time': t.estimated_time,
        'created_at': str(t.created_at)
    } for t in tasks])

@app.route('/tasks', methods=['POST'])
def add_task():
    data = request.json
    task = Task(title=data['title'], description=data.get('description', ''), status=data.get('status', 'to do'), estimated_time=data.get('estimated_time', 0))
    task.save()
    return jsonify({'id': task.id}), 201

@app.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.json
    task = Task.get_by_id(task_id)
    if task:
        task.title = data.get('title', task.title)
        task.description = data.get('description', task.description)
        task.status = data.get('status', task.status)
        task.estimated_time = data.get('estimated_time', task.estimated_time)
        task.save()
        return jsonify({'success': True})
    return jsonify({'error': 'Task not found'}), 404

@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    Task.delete(task_id)
    return jsonify({'success': True})

@app.route('/print/<int:task_id>')
def print_single(task_id):
    task = Task.get_by_id(task_id)
    if task:
        print_task(task, mode=PRINT_MODE)
        return jsonify({'success': True})
    return jsonify({'error': 'Task not found'}), 404

@app.route('/print/all')
def print_all():
    tasks = Task.get_all()
    print_all_tasks(tasks, mode=PRINT_MODE)
    return jsonify({'success': True})

@app.route('/virtual_prints_text')
def virtual_prints_text():
    texts = get_virtual_texts()
    if texts:
        return "<pre>" + texts[-1] + "</pre>"
    return "No virtual prints"

@app.route('/events')
def events():
    """Server-Sent Events endpoint - replaces client-side polling"""
    def generate():
        global last_print_hash
        consecutive_empty = 0
        
        # Send initial connection confirmation
        yield 'event: connect\ndata: {"status": "connected"}\n\n'
        
        while True:
            try:
                texts = get_virtual_texts()
                if texts:
                    current_hash = hashlib.md5(texts[-1].encode()).hexdigest()
                    # Send event if hash changed
                    if current_hash != last_print_hash:
                        last_print_hash = current_hash
                        data = json.dumps({"updated": True, "count": len(texts)})
                        yield f'event: print\ndata: {data}\n\n'
                        consecutive_empty = 0
                    else:
                        consecutive_empty += 1
                else:
                    # No prints yet
                    if last_print_hash is not None:
                        last_print_hash = None
                        data = json.dumps({"cleared": True})
                        yield f'event: print\ndata: {data}\n\n'
                    consecutive_empty += 1
                
                # Send keep-alive heartbeat every 30 seconds
                if consecutive_empty >= 6:  # 6 * 5sec = 30sec
                    yield 'event: keep-alive\ndata: {"time": null}\n\n'
                    consecutive_empty = 0
                
                # Server-side check (lightweight)
                time.sleep(5)
            except GeneratorExit:
                break
            except Exception as e:
                # Log error but keep connection alive
                data = json.dumps({"error": str(e)})
                yield f'event: error\ndata: {data}\n\n'
                time.sleep(5)
    
    return Response(generate(), mimetype='text/event-stream', headers={
        'Cache-Control': 'no-cache',
        'X-Accel-Buffering': 'no',
        'Connection': 'keep-alive',
        'Content-Type': 'text/event-stream; charset=utf-8'
    })

@app.route('/preview')
def preview():
    return render_template('preview.html')

if __name__ == '__main__':
    Task.init_db()
    app.run(host='0.0.0.0', port=5001, debug=True)