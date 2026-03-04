import re
from collections import Counter


# =============================================================================
# Funciones para preparar el texto
# =============================================================================

def _menu_main() -> str:
    option = input("Seleccione una opción (1/2/3): ").strip()
    print(f"DEBUG -> '{option}'")
    return option
    if not isinstance(text, str):
        raise TypeError("Entrada inválida: se requiere una cadena de texto (str).")

    text = text.lower()

    # Sustituye cualquier carácter que no sea letra, número o espacio por un espacio
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)

    # Elimina el guion bajo explícitamente
    text = text.replace("_", " ")

    # Reduce múltiples espacios consecutivos a uno solo
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenize(text: str) -> list[str]:
    """
    Divide el texto ya normalizado en una lista de palabras.
    Si el texto está vacío, devuelve una lista vacía.
    """
    if not text:
        return []
    return text.split()


# =============================================================================
# Clase principal encargada del análisis
# =============================================================================

class TextAnalyzer:
    """
    Clase responsable de ejecutar el flujo completo de análisis:
    normalización → separación en tokens → cálculo de frecuencias.

    Propiedades:
        original_text   : texto original sin modificar
        normalized_text : versión limpia del texto
        tokens          : lista de palabras resultantes
        counts          : frecuencia de cada palabra
        unique_tokens   : conjunto de palabras distintas
    """

    def __init__(self, text: str) -> None:
        if not text or not text.strip():
            raise ValueError("No se puede analizar un texto vacío.")
        self.original_text: str = text
        self.normalized_text: str = ""
        self.tokens: list[str] = []
        self.counts: Counter = Counter()
        self.unique_tokens: set[str] = set()

    def analyze(self) -> None:
        """Realiza todas las etapas necesarias para analizar el texto."""
        self.normalized_text = normalize_text(self.original_text)
        self.tokens = tokenize(self.normalized_text)

        if not self.tokens:
            raise ValueError("No se encontraron tokens válidos después de normalizar.")

        self.counts = Counter(self.tokens)
        self.unique_tokens = set(self.tokens)

    def report(self) -> str:
        """
        Genera y muestra un resumen estadístico del análisis realizado.
        """
        if not self.tokens:
            raise RuntimeError("Debe ejecutar analyze() antes de generar el reporte.")

        total = len(self.tokens)
        unique = len(self.unique_tokens)
        top10 = self.counts.most_common(10)
        avg_len = sum(len(t) for t in self.tokens) / total

        lengths = {len(t) for t in self.tokens}
        max_len = max(lengths)
        min_len = min(lengths)
        longest = sorted({t for t in self.unique_tokens if len(t) == max_len})
        shortest = sorted({t for t in self.unique_tokens if len(t) == min_len})

        lines = [
            "╔" + "═" * 62 + "╗",
            "║" + " " * 18 + "REPORTE DEL ANÁLISIS DE TEXTO" + " " * 16 + "║",
            "╠" + "═" * 62 + "╣",
            f"║  Total de tokens         : {total:<37}║",
            f"║  Tokens diferentes       : {unique:<37}║",
            f"║  Promedio de longitud    : {avg_len:<37.2f}║",
            f"║  Palabra(s) más larga(s) : {(', '.join(longest)):<37}║",
            f"║  Palabra(s) más corta(s) : {(', '.join(shortest)):<37}║",
            "╠" + "═" * 62 + "╣",
            "║  10 palabras más frecuentes:" + " " * 35 + "║",
            "╟" + "─" * 62 + "╢",
        ]

        for i, (token, count) in enumerate(top10, start=1):
            pct = count / total * 100
            row = f"{i:>2}. {token:<18} {count:>5} ({pct:>5.1f}%)"
            lines.append(f"║  {row:<58}║")

        lines.append("╚" + "═" * 62 + "╝")

        report_str = "\n".join(lines)
        print(report_str)
        return report_str

    def query(self, word: str) -> str:
        """
        Permite consultar cuántas veces aparece una palabra específica.
        Clasifica su frecuencia en:
          - rara  -> aparece 1 vez
          - común -> 5 veces o más
          - media -> cualquier otro caso
        """
        if not self.tokens:
            raise RuntimeError("Debe ejecutar analyze() antes de consultar.")

        word_norm = normalize_text(word)
        if not word_norm:
            return "La palabra ingresada no tiene caracteres válidos."

        freq = self.counts.get(word_norm, 0)
        total = len(self.tokens)

        if freq == 0:
            return f"'{word_norm}' no se encontró en el texto."

        pct = freq / total * 100
        if freq == 1:
            label = "rara (1 vez)"
        elif freq >= 5:
            label = "común (≥ 5)"
        else:
            label = "media"

        return f"'{word_norm}' -> {freq} vez/veces ({pct:.2f}%), categoría: {label}"


