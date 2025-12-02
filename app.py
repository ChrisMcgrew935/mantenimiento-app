import streamlit as st
import pandas as pd
import os
from datetime import datetime

componentes_clave = [
    'bomba', 'motor', 'sellos', 'baleros', 'impulsor', 'flecha', 'mangas', 'retenes', 'tren', 'balero'
]
modos_falla = [
    'fuga', 'desgaste', 'daño', 'quemado', 'vibración', 'cortocircuito', 'fallo', 'golpeteo', 'bloqueo'
]
st.set_page_config(page_title="Registro de Mantenimiento", page_icon="🔧")

st.title(" Ingreso de Datos de Mantenimiento")
st.markdown("Ingresa los datos del evento manualmente.")

with st.form("entry_form"):
    st.subheader("Datos del Equipo")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        represo = st.text_input("Represo")
    with col2:
        clase = st.text_input("Clase")
    with col3:
        posicion = st.text_input("Posición")

    st.divider()
    
    st.subheader("Detalles de la Falla")
    col4, col5, col6 = st.columns(3)
    
    with col4:
        fecha_manual = st.date_input("Fecha Normalizada", value=datetime.today())
    with col5:
        componente_manual = st.text_input("Componente Fallado", placeholder="Ej. bomba, motor...")
    with col6:
        modo_manual = st.text_input("Modo de Falla", placeholder="Ej. fuga, desgaste...")

    descripcion = st.text_area("Descripción detallada del Evento")
    submitted = st.form_submit_button("Guardar Registro")

if submitted:
    if not represo:
        st.error("El campo 'Represo' es obligatorio.")
    else:
        nuevo_dato = {
            'Represo': represo,
            'Clase': clase,
            'Posición': posicion,
            'Evento': 'Manual',
            'Descripcion': descripcion,
            'Fecha_Normalizada': fecha_manual,      
            'Componente_Fallado': componente_manual, 
            'Modo_Falla': modo_manual                
        }
        
        df_nuevo = pd.DataFrame([nuevo_dato])
        archivo_salida = "Historial_Limpio.xlsx"
        
        try:
            #Aqui solo es ruta de carga u omite la carga para crear uno nuevo
            if os.path.exists(archivo_salida):
                df_existente = pd.read_excel(archivo_salida)
                df_final = pd.concat([df_existente, df_nuevo], ignore_index=True)
            else:
                df_final = df_nuevo
            
            df_final.to_excel(archivo_salida, index=False)
            
            st.success("Registro guardado exitosamente.")
            
           
            st.dataframe(df_nuevo)
            
        except Exception as e:
            st.error(f"Error al guardar el archivo: {e}")

st.divider()
if st.checkbox("Ver Historial Actual"):
    if os.path.exists("Historial_Limpio.xlsx"):
        df_show = pd.read_excel("Historial_Limpio.xlsx")
        if 'Fecha_Normalizada' in df_show.columns:
             df_show['Fecha_Normalizada'] = pd.to_datetime(df_show['Fecha_Normalizada']).dt.date
        st.dataframe(df_show)
    else:
        st.info("Aún no hay archivo de historial.")