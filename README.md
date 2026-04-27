# Interactive Periodic Table Web App

A full-featured Flask web application for exploring all 118 elements of the periodic table.

## Features
- 🔬 Interactive periodic table with all 118 elements
- 🖼️ Element images (for elements with detailed data)
- 📋 Detailed modal with properties, description, uses, fun facts
- ⬇️ Download individual element PDF (A4, printable)
- 🗺️ Download full periodic table poster PDF (A3 landscape, print & hang)
- 🔍 Search by element name, symbol, or atomic number
- 🎨 Filter by element category (alkali metals, noble gases, etc.)
- 🌙 Dark mode design

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
cd periodic_table
python app.py
```

### 3. Open in browser
```
http://localhost:5050
```

## Project Structure
```
periodic_table/
├── app.py              # Flask routes & PDF generation
├── elements_data.py    # Element data (detailed for 26 elements)
├── requirements.txt
├── templates/
│   └── index.html      # Full web app UI
└── README.md
```

## PDF Downloads
- **Element PDF**: Click any element → "Download Element PDF" button in the modal
- **Poster PDF**: Click "Download Poster PDF" in the top header (A3 landscape, all 118 elements)

## Extending Element Data
Add more elements to `ELEMENTS` list in `elements_data.py` following the existing format:
```python
{
    "number": 22, "symbol": "Ti", "name": "Titanium",
    "mass": 47.867, "category": "transition-metal",
    "period": 4, "group": 4, "color": "#cc9966",
    "electron_config": "[Ar] 3d² 4s²",
    "melting": 1668, "boiling": 3287, "density": 4.506,
    "discovered": 1791, "discoverer": "William Gregor", "state": "Solid",
    "description": "...", "uses": "...", "fun_fact": "...",
    "img": "https://..."
}
```
