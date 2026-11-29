import io
import customtkinter as ctk
from PIL import Image
from resvg_py import svg_to_bytes
from util.rutas import DIRECTORIO_RECURSOS
_CACHE_ICONOS: dict[tuple[str, str, int], ctk.CTkImage] = {}

def cargar_icono(nombre:str,color:str,tamano:int=20)->ctk.CTkImage:
    clave = (nombre, color, tamano)
    if clave in _CACHE_ICONOS:
        return _CACHE_ICONOS[clave]
    ruta = DIRECTORIO_RECURSOS / "iconos" / f"{nombre}.svg"
    svg_texto = ruta.read_text(encoding="utf-8")
    svg_coloreado = svg_texto.replace("#1f1f1f", color).replace("#1F1F1F", color)
    png_bytes = svg_to_bytes(svg_string=svg_coloreado, width=tamano * 2, height=tamano * 2)
    imagen = Image.open(io.BytesIO(png_bytes))
    ctk_img = ctk.CTkImage(light_image=imagen, size=(tamano, tamano))
    _CACHE_ICONOS[clave] = ctk_img
    return ctk_img