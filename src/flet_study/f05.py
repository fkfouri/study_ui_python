import flet as ft
import flet.canvas as cv


class RectWrapper:
    """Wrapper para armazenar o retângulo e seus handles."""
    def __init__(self, rect: cv.Rect):
        self.rect = rect
        self.handles = []


class State:
    mode = "idle"      # "drawing", "moving_handle", "idle"
    start_x = 0
    start_y = 0
    selected_rect: RectWrapper | None = None
    active_handle_index = None


state = State()


HANDLE_SIZE = 10  # pixels


def create_handles(rect: cv.Rect):
    """Cria 4 handles (cantos)."""
    x, y, w, h = rect.x, rect.y, rect.width, rect.height
    return [
        cv.Rect(x - HANDLE_SIZE / 2, y - HANDLE_SIZE / 2, HANDLE_SIZE, HANDLE_SIZE),
        cv.Rect(x + w - HANDLE_SIZE / 2, y - HANDLE_SIZE / 2, HANDLE_SIZE, HANDLE_SIZE),
        cv.Rect(x - HANDLE_SIZE / 2, y + h - HANDLE_SIZE / 2, HANDLE_SIZE, HANDLE_SIZE),
        cv.Rect(
            x + w - HANDLE_SIZE / 2,
            y + h - HANDLE_SIZE / 2,
            HANDLE_SIZE,
            HANDLE_SIZE,
        ),
    ]


def update_handles(wrapper: RectWrapper):
    """Atualiza a posição das alças ao mover ou redimensionar."""
    rect = wrapper.rect
    handles = wrapper.handles

    if not handles:
        return

    x, y, w, h = rect.x, rect.y, rect.width, rect.height

    handles[0].x, handles[0].y = x - HANDLE_SIZE / 2, y - HANDLE_SIZE / 2
    handles[1].x, handles[1].y = x + w - HANDLE_SIZE / 2, y - HANDLE_SIZE / 2
    handles[2].x, handles[2].y = x - HANDLE_SIZE / 2, y + h - HANDLE_SIZE / 2
    handles[3].x, handles[3].y = x + w - HANDLE_SIZE / 2, y + h - HANDLE_SIZE / 2


def hit_test_rect(rect: cv.Rect, x, y):
    """Verifica se o ponto (x,y) está dentro do retângulo."""
    return rect.x <= x <= rect.x + rect.width and rect.y <= y <= rect.y + rect.height


def hit_test_handle(handles, x, y):
    """Retorna o índice do handle clicado, se existir."""
    for i, h in enumerate(handles):
        if hit_test_rect(h, x, y):
            return i
    return None


def main(page: ft.Page):
    page.title = "Editor de Retângulos"

    shapes: list[cv.Shape] = []

    rects: list[RectWrapper] = []

    # Fundo
    shapes.append(
        cv.Fill(
            ft.Paint(
                gradient=ft.PaintLinearGradient(
                    (0, 0), (600, 600), colors=[ft.Colors.CYAN_50, ft.Colors.GREY]
                )
            )
        )
    )

    def pan_start(e: ft.DragStartEvent):
        x, y = e.local_x, e.local_y
        state.start_x = x
        state.start_y = y

        # 1. Primeiro: verificar se clicou num handle de retângulo selecionado
        if (
            state.selected_rect
            and (h_index := hit_test_handle(state.selected_rect.handles, x, y)) is not None
        ):
            state.mode = "moving_handle"
            state.active_handle_index = h_index
            return

        # 2. Segundo: verificar se clicou dentro de um retângulo (seleção)
        for wrapper in reversed(rects):  # último primeiro (z-index)
            if hit_test_rect(wrapper.rect, x, y):
                state.selected_rect = wrapper
                state.mode = "idle"
                update_handles(wrapper)
                cp.update()
                return

        # 3. Caso contrário: criar novo retângulo
        state.mode = "drawing"
        new_rect = cv.Rect(x, y, 0, 0, paint=ft.Paint(stroke_width=2, style=ft.PaintingStyle.STROKE))
        wrapper = RectWrapper(new_rect)
        shapes.append(new_rect)
        rects.append(wrapper)
        state.selected_rect = wrapper

    def pan_update(e: ft.DragUpdateEvent):
        x, y = e.local_x, e.local_y

        # Desenhando novo retângulo
        if state.mode == "drawing":
            rect = state.selected_rect.rect
            rect.x = min(state.start_x, x)
            rect.y = min(state.start_y, y)
            rect.width = abs(x - state.start_x)
            rect.height = abs(y - state.start_y)
            update_handles(state.selected_rect)
            cp.update()
            return

        # Redimensionando via handle
        if state.mode == "moving_handle":
            wrapper = state.selected_rect
            rect = wrapper.rect
            h = state.active_handle_index

            if h == 0:  # canto superior esquerdo
                rect.width += rect.x - x
                rect.height += rect.y - y
                rect.x = x
                rect.y = y
            elif h == 1:  # superior direito
                rect.width = x - rect.x
                rect.height += rect.y - y
                rect.y = y
            elif h == 2:  # inferior esquerdo
                rect.width += rect.x - x
                rect.x = x
                rect.height = y - rect.y
            elif h == 3:  # inferior direito
                rect.width = x - rect.x
                rect.height = y - rect.y

            update_handles(wrapper)
            cp.update()

    def tap(e: ft.TapEvent):
        """Clique simples limpa seleção se clicar fora."""
        x, y = e.local_x, e.local_y

        # Se clicou fora de qualquer retângulo → desmarca
        for wrapper in rects:
            if hit_test_rect(wrapper.rect, x, y):
                return

        state.selected_rect = None
        cp.update()

    cp = cv.Canvas(
        shapes,
        content=ft.GestureDetector(
            on_pan_start=pan_start,
            on_pan_update=pan_update,
            on_tap=tap,
            drag_interval=10,
        ),
        expand=True,
    )

    page.add(cp)


ft.app(main)
