from flask import Flask, render_template, jsonify, send_file, request
from elements_data import ELEMENTS, CATEGORY_COLORS, CATEGORY_LABELS
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import io
import math

app = Flask(__name__)

# Full periodic table layout — (period, group) -> element data
# We build a grid for known elements
FULL_TABLE = {}

# Define positions for our detailed elements
POSITION_MAP = {
    1: (1, 1), 2: (1, 18),
    3: (2, 1), 4: (2, 2),
    5: (2, 13), 6: (2, 14), 7: (2, 15), 8: (2, 16), 9: (2, 17), 10: (2, 18),
    11: (3, 1), 12: (3, 2),
    13: (3, 13), 14: (3, 14), 15: (3, 15), 16: (3, 16), 17: (3, 17), 18: (3, 18),
    19: (4, 1), 20: (4, 2),
    21: (4, 3), 22: (4, 4), 23: (4, 5), 24: (4, 6), 25: (4, 7), 26: (4, 8), 27: (4, 9),
    28: (4, 10), 29: (4, 11), 30: (4, 12),
    31: (4, 13), 32: (4, 14), 33: (4, 15), 34: (4, 16), 35: (4, 17), 36: (4, 18),
    37: (5, 1), 38: (5, 2),
    39: (5, 3), 40: (5, 4), 41: (5, 5), 42: (5, 6), 43: (5, 7), 44: (5, 8), 45: (5, 9),
    46: (5, 10), 47: (5, 11), 48: (5, 12),
    49: (5, 13), 50: (5, 14), 51: (5, 15), 52: (5, 16), 53: (5, 17), 54: (5, 18),
    55: (6, 1), 56: (6, 2),
    57: (6, 3),
    72: (6, 4), 73: (6, 5), 74: (6, 6), 75: (6, 7), 76: (6, 8), 77: (6, 9),
    78: (6, 10), 79: (6, 11), 80: (6, 12),
    81: (6, 13), 82: (6, 14), 83: (6, 15), 84: (6, 16), 85: (6, 17), 86: (6, 18),
    87: (7, 1), 88: (7, 2),
    89: (7, 3),
    104: (7, 4), 105: (7, 5), 106: (7, 6), 107: (7, 7), 108: (7, 8), 109: (7, 9),
    110: (7, 10), 111: (7, 11), 112: (7, 12),
    113: (7, 13), 114: (7, 14), 115: (7, 15), 116: (7, 16), 117: (7, 17), 118: (7, 18),
    # Lanthanides row 9
    58: (9, 4), 59: (9, 5), 60: (9, 6), 61: (9, 7), 62: (9, 8), 63: (9, 9),
    64: (9, 10), 65: (9, 11), 66: (9, 12), 67: (9, 13), 68: (9, 14), 69: (9, 15),
    70: (9, 16), 71: (9, 17),
    # Actinides row 10
    90: (10, 4), 91: (10, 5), 92: (10, 6), 93: (10, 7), 94: (10, 8), 95: (10, 9),
    96: (10, 10), 97: (10, 11), 98: (10, 12), 99: (10, 13), 100: (10, 14), 101: (10, 15),
    102: (10, 16), 103: (10, 17),
}

# Build a lookup from atomic number to element
ELEMENT_LOOKUP = {el['number']: el for el in ELEMENTS}

