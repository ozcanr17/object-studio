"""Offline Inspector fonts and the appearance settings whitelist."""

from pathlib import Path

from PyQt5.QtGui import QFont, QFontDatabase


FAMILIES = (
    ("SF Pro", ("Regular", "Medium")),
    ("Segoe UI", ("Regular", "Semibold")),
    ("DejaVu Sans Mono", ("Book",)),
    ("Inter", ("Regular", "Medium")),
    ("IBM Plex Sans", ("Regular", "Medium")),
    ("Geist Sans", ("Regular", "Medium")),
    ("Noto Sans", ("Regular", "Medium")),
    ("Open Sans", ("Regular", "Medium")),
    ("Roboto", ("Regular", "Medium")),
)
WEIGHTS = {"Book": QFont.Normal, "Regular": QFont.Normal, "Medium": QFont.Medium,
           "Semibold": QFont.DemiBold}


class Typography:
    _loaded = False

    def __init__(self):
        database = QFontDatabase()
        if not Typography._loaded:
            folder = Path(__file__).with_name("assets") / "fonts"
            for path in sorted(folder.glob("*/*.ttf")):
                database.addApplicationFont(str(path))
            Typography._loaded = True
        installed = set(database.families())
        self.faces = {}
        for family, styles in FAMILIES:
            candidates = {"SF Pro": ("SF Pro", "SF Pro Text"), "Geist Sans": ("Geist", "Geist Sans")}
            for face in styles:
                for native in candidates.get(family, (family,)):
                    exact = self.find_face(database, installed, native, face)
                    if exact:
                        self.faces[(family, face)] = exact
                        break

    @staticmethod
    def find_face(database, installed, family, face):
        if family in installed:
            for style in database.styles(family):
                if not database.italic(family, style) and database.weight(family, style) == WEIGHTS[face]:
                    return family, style
        # On Windows some fonts register each intermediate weight as its own family.
        named = family + " " + face
        if face in ("Medium", "Semibold") and named in installed:
            for style in database.styles(named):
                if not database.italic(named, style):
                    return named, style
        return None

    def styles(self, family):
        return [face for name, face in self.faces if name == family]

    def resolve(self, family, face):
        if (family, face) in self.faces:
            return family, face
        styles = self.styles(family)
        if styles:
            return family, styles[0]
        for default in (("Segoe UI", "Regular"), ("Noto Sans", "Regular")):
            if default in self.faces:
                return default
        return next(iter(self.faces), ("Noto Sans", "Regular"))

    def font(self, family, face, size):
        native = self.faces.get(self.resolve(family, face))
        font = QFontDatabase().font(native[0], native[1], 12) if native else QFont()
        font.setPixelSize(size)
        return font
