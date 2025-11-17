import flet as ft

rectangles = []

def main(page: ft.Page):
    global rectangles
    page.title = "Editor Vetorial Simples - Retângulos"
    page.colors = ft.Colors.GREY_100
    page.padding = 20

    # Container principal onde vamos desenhar
    drawing_area = ft.Stack(
        width=page.width - 40 if page.width else 1000,
        height=600,
        bgcolors=ft.Colors.WHITE,
        clip_behavior=ft.ClipBehavior.NONE,
    )

    # Lista de retângulos (cada um é um dicionário com controles)
    # rectangles = []
    selected_rect = None  # Retângulo atualmente selecionado

    # --- Funções de utilidade ---
    def deselect_all(e=None):
        nonlocal selected_rect
        if selected_rect:
            # Remove os handles de redimensionamento
            for handle in selected_rect["handles"]:
                drawing_area.controls.remove(handle)
            selected_rect["border"].border = None
            selected_rect = None
            page.update()

    def select_rectangle(rect_data):
        nonlocal selected_rect
        deselect_all()
        selected_rect = rect_data

        # Cria borda de seleção
        selected_rect["border"] = ft.Container(
            border=ft.border.all(2, ft.Colors.BLUE),
            border_radius=rect_data["container"].border_radius,
        )
        # Insere a borda logo abaixo do container do retângulo (para ficar por cima)
        idx = drawing_area.controls.index(rect_data["container"])
        drawing_area.controls.insert(idx + 1, selected_rect["border"])

        # Cria os 8 handles de redimensionamento
        handles = []
        positions = [
            ("top_left", -5, -5),
            ("top_center", rect_data["container"].width / 2 - 5, -5),
            ("top_right", rect_data["container"].width - 5, -5),
            ("middle_left", -5, rect_data["container"].height / 2 - 5),
            ("middle_right", rect_data["container"].width - 5, rect_data["container"].height / 2 - 5),
            ("bottom_left", -5, rect_data["container"].height - 5),
            ("bottom_center", rect_data["container"].width / 2 - 5, rect_data["container"].height - 5),
            ("bottom_right", rect_data["container"].width - 5, rect_data["container"].height - 5),
        ]

        for pos_name, x, y in positions:
            handle = ft.GestureDetector(
                content=ft.Container(width=10, height=10, bgcolor=ft.Colors.BLUE_600),
                left=rect_data["container"].left + x,
                top=rect_data["container"].top + y,
                mouse_cursor=ft.MouseCursor.RESIZE_UP_LEFT_DOWN_RIGHT
                if "left" in pos_name or "right" in pos_name else ft.MouseCursor.RESIZE_UP_DOWN,
                on_pan_update=lambda e, r=rect_data, p=pos_name: resize_handler(e, r, p),
            )
            handles.append(handle)
            drawing_area.controls.append(handle)

        selected_rect["handles"] = handles
        selected_rect["border"].width = rect_data["container"].width
        selected_rect["border"].height = rect_data["container"].height
        selected_rect["border"].left = rect_data["container"].left
        selected_rect["border"].top = rect_data["container"].top
        page.update()

    # --- Redimensionamento ---
    def resize_handler(e: ft.DragUpdateEvent, rect_data, position):
        if not selected_rect:
            return

        c = rect_data["container"]
        dx = e.delta_x
        dy = e.delta_y

        new_left = c.left
        new_top = c.top
        new_width = c.width
        new_height = c.height

        if "left" in position:
            new_left += dx
            new_width -= dx
        if "right" in position:
            new_width += dx
        if "top" in position:
            new_top += dy
            new_height -= dy
        if "bottom" in position:
            new_height += dy

        # Evita largura/altura negativas
        if new_width < 20 or new_height < 20:
            return

        c.left = new_left
        c.top = new_top
        c.width = new_width
        c.height = new_height
        c.update()

        # Atualiza borda de seleção
        selected_rect["border"].left = new_left
        selected_rect["border"].top = new_top
        selected_rect["border"].width = new_width
        selected_rect["border"].height = new_height
        selected_rect["border"].update()

        # Atualiza posição dos handles
        for handle, pos_name in zip(selected_rect["handles"], [
            "top_left", "top_center", "top_right",
            "middle_left", "middle_right",
            "bottom_left", "bottom_center", "bottom_right"
        ]):
            x = y = 0
            if "left" in pos_name: x = -5
            elif "center" in pos_name: x = new_width / 2 - 5
            elif "right" in pos_name: x = new_width - 5

            if "top" in pos_name: y = -5
            elif "middle" in pos_name: y = new_height / 2 - 5
            elif "bottom" in pos_name: y = new_height - 5

            handle.left = new_left + x
            handle.top = new_top + y
            handle.update()

    # --- Desenhar novo retângulo ---
    is_drawing = False
    start_x = start_y = 0

    def on_pan_start(e: ft.DragStartEvent):
        nonlocal is_drawing, start_x, start_y
        deselect_all()
        is_drawing = True
        start_x = e.local_x
        start_y = e.local_y

    def on_pan_update(e: ft.DragUpdateEvent):
        nonlocal is_drawing
        if not is_drawing:
            return

        left = min(start_x, e.local_x)
        top = min(start_y, e.local_y)
        width = abs(e.local_x - start_x)
        height = abs(e.local_y - start_y)

        if width < 10 or height < 10:
            return

        # Cria o retângulo
        rect = ft.Container(
            left=left,
            top=top,
            width=width,
            height=height,
            bgcolor=ft.Colors.with_opacity(0.6, ft.Colors.BLUE_400),
            border_radius=8,
        )

        # Gesture para mover e selecionar
        gesture = ft.GestureDetector(
            content=rect,
            on_tap=lambda _: select_rectangle(rect_data),
            on_pan_update=lambda ev, r=rect_data: move_handler(ev, r),
        )

        rect_data = {
            "container": rect,
            "gesture": gesture,
            "handles": [],
            "border": None,
        }

        # Remove retângulo temporário anterior se existir
        if hasattr(page, "temp_rect"):
            if page.temp_rect in drawing_area.controls:
                drawing_area.controls.remove(page.temp_rect)

        drawing_area.controls.append(gesture)
        page.temp_rect = gesture
        page.update()

    def on_pan_end(e: ft.DragEndEvent):
        nonlocal is_drawing
        if is_drawing and hasattr(page, "temp_rect"):
            # Remove referência temporária
            temp = page.temp_rect
            del page.temp_rect
            rectangles.append(temp.user_data if hasattr(temp, "user_data") else None)
            is_drawing = False

        print(  rectangles )

    # --- Mover retângulo selecionado ---
    def move_handler(e: ft.DragUpdateEvent, rect_data):
        if selected_rect != rect_data:
            return
        c = rect_data["container"]
        c.left += e.delta_x
        c.top += e.delta_y
        c.update()

        # Move borda
        selected_rect["border"].left = c.left
        selected_rect["border"].top = c.top
        selected_rect["border"].update()

        # Move handles
        for handle in selected_rect["handles"]:
            handle.left += e.delta_x
            handle.top += e.delta_y
            handle.update()

    # Área de desenho com gestos
    drawing_gesture = ft.GestureDetector(
        content=drawing_area,
        on_pan_start=on_pan_start,
        on_pan_update=on_pan_update,
        on_pan_end=on_pan_end,
        on_tap=deselect_all,  # clique fora deseleciona
    )

    page.add(
        ft.Column([
            ft.Text("Clique e arraste para criar retângulos • Clique em um retângulo para selecionar • Use os quadradinhos azuis para redimensionar",
                    size=16, weight=ft.FontWeight.BOLD),
            drawing_gesture,
        ], spacing=10)
    )

    page.update()

# Executa o app
ft.app(target=main)