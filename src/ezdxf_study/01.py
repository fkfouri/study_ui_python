import ezdxf

doc = ezdxf.new("R2018")
msp = doc.modelspace()

# Cria um bloco reutilizável "PORTA_90"
porta = doc.blocks.new("PORTA_90")
porta.add_lwpolyline([(0,0), (0,900), (200,900), (200,0)])  # arco da porta
porta.add_line((0,0), (900,0))  # parede

# Usa o bloco várias vezes (INSERT)
msp.add_blockref("PORTA_90", insert=(1000, 1000))
msp.add_blockref("PORTA_90", insert=(3000, 1000), dxfattribs={"xscale": -1})  # espelhada
msp.add_blockref("PORTA_90", insert=(1000, 3000), dxfattribs={"rotation": 90})

doc.saveas("planta_arquitetura.dxf")
doc.saveas("planta_arquitetura.svg")
