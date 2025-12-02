
import pandas as pd
import re
from datetime import datetime

# Diccionario de errores comunes de escritura en meses y su número equivalente
meses_corregidos = {
    'febrero': '02', 'febrero/': '02', 'feb': '02', 'febrero ': '02',
    'febrero.': '02', 'febtero': '02', 'febrro': '02', 'fbrero': '02',
    'marzo': '03', 'marz': '03', 'mar': '03', 'marzo ': '03',
    'abril': '04', 'abr': '04', 'abril ': '04',
    'mayo': '05', 'may': '05',
    'junio': '06', 'jun': '06',
    'julio': '07', 'jul': '07',
    'agosto': '08', 'ago': '08',
    'septiembre': '09', 'setiembre': '09', 'sep': '09', 'sept': '09',
    'octubre': '10', 'oct': '10',
    'noviembre': '11', 'nov': '11',
    'diciembre': '12', 'dic': '12',
    'enero': '01', 'ene': '01',
}

# Lista de componentes y modos de falla comunes
componentes_clave = [
    'bomba', 'motor', 'sellos', 'baleros', 'impulsor', 'flecha', 'mangas', 'retenes', 'tren', 'balero'
]

modos_falla = [
    'fuga', 'desgaste', 'daño', 'quemado', 'vibración', 'cortocircuito', 'fallo', 'golpeteo', 'bloqueo'
]

# Función para corregir y extraer fechas
def extraer_fecha_corregida(texto):
    if not isinstance(texto, str):
        return None
    texto = texto.lower()
    texto = texto.replace('xx/', '01/')  # tratar fechas incompletas
    texto = re.sub(r'[^a-zA-Z0-9/]', '', texto[:25])  # limpiar y limitar análisis

    for mes, numero in meses_corregidos.items():
        if mes in texto:
            texto = texto.replace(mes, numero)

    match = re.search(r'(\d{1,2})/(\d{1,2})/(\d{2,4})', texto)
    if match:
        d, m, y = match.groups()
        try:
            fecha = datetime(int(y), int(m), int(d))
            return fecha.date()
        except:
            return None

    match2 = re.search(r'(\d{1,2})/(\d{4})', texto)
    if match2:
        m, y = match2.groups()
        try:
            fecha = datetime(int(y), int(m), 1)
            return fecha.date()
        except:
            return None

    return None

# Funciones para detección de componentes y modos de falla
def detectar_componentes(texto):
    encontrados = [c for c in componentes_clave if c in str(texto).lower()]
    return ', '.join(set(encontrados)) if encontrados else None

def detectar_modos_falla(texto):
    encontrados = [m for m in modos_falla if m in str(texto).lower()]
    return ', '.join(set(encontrados)) if encontrados else None

# Cargar archivo original
archivo = "Historial bueno.xlsx"
df = pd.read_excel(archivo, sheet_name="Sheet1", header=None)

# Ajustar encabezados reales
df.columns = df.iloc[2]
df = df[3:].reset_index(drop=True)

# Renombrar columnas claves
df.rename(columns={
    df.columns[0]: 'Represo',
    df.columns[1]: 'Clase',
    df.columns[2]: 'Posición',
    df.columns[3]: 'Estatus'
}, inplace=True)

# Rellenar valores faltantes en columnas clave
df[['Represo', 'Clase', 'Posición']] = df[['Represo', 'Clase', 'Posición']].fillna(method='ffill')

# Reestructurar de ancho a largo
historial_cols = [col for col in df.columns if col not in ['Represo', 'Clase', 'Posición', 'Estatus']]
df_largo = df.melt(id_vars=['Represo', 'Clase', 'Posición'],
                   value_vars=historial_cols,
                   var_name='Evento',
                   value_name='Descripcion').dropna(subset=['Descripcion'])

# Aplicar transformaciones
df_largo['Fecha_Normalizada'] = df_largo['Descripcion'].apply(extraer_fecha_corregida)
df_largo['Componente_Fallado'] = df_largo['Descripcion'].apply(detectar_componentes)
df_largo['Modo_Falla'] = df_largo['Descripcion'].apply(detectar_modos_falla)

# Guardar archivo limpio
df_largo.to_excel("Historial_Limpio.xlsx", index=False)
