# https://ezdxf.mozman.at/docs/tutorials/image_export.html#svg-export
import ezdxf

from ezdxf.addons.drawing import Frontend, RenderContext, svg, layout

doc = ezdxf.readfile("planta_arquitetura.dxf")   # ou o seu doc que você acabou de criar

def export(doc):
    msp = doc.modelspace()
    # 1. create the render context
    context = RenderContext(doc)
    # 2. create the backend
    backend = svg.SVGBackend()
    # 3. create the frontend
    frontend = Frontend(context, backend)
    # 4. draw the modelspace
    frontend.draw_layout(msp)
    # 5. create an A4 page layout, not required for all backends
    page = layout.Page(210, 297, layout.Units.mm, margins=layout.Margins.all(20))
    # 6. get the SVG rendering as string - this step is backend dependent
    svg_string = backend.get_string(page)
    with open("output.svg", "wt", encoding="utf8") as fp:
        fp.write(svg_string)

# Carrega ou cria seu DXF

doc = ezdxf.readfile("planta_arquitetura.dxf")

export(doc)

print("SVG salvo com sucesso!")