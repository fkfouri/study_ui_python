from nicegui import ui

js_canvas = """
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
let start = null;
let drawing = false;

canvas.addEventListener('mousedown', e => {
    start = {x: e.offsetX, y: e.offsetY};
    drawing = true;
});

canvas.addEventListener('mousemove', e => {
    if (!drawing) return;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.strokeRect(start.x, start.y, e.offsetX - start.x, e.offsetY - start.y);
});

canvas.addEventListener('mouseup', e => {
    drawing = false;
});
"""

with ui.card():
    ui.html('<canvas id="c" width="500" height="400" style="border:1px solid black"></canvas>')
    ui.run_javascript(js_canvas)

ui.run()
