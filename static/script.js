document.addEventListener('DOMContentLoaded', function() {
    const taskList = document.getElementById('task-list');
    const addForm = document.getElementById('add-task-form');
    const filterBtns = document.querySelectorAll('.filter-btn');
    const printAllBtn = document.getElementById('print-all');

    // Initialize Materialize
    M.FormSelect.init(document.querySelectorAll('select'));
    M.textareaAutoResize(document.querySelectorAll('textarea'));

    // Server-Sent Events for print notifications (replaces polling)
    let printEventSource;
    
    function connectPrintSSE() {
        printEventSource = new EventSource('/events?t=' + Date.now());
        
        printEventSource.addEventListener('print', function(event) {
            const data = JSON.parse(event.data);
            if (data.updated) {
                M.toast({html: `New print! (${data.count} in queue)`});
            } else if (data.cleared) {
                M.toast({html: 'Print queue cleared'});
            }
        });
        
        printEventSource.addEventListener('keep-alive', function() {
            // Connection still active
        });
        
        printEventSource.onerror = function(e) {
            if (e.readyState === EventSource.CLOSED) {
                console.log('Print SSE reconnecting...');
                setTimeout(connectPrintSSE, 3000);
            }
        };
    }
    
    connectPrintSSE();
    
    window.addEventListener('beforeunload', function() {
        if (printEventSource) printEventSource.close();
    });

    // Drag and drop
    new Sortable(taskList, {
        animation: 150,
        onEnd: function(evt) {}
    });

    // Add task
    addForm.addEventListener('submit', function(e) {
        e.preventDefault();
        const title = document.getElementById('task-title').value;
        const description = document.getElementById('task-description').value;
        const time = document.getElementById('task-time').value || 0;
        if (title.trim()) {
            fetch('/tasks', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({title: title, description: description, estimated_time: parseInt(time)})
            }).then(() => {
                document.getElementById('task-title').value = '';
                document.getElementById('task-description').value = '';
                document.getElementById('task-time').value = '0';
                M.textareaAutoResize(document.getElementById('task-description'));
                location.reload();
            });
        }
    });

    // Update status
    taskList.addEventListener('change', function(e) {
        if (e.target.classList.contains('status-select')) {
            const card = e.target.closest('.card');
            const id = card.dataset.id;
            const status = e.target.value;
            card.dataset.status = status;
            updateStatusBadge(card, status);
            fetch(`/tasks/${id}`, {
                method: 'PUT',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({status: status})
            });
        }
    });

    function updateStatusBadge(card, status) {
        const badge = card.querySelector('.status-badge');
        badge.textContent = status;
        badge.className = 'status-badge ' + status.replace(' ', '');
    }

    // Delete task
    taskList.addEventListener('click', function(e) {
        if (e.target.closest('.delete-btn')) {
            e.preventDefault();
            const card = e.target.closest('.card');
            const id = card.dataset.id;
            if (confirm('Delete this task?')) {
                fetch(`/tasks/${id}`, {method: 'DELETE'}).then(() => card.remove());
            }
        }
    });

    // Print single
    taskList.addEventListener('click', function(e) {
        if (e.target.closest('.print-btn')) {
            e.preventDefault();
            const card = e.target.closest('.card');
            const id = card.dataset.id;
            fetch(`/print/${id}`);
            M.toast({html: 'Print sent!'});
        }
    });

    // Print all
    printAllBtn.addEventListener('click', function(e) {
        e.preventDefault();
        fetch('/print/all');
        M.toast({html: 'Printing all tasks...'});
    });

    // Filters
    filterBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            filterBtns.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            const status = this.dataset.status;
            const items = taskList.querySelectorAll('.card');
            items.forEach(item => {
                if (status === 'all' || item.dataset.status === status) {
                    item.style.display = '';
                } else {
                    item.style.display = 'none';
                }
            });
        });
    });
});