def get_all_elements_grid():
    """Return grid data for all 118 elements with basic info for the table."""
    all_els = []
    
    # All 118 elements with minimal data
    ALL_118 = [
        (1,"H","Hydrogen","nonmetal"),(2,"He","Helium","noble-gas"),
        (3,"Li","Lithium","alkali-metal"),(4,"Be","Beryllium","alkaline-earth"),
        (5,"B","Boron","metalloid"),(6,"C","Carbon","nonmetal"),(7,"N","Nitrogen","nonmetal"),
        (8,"O","Oxygen","nonmetal"),(9,"F","Fluorine","halogen"),(10,"Ne","Neon","noble-gas"),
        (11,"Na","Sodium","alkali-metal"),(12,"Mg","Magnesium","alkaline-earth"),
        (13,"Al","Aluminium","post-transition"),(14,"Si","Silicon","metalloid"),
        (15,"P","Phosphorus","nonmetal"),(16,"S","Sulfur","nonmetal"),(17,"Cl","Chlorine","halogen"),
        (18,"Ar","Argon","noble-gas"),(19,"K","Potassium","alkali-metal"),(20,"Ca","Calcium","alkaline-earth"),
        (21,"Sc","Scandium","transition-metal"),(22,"Ti","Titanium","transition-metal"),
        (23,"V","Vanadium","transition-metal"),(24,"Cr","Chromium","transition-metal"),
        (25,"Mn","Manganese","transition-metal"),(26,"Fe","Iron","transition-metal"),
        (27,"Co","Cobalt","transition-metal"),(28,"Ni","Nickel","transition-metal"),
        (29,"Cu","Copper","transition-metal"),(30,"Zn","Zinc","transition-metal"),
        (31,"Ga","Gallium","post-transition"),(32,"Ge","Germanium","metalloid"),
        (33,"As","Arsenic","metalloid"),(34,"Se","Selenium","nonmetal"),(35,"Br","Bromine","halogen"),
        (36,"Kr","Krypton","noble-gas"),(37,"Rb","Rubidium","alkali-metal"),(38,"Sr","Strontium","alkaline-earth"),
        (39,"Y","Yttrium","transition-metal"),(40,"Zr","Zirconium","transition-metal"),
        (41,"Nb","Niobium","transition-metal"),(42,"Mo","Molybdenum","transition-metal"),
        (43,"Tc","Technetium","transition-metal"),(44,"Ru","Ruthenium","transition-metal"),
        (45,"Rh","Rhodium","transition-metal"),(46,"Pd","Palladium","transition-metal"),
        (47,"Ag","Silver","transition-metal"),(48,"Cd","Cadmium","transition-metal"),
        (49,"In","Indium","post-transition"),(50,"Sn","Tin","post-transition"),
        (51,"Sb","Antimony","metalloid"),(52,"Te","Tellurium","metalloid"),(53,"I","Iodine","halogen"),
        (54,"Xe","Xenon","noble-gas"),(55,"Cs","Caesium","alkali-metal"),(56,"Ba","Barium","alkaline-earth"),
        (57,"La","Lanthanum","lanthanide"),(58,"Ce","Cerium","lanthanide"),(59,"Pr","Praseodymium","lanthanide"),
        (60,"Nd","Neodymium","lanthanide"),(61,"Pm","Promethium","lanthanide"),(62,"Sm","Samarium","lanthanide"),
        (63,"Eu","Europium","lanthanide"),(64,"Gd","Gadolinium","lanthanide"),(65,"Tb","Terbium","lanthanide"),
        (66,"Dy","Dysprosium","lanthanide"),(67,"Ho","Holmium","lanthanide"),(68,"Er","Erbium","lanthanide"),
        (69,"Tm","Thulium","lanthanide"),(70,"Yb","Ytterbium","lanthanide"),(71,"Lu","Lutetium","lanthanide"),
        (72,"Hf","Hafnium","transition-metal"),(73,"Ta","Tantalum","transition-metal"),
        (74,"W","Tungsten","transition-metal"),(75,"Re","Rhenium","transition-metal"),
        (76,"Os","Osmium","transition-metal"),(77,"Ir","Iridium","transition-metal"),
        (78,"Pt","Platinum","transition-metal"),(79,"Au","Gold","transition-metal"),
        (80,"Hg","Mercury","transition-metal"),(81,"Tl","Thallium","post-transition"),
        (82,"Pb","Lead","post-transition"),(83,"Bi","Bismuth","post-transition"),
        (84,"Po","Polonium","post-transition"),(85,"At","Astatine","halogen"),(86,"Rn","Radon","noble-gas"),
        (87,"Fr","Francium","alkali-metal"),(88,"Ra","Radium","alkaline-earth"),
        (89,"Ac","Actinium","actinide"),(90,"Th","Thorium","actinide"),(91,"Pa","Protactinium","actinide"),
        (92,"U","Uranium","actinide"),(93,"Np","Neptunium","actinide"),(94,"Pu","Plutonium","actinide"),
        (95,"Am","Americium","actinide"),(96,"Cm","Curium","actinide"),(97,"Bk","Berkelium","actinide"),
        (98,"Cf","Californium","actinide"),(99,"Es","Einsteinium","actinide"),(100,"Fm","Fermium","actinide"),
        (101,"Md","Mendelevium","actinide"),(102,"No","Nobelium","actinide"),(103,"Lr","Lawrencium","actinide"),
        (104,"Rf","Rutherfordium","transition-metal"),(105,"Db","Dubnium","transition-metal"),
        (106,"Sg","Seaborgium","transition-metal"),(107,"Bh","Bohrium","transition-metal"),
        (108,"Hs","Hassium","transition-metal"),(109,"Mt","Meitnerium","unknown"),
        (110,"Ds","Darmstadtium","unknown"),(111,"Rg","Roentgenium","unknown"),
        (112,"Cn","Copernicium","transition-metal"),(113,"Nh","Nihonium","unknown"),
        (114,"Fl","Flerovium","unknown"),(115,"Mc","Moscovium","unknown"),
        (116,"Lv","Livermorium","unknown"),(117,"Ts","Tennessine","unknown"),(118,"Og","Oganesson","noble-gas"),
    ]
    
    result = {}
    for num, sym, name, cat in ALL_118:
        pos = POSITION_MAP.get(num)
        if pos:
            period, group = pos
            detail = ELEMENT_LOOKUP.get(num)
            result[num] = {
                "number": num,
                "symbol": sym,
                "name": name,
                "category": cat,
                "period": period,
                "group": group,
                "color": CATEGORY_COLORS.get(cat, "#cccccc"),
                "has_detail": detail is not None,
                "mass": detail['mass'] if detail else None,
            }
    return result

