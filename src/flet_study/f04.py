import flet as ft
import flet.canvas as cv

class State:
    start_x: float = 0
    start_y: float = 0
    current_rect: cv.Rect | None = None

state = State()

def main(page: ft.Page):
    page.title = "Flet Rectangle Drawing"

    # Gradiente de fundo
    background = cv.Fill(
        ft.Paint(
            gradient=ft.PaintLinearGradient(
                (0, 0),
                (600, 600),
                colors=[ft.Colors.CYAN_50, ft.Colors.GREY],
            )
        )
    )

    def pan_start(e: ft.DragStartEvent):
        state.start_x = e.local_x
        state.start_y = e.local_y

        # cria retângulo inicial (0 tamanho)
        rect = cv.Rect(
            state.start_x,
            state.start_y,
            0,
            0,
            paint=ft.Paint(stroke_width=2, style=ft.PaintingStyle.STROKE),
        )
        state.current_rect = rect
        cp.shapes.append(rect)
        cp.update()

    def pan_update(e: ft.DragUpdateEvent):
        if state.current_rect is None:
            return

        # calcula dimensões conforme o mouse arrasta
        x = min(state.start_x, e.local_x)
        y = min(state.start_y, e.local_y)
        w = abs(e.local_x - state.start_x)
        h = abs(e.local_y - state.start_y)

        # atualiza o retângulo atual
        state.current_rect.x = x
        state.current_rect.y = y
        state.current_rect.width = w
        state.current_rect.height = h

        cp.update()

    cp = cv.Canvas(
        [background],
        content=ft.GestureDetector(
            on_pan_start=pan_start,
            on_pan_update=pan_update,
            drag_interval=10,
        ),
        expand=True,
    )

    page.add(
        ft.Container(
            cp,
            border_radius=5,
            width=float("inf"),
            expand=True,
        )
    )

ft.app(main)
