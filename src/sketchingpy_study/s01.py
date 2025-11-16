from sketchingpy.sketch2dapp import Sketch2D
from sketchingpy import Rectangle

start = None
current_rect = None
rectangles = []

def on_mouse_down(pos):
    global start, current_rect
    start = pos
    current_rect = Rectangle(start[0], start[1], 1, 1)

def on_mouse_move(pos):
    global current_rect
    if current_rect:
        current_rect.width = pos[0] - start[0]
        current_rect.height = pos[1] - start[1]

def on_mouse_up(pos):
    global current_rect
    rectangles.append(current_rect.copy())
    current_rect = None

def draw(sk: Sketch2D):
    for r in rectangles:
        sk.draw_rect(r, color="blue", width=2)

    if current_rect:
        sk.draw_rect(current_rect, color="red", width=2)

sk = Sketch2D(
    width=600,
    height=400,
    on_mouse_down=on_mouse_down,
    on_mouse_move=on_mouse_move,
    on_mouse_up=on_mouse_up,
    draw=draw,
)

sk.run()