# =============================================================================
# Funciones para obtener el texto de entrada
# =============================================================================

def load_from_file(path: str) -> str:
    """
    Abre un archivo de texto (.txt) en UTF-8 y devuelve su contenido.
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"No existe el archivo: '{path}'")
    except IsADirectoryError:
        raise IsADirectoryError(f"La ruta apunta a un directorio: '{path}'")
    except PermissionError:
        raise PermissionError(f"No tiene permisos para leer: '{path}'")
    except OSError as e:
        raise OSError(f"Error de sistema al leer el archivo: {e}")

    if not content.strip():
        raise ValueError("El archivo está vacío.")
    return content


def load_from_console() -> str:
    """
    Permite ingresar texto manualmente por consola hasta escribir 'END'.
    """
    print("\n┌──────────────────────────────────────────────────────┐")
    print("│ Escriba o pegue el texto. Finalice con la palabra END │")
    print("└──────────────────────────────────────────────────────┘")

    lines: list[str] = []
    while True:
        try:
            line = input()
        except EOFError:
            break

        if line.strip().upper() == "END":
            break
        lines.append(line)

    text = "\n".join(lines)
    if not text.strip():
        raise ValueError("No se ingresó ningún texto.")
    return text


# =============================================================================
# Menús en consola
# =============================================================================

def _header() -> None:
    print("\n" + "╔" + "═" * 62 + "╗")
    print("║" + " " * 15 + "ANALIZADOR DE TEXTO — CONSOLA" + " " * 16 + "║")
    print("╚" + "═" * 62 + "╝")


def _menu_main() -> str:
    print("\n┌──────────────── MENÚ PRINCIPAL ────────────────┐")
    print("│  1) Leer texto desde archivo (.txt)            │")
    print("│  2) Escribir o pegar texto manualmente         │")
    print("│  3) Salir                                      │")
    print("└───────────────────────────────────────────────┘")
    return input("Seleccione una opción (1/2/3): ").strip()


def _menu_actions() -> str:
    print("\n┌───────────────── OPCIONES ────────────────────┐")
    print("│  1) Mostrar reporte completo                  │")
    print("│  2) Buscar frecuencia de palabra              │")
    print("│  3) Analizar nuevo texto                      │")
    print("│  4) Salir                                     │")
    print("└───────────────────────────────────────────────┘")
    return input("Seleccione una opción (1/2/3/4): ").strip()


# =============================================================================
# Función principal
# =============================================================================

def main() -> None:
    _header()

    while True:
        option = _menu_main()

        if option == "3":
            print("\n👋 Programa finalizado. ¡Hasta luego!")
            return

        try:
            if option == "1":
                path = input("\nIngrese la ruta del archivo (.txt): ").strip()
                text = load_from_file(path)
                print(f"\n✅ Archivo cargado correctamente ({len(text)} caracteres).")
            elif option == "2":
                text = load_from_console()
                print(f"\n✅ Texto recibido correctamente ({len(text)} caracteres).")
            else:
                print("\n⚠️  Opción no válida. Intente nuevamente.")
                continue
        except (FileNotFoundError, IsADirectoryError, PermissionError, OSError, ValueError) as e:
            print(f"\n❌ Error al obtener el texto: {e}")
            continue

        try:
            analyzer = TextAnalyzer(text)
            analyzer.analyze()
            print("\n✅ Análisis completado correctamente.")
        except (TypeError, ValueError, RuntimeError) as e:
            print(f"\n❌ Error durante el análisis: {e}")
            continue

        while True:
            action = _menu_actions()

            if action == "1":
                print()
                analyzer.report()

            elif action == "2":
                word = input("\nIngrese la palabra (o 'back' para regresar): ").strip()
                if word.lower() == "back":
                    continue
                if not word:
                    print("⚠️  Entrada vacía no permitida.")
                    continue
                print(analyzer.query(word))

            elif action == "3":
                print("\n↩️  Regresando al menú principal...")
                break

            elif action == "4":
                print("\n👋 Programa finalizado. ¡Hasta luego!")
                return

            else:
                print("\n⚠️  Opción no válida. Intente nuevamente.")


if __name__ == "__main__":
    main()