@app.route('/')
def index():
    elements_grid = get_all_elements_grid()
    return render_template('index.html', 
                         elements=elements_grid,
                         categories=CATEGORY_LABELS,
                         category_colors=CATEGORY_COLORS)

@app.route('/api/element/<int:number>')
def get_element(number):
    el = ELEMENT_LOOKUP.get(number)
    if el:
        return jsonify(el)
    # Return basic info for elements without full data
    grid = get_all_elements_grid()
    basic = grid.get(number)
    if basic:
        return jsonify({**basic, "description": "Detailed information not yet available for this element.", 
                       "uses": "Various industrial and research applications.",
                       "fun_fact": "This element is part of the " + CATEGORY_LABELS.get(basic['category'], 'Unknown') + " group.",
                       "discoverer": "Unknown", "discovered": "Unknown", "state": "Unknown",
                       "electron_config": "—", "melting": None, "boiling": None, "density": None})
    return jsonify({"error": "Element not found"}), 404

@app.route('/api/search')
def search():
    q = request.args.get('q', '').lower()
    grid = get_all_elements_grid()
    results = []
    for num, el in grid.items():
        if q in el['name'].lower() or q in el['symbol'].lower() or q == str(el['number']):
            results.append(el)
    return jsonify(results)

@app.route('/download/element-pdf/<int:number>')
def download_element_pdf(number):
    el = ELEMENT_LOOKUP.get(number)
    if not el:
        return "Element not found", 404

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=(210*mm, 297*mm),
                           leftMargin=20*mm, rightMargin=20*mm,
                           topMargin=20*mm, bottomMargin=20*mm)
    
    styles = getSampleStyleSheet()
    cat_color_hex = CATEGORY_COLORS.get(el['category'], '#cccccc')
    
    # Convert hex to RGB for reportlab
    def hex_to_rgb(h):
        h = h.lstrip('#')
        return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
    
    bg_r, bg_g, bg_b = hex_to_rgb(cat_color_hex)
    
    title_style = ParagraphStyle('Title', fontSize=28, fontName='Helvetica-Bold',
                                  alignment=TA_CENTER, spaceAfter=6,
                                  textColor=colors.HexColor('#1a1a2e'))
    sub_style = ParagraphStyle('Sub', fontSize=14, fontName='Helvetica',
                                alignment=TA_CENTER, spaceAfter=20,
                                textColor=colors.HexColor('#444444'))
    heading_style = ParagraphStyle('Heading', fontSize=14, fontName='Helvetica-Bold',
                                    spaceBefore=14, spaceAfter=6,
                                    textColor=colors.HexColor('#1a1a2e'))
    body_style = ParagraphStyle('Body', fontSize=11, fontName='Helvetica',
                                 spaceAfter=8, leading=16,
                                 textColor=colors.HexColor('#333333'))
    
    story = []
    
    # Header box
    story.append(Spacer(1, 10))
    
    # Symbol big display using table
    header_data = [
        [Paragraph(f'<font size="48"><b>{el["symbol"]}</b></font>', 
                   ParagraphStyle('sym', alignment=TA_CENTER, fontName='Helvetica-Bold', fontSize=48))],
        [Paragraph(f'<font size="28"><b>{el["name"]}</b></font>',
                   ParagraphStyle('nm', alignment=TA_CENTER, fontName='Helvetica-Bold', fontSize=28))],
        [Paragraph(f'Atomic Number: {el["number"]} | Atomic Mass: {el["mass"]} u',
                   ParagraphStyle('info', alignment=TA_CENTER, fontName='Helvetica', fontSize=13, textColor=colors.HexColor('#555555')))],
        [Paragraph(CATEGORY_LABELS.get(el['category'], el['category']),
                   ParagraphStyle('cat', alignment=TA_CENTER, fontName='Helvetica-Bold', fontSize=12,
                                  textColor=colors.HexColor('#333333')))],
    ]
    header_table = Table(header_data, colWidths=[170*mm])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.Color(bg_r, bg_g, bg_b)),
        ('ROWPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,0), 10),
        ('TOPPADDING', (0,0), (-1,0), 20),
        ('BOTTOMPADDING', (0,-1), (-1,-1), 20),
        ('ROUNDEDCORNERS', [10]),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 16))
    
    # Description
    story.append(Paragraph('About', heading_style))
    story.append(Paragraph(el['description'], body_style))
    
    # Properties table
    story.append(Paragraph('Properties', heading_style))
    state = el.get('state', '—')
    melting = f"{el['melting']} °C" if el.get('melting') is not None else '—'
    boiling = f"{el['boiling']} °C" if el.get('boiling') is not None else '—'
    density = f"{el['density']} g/cm³" if el.get('density') is not None else '—'
    
    props = [
        ['Property', 'Value'],
        ['Atomic Number', str(el['number'])],
        ['Atomic Mass', f"{el['mass']} u"],
        ['State at Room Temp.', state],
        ['Melting Point', melting],
        ['Boiling Point', boiling],
        ['Density', density],
        ['Electron Configuration', el.get('electron_config', '—')],
        ['Category', CATEGORY_LABELS.get(el['category'], el['category'])],
    ]
    if el.get('discovered'):
        year = el['discovered']
        year_str = f"{abs(year)} BCE" if year < 0 else str(year)
        props.append(['Year Discovered', year_str])
    if el.get('discoverer'):
        props.append(['Discoverer', el['discoverer']])
    
    prop_table = Table(props, colWidths=[80*mm, 90*mm])
    prop_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1a1a2e')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 11),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#f8f8f8'), colors.white]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#dddddd')),
        ('PADDING', (0,0), (-1,-1), 8),
        ('FONTNAME', (0,1), (0,-1), 'Helvetica-Bold'),
    ]))
    story.append(prop_table)
    
    # Uses
    story.append(Paragraph('Common Uses', heading_style))
    story.append(Paragraph(el.get('uses', '—'), body_style))
    
    # Fun fact
    story.append(Paragraph('Fun Fact', heading_style))
    fact_style = ParagraphStyle('Fact', fontSize=11, fontName='Helvetica-Oblique',
                                  spaceAfter=8, leading=16, leftIndent=10,
                                  textColor=colors.HexColor('#444444'),
                                  borderPadding=(8,8,8,8))
    story.append(Paragraph(f'"{el.get("fun_fact", "")}"', fact_style))
    
    # Footer
    story.append(Spacer(1, 20))
    story.append(Paragraph('Generated by the Interactive Periodic Table App',
                           ParagraphStyle('footer', fontSize=9, fontName='Helvetica',
                                           textColor=colors.HexColor('#aaaaaa'), alignment=TA_CENTER)))
    
    doc.build(story)
    buf.seek(0)
    return send_file(buf, mimetype='application/pdf', as_attachment=True,
                    download_name=f'{el["name"]}_element.pdf')

