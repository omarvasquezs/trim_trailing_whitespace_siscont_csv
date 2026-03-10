import csv
import os
import sys
import traceback
import ctypes
import ctypes.wintypes

# ---------------------------------------------------------------------------
# Diálogos nativos de Windows (sin tkinter)
# ---------------------------------------------------------------------------

def _mostrar_mensaje(titulo, mensaje, icono=0x40):
    """MessageBox nativo. icono: 0x40=info, 0x10=error"""
    ctypes.windll.user32.MessageBoxW(0, mensaje, titulo, icono)


class _OPENFILENAMEW(ctypes.Structure):
    _fields_ = [
        ("lStructSize",       ctypes.c_uint32),
        ("hwndOwner",         ctypes.c_void_p),
        ("hInstance",         ctypes.c_void_p),
        ("lpstrFilter",       ctypes.c_wchar_p),
        ("lpstrCustomFilter", ctypes.c_wchar_p),
        ("nMaxCustFilter",    ctypes.c_uint32),
        ("nFilterIndex",      ctypes.c_uint32),
        ("lpstrFile",         ctypes.c_wchar_p),
        ("nMaxFile",          ctypes.c_uint32),
        ("lpstrFileTitle",    ctypes.c_wchar_p),
        ("nMaxFileTitle",     ctypes.c_uint32),
        ("lpstrInitialDir",   ctypes.c_wchar_p),
        ("lpstrTitle",        ctypes.c_wchar_p),
        ("Flags",             ctypes.c_uint32),
        ("nFileOffset",       ctypes.c_uint16),
        ("nFileExtension",    ctypes.c_uint16),
        ("lpstrDefExt",       ctypes.c_wchar_p),
        ("lCustData",         ctypes.c_void_p),
        ("lpfnHook",          ctypes.c_void_p),
        ("lpTemplateName",    ctypes.c_wchar_p),
        ("pvReserved",        ctypes.c_void_p),
        ("dwReserved",        ctypes.c_uint32),
        ("FlagsEx",           ctypes.c_uint32),
    ]


def _abrir_dialogo_archivo():
    """Abre el diálogo nativo de Windows para seleccionar un archivo CSV."""
    buf = ctypes.create_unicode_buffer(32768)
    ofn = _OPENFILENAMEW()
    ofn.lStructSize = ctypes.sizeof(_OPENFILENAMEW)
    ofn.hwndOwner = None
    ofn.lpstrFilter = "Archivos CSV\0*.csv\0Todos los archivos\0*.*\0\0"
    ofn.lpstrFile = ctypes.cast(buf, ctypes.c_wchar_p)
    ofn.nMaxFile = len(buf)
    ofn.lpstrTitle = "Seleccionar CSV del Siscont"
    ofn.Flags = 0x00001000 | 0x00000800  # OFN_FILEMUSTEXIST | OFN_PATHMUSTEXIST
    if ctypes.windll.comdlg32.GetOpenFileNameW(ctypes.byref(ofn)):
        return buf.value
    return None


# ---------------------------------------------------------------------------
# Lógica principal
# ---------------------------------------------------------------------------

def limpiar_csv(ruta_entrada):
    ruta_salida = os.path.splitext(ruta_entrada)[0] + "_limpio.csv"
    filas_procesadas = 0
    with open(ruta_entrada, newline='', encoding='latin-1') as fin, \
         open(ruta_salida, 'w', newline='', encoding='utf-8-sig') as fout:
        reader = csv.reader(fin, delimiter=';')
        writer = csv.writer(fout, delimiter=';', quoting=csv.QUOTE_MINIMAL)
        for row in reader:
            fila_limpia = [cell.strip() for cell in row]
            while fila_limpia and fila_limpia[-1] == '':
                fila_limpia.pop()
            writer.writerow(fila_limpia)
            filas_procesadas += 1
    return ruta_salida, filas_procesadas


# ---------------------------------------------------------------------------
# Modo CLI: python script.py archivo.csv
# ---------------------------------------------------------------------------
if len(sys.argv) > 1:
    ruta_arg = sys.argv[1]
    if not os.path.isfile(ruta_arg):
        print(f"[ERROR] Archivo no encontrado: {ruta_arg}")
        sys.exit(1)
    try:
        salida, filas = limpiar_csv(ruta_arg)
        print(f"[OK] {filas} filas procesadas.")
        print(f"[OK] Archivo guardado en: {salida}")
    except Exception as e:
        print(f"[ERROR] {e}")
        sys.exit(1)
    sys.exit(0)

# ---------------------------------------------------------------------------
# Modo GUI: doble clic
# ---------------------------------------------------------------------------
try:
    ruta = _abrir_dialogo_archivo()
    if ruta:
        salida, filas = limpiar_csv(ruta)
        _mostrar_mensaje(
            "Completado",
            f"Proceso exitoso.\n\nFilas procesadas: {filas}\n\nArchivo guardado en:\n{salida}",
            icono=0x40
        )
except Exception:
    _mostrar_mensaje("Error", traceback.format_exc(), icono=0x10)

