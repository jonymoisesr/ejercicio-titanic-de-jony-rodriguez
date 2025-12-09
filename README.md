# Proyecto Titanic

Guia corta para usar Polars y Bokeh sobre titanic.csv con un flujo simple y modular.

## Que hay en este repo

- data/raw/: titanic.csv de entrada
- src/analysis/: clases para cargar, analizar y graficar
- src/main.py: punto de entrada
- reports/: HTML generado con los graficos
- .venv/: entorno virtual (opcional pero recomendado)
- requirements.txt: dependencias

## Pasos rapidos

1. Crear venv (una vez): python -m venv .venv
2. Activar en PowerShell: .\.venv\Scripts\Activate.ps1
3. Instalar deps: python -m pip install -r requirements.txt
4. Ejecutar: python -m src.main
5. Abrir reports\titanic_dashboard.html en el navegador

## Que hace el codigo

- Limpia datos: tipos correctos, sex en minusculas, edad con mediana, embarque vacio a "Unknown"
- Calcula agregados con Polars para supervivencia, clases y edades (bins de 5)
- Genera con Bokeh: pastel supervivencia, histograma de edad, barras por clase, barras por clase y estado, barras apiladas por clase