@app.route('/download/periodic-table-pdf')
def download_table_pdf():
    """Generate a printable poster-style periodic table PDF."""
    buf = io.BytesIO()
    page_w, page_h = landscape(A3)
    c = canvas.Canvas(buf, pagesize=(page_w, page_h))
    
    # Color map
    cat_colors_rgb = {}
    def hex_to_rgb255(h):
        h = h.lstrip('#')
        return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    
    for cat, hx in CATEGORY_COLORS.items():
        r, g, b = hex_to_rgb255(hx)
        cat_colors_rgb[cat] = colors.Color(r/255, g/255, b/255)
    
    # Title
    c.setFillColor(colors.HexColor('#1a1a2e'))
    c.setFont('Helvetica-Bold', 22)
    c.drawCentredString(page_w/2, page_h - 30, 'Periodic Table of Elements')
    c.setFont('Helvetica', 10)
    c.setFillColor(colors.HexColor('#666666'))
    c.drawCentredString(page_w/2, page_h - 46, 'All 118 Elements')
    
    # Grid dimensions
    margin_l = 18
    margin_r = 10
    margin_top = 60
    margin_bot = 90
    
    cols = 18
    rows_main = 7
    cell_w = (page_w - margin_l - margin_r) / cols
    cell_h = (page_h - margin_top - margin_bot) / (rows_main + 0.5 + 2 + 0.3)
    
    grid = get_all_elements_grid()
    
    def draw_cell(num, sym, name, cat, period, group):
        if period >= 9:  # lanthanide/actinide rows
            extra_gap = cell_h * 0.5
            row_offset = period - 9
            x = margin_l + (group - 1) * cell_w + 3 * cell_w
            y = page_h - margin_top - rows_main * cell_h - extra_gap - (row_offset + 1) * cell_h
        else:
            x = margin_l + (group - 1) * cell_w
            y = page_h - margin_top - period * cell_h
        
        bg = cat_colors_rgb.get(cat, colors.Color(0.8, 0.8, 0.8))
        c.setFillColor(bg)
        c.rect(x+1, y+1, cell_w-2, cell_h-2, fill=1, stroke=0)
        
        c.setStrokeColor(colors.Color(0.7, 0.7, 0.7))
        c.setLineWidth(0.3)
        c.rect(x+1, y+1, cell_w-2, cell_h-2, fill=0, stroke=1)
        
        # Number
        c.setFillColor(colors.HexColor('#333333'))
        c.setFont('Helvetica', max(4.5, cell_h * 0.18))
        c.drawString(x+3, y + cell_h - max(4.5, cell_h*0.18) - 1, str(num))
        
        # Symbol
        c.setFillColor(colors.HexColor('#111111'))
        sym_size = max(7, cell_h * 0.38)
        c.setFont('Helvetica-Bold', sym_size)
        c.drawCentredString(x + cell_w/2, y + cell_h*0.35, sym)
        
        # Name
        c.setFillColor(colors.HexColor('#333333'))
        name_size = max(3.5, cell_h * 0.13)
        c.setFont('Helvetica', name_size)
        short_name = name[:8] if len(name) > 8 else name
        c.drawCentredString(x + cell_w/2, y + 2, short_name)
    
    for num, el in grid.items():
        draw_cell(num, el['symbol'], el['name'], el['category'], el['period'], el['group'])
    
    # Lanthanide/Actinide labels
    c.setFillColor(colors.HexColor('#666666'))
    c.setFont('Helvetica', 6)
    lan_x = margin_l + 2.5 * cell_w
    lan_y = page_h - margin_top - rows_main * cell_h - cell_h * 0.5 - cell_h * 0.7
    c.drawRightString(lan_x - 2, lan_y, 'Lanthanides')
    act_y = lan_y - cell_h
    c.drawRightString(lan_x - 2, act_y, 'Actinides')
    
    # Legend
    leg_x = margin_l
    leg_y = 60
    c.setFont('Helvetica-Bold', 8)
    c.setFillColor(colors.HexColor('#1a1a2e'))
    c.drawString(leg_x, leg_y + 12, 'Category Legend:')
    
    cats = list(CATEGORY_COLORS.items())
    cols_leg = 5
    box_w = (page_w - margin_l - margin_r) / cols_leg
    for i, (cat, hx) in enumerate(cats):
        col = i % cols_leg
        row = i // cols_leg
        bx = leg_x + col * box_w
        by = leg_y - row * 14
        r2, g2, b2 = hex_to_rgb255(hx)
        c.setFillColor(colors.Color(r2/255, g2/255, b2/255))
        c.rect(bx, by - 2, 10, 8, fill=1, stroke=0)
        c.setFillColor(colors.HexColor('#333333'))
        c.setFont('Helvetica', 6.5)
        c.drawString(bx + 13, by + 1, CATEGORY_LABELS.get(cat, cat))
    
    # Footer
    c.setFont('Helvetica', 7)
    c.setFillColor(colors.HexColor('#aaaaaa'))
    c.drawCentredString(page_w/2, 8, 'Interactive Periodic Table App — Print & Display')
    
    c.save()
    buf.seek(0)
    return send_file(buf, mimetype='application/pdf', as_attachment=True,
                    download_name='periodic_table_poster.pdf')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5050)
