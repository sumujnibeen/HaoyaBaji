LIGHT = {
    "window": "#F4F7FA",
    "surface": "#FFFFFF",
    "surface_alt": "#EAF4FE",
    "text": "#102B4E",
    "muted": "#657B95",
    "border": "#DCE7F1",
    "primary": "#168CF0",
    "primary_hover": "#0879D7",
    "primary_soft": "#DCEEFF",
    "success": "#159B72",
    "warning": "#D18A17",
    "danger": "#D94C5C",
    "preview": "#E8EEF4",
    "input": "#FFFFFF",
}

DARK = {
    "window": "#0B1422",
    "surface": "#121F31",
    "surface_alt": "#172D47",
    "text": "#EDF5FF",
    "muted": "#9CB1CA",
    "border": "#263B53",
    "primary": "#269BFF",
    "primary_hover": "#4EADFF",
    "primary_soft": "#163B60",
    "success": "#41D5A2",
    "warning": "#F0BD55",
    "danger": "#FF7180",
    "preview": "#0A1019",
    "input": "#0F1B2A",
}


def stylesheet(c):
    return f"""
    QWidget {{
        color: {c['text']};
        font-family: "Inter", "Segoe UI", sans-serif;
        font-size: 13px;
    }}
    QMainWindow, QDialog {{ background: {c['window']}; }}
    QWidget#central {{ background: {c['window']}; }}
    QFrame#card {{
        background: {c['surface']};
        border: 1px solid {c['border']};
        border-radius: 18px;
    }}
    QLabel#muted {{ color: {c['muted']}; }}
    QLabel#title {{ font-size: 23px; font-weight: 750; }}
    QLabel#sectionTitle {{ font-size: 15px; font-weight: 700; }}
    QLabel#brandMark {{
        color: white; background: {c['primary']};
        border-radius: 12px; font-size: 17px; font-weight: 800;
    }}
    QPushButton {{
        border: 1px solid {c['border']}; border-radius: 11px;
        padding: 10px 15px; background: {c['surface']};
        font-weight: 600;
    }}
    QPushButton:hover {{ border-color: {c['primary']}; }}
    QPushButton:disabled {{ color: {c['muted']}; background: {c['window']}; }}
    QPushButton#primaryButton {{
        color: white; background: {c['primary']}; border: none;
        padding: 12px 20px; font-weight: 700;
    }}
    QPushButton#primaryButton:hover {{ background: {c['primary_hover']}; }}
    QPushButton#quietButton {{
        background: {c['surface_alt']}; border: none;
    }}
    QComboBox {{
        background: {c['input']}; border: 1px solid {c['border']};
        border-radius: 10px; padding: 9px 11px; min-height: 20px;
    }}
    QComboBox QAbstractItemView {{
        background: {c['surface']}; selection-background-color: {c['primary_soft']};
        color: {c['text']}; border: 1px solid {c['border']};
    }}
    QCheckBox {{ spacing: 8px; }}
    QCheckBox::indicator {{ width: 17px; height: 17px; }}
    QFrame#previewFrame {{
        background: {c['preview']}; border: 1px solid {c['border']};
        border-radius: 16px;
    }}
    QLabel#statusPill {{
        padding: 6px 10px; border-radius: 9px;
        background: {c['surface_alt']}; color: {c['text']}; font-weight: 650;
    }}
    QLabel#metricValue {{ font-size: 15px; font-weight: 700; }}
    QLabel#metricLabel {{ color: {c['muted']}; font-size: 11px; }}
    QDialog QLabel#dialogTitle {{ font-size: 21px; font-weight: 750; }}
    QScrollArea {{ border: none; background: transparent; }}
    QSlider::groove:horizontal {{ height: 5px; background: {c['border']}; border-radius: 2px; }}
    QSlider::handle:horizontal {{ background: {c['primary']}; width: 16px; margin: -6px 0; border-radius: 8px; }}
    """
