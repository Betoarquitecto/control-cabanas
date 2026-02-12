import streamlit as st
import pandas as pd
import os

ARCHIVO_DATOS = "control_obras.csv"

def cargar_datos():
    columnas = ["Obra", "CONCEPTO", "UNIDAD", "CANTIDAD", "PU", "PAGADO_ACUMULADO"]
    if os.path.exists(ARCHIVO_DATOS):
        return pd.read_csv(ARCHIVO_DATOS)
    return pd.DataFrame(columns=columnas)

st.set_page_config(page_title="Control de Cabañas", layout="wide")
st.title("🏗️ Control de Avances y Pagos")

datos = cargar_datos()

with st.sidebar:
    st.header("Nueva Obra")
    nombre_nueva = st.text_input("Nombre de la cabaña:")
    if st.button("Registrar Obra"):
        if nombre_nueva and nombre_nueva not in datos["Obra"].unique():
            nueva_fila = pd.DataFrame([{"Obra": nombre_nueva, "CONCEPTO": "Inicio", "UNIDAD": "S/N", "CANTIDAD": 0.0, "PU": 0.0, "PAGADO_ACUMULADO": 0.0}])
            datos = pd.concat([datos, nueva_fila], ignore_index=True)
            datos.to_csv(ARCHIVO_DATOS, index=False)
            st.rerun()

obra_sel = st.selectbox("Seleccione la Obra:", ["-- Seleccionar --"] + list(datos["Obra"].unique()))

if obra_sel != "-- Seleccionar --":
    df_obra = datos[datos["Obra"] == obra_sel].copy()
    
    # CALCULOS AUTOMÁTICOS (Igual que tu Excel)
    df_obra["TOTAL $"] = df_obra["CANTIDAD"] * df_obra["PU"]
    df_obra["SALDO PENDIENTE"] = df_obra["TOTAL $"] - df_obra["PAGADO_ACUMULADO"]
    df_obra["PAGO ESTA SEMANA"] = 0.0
    
    # ORDEN DE COLUMNAS
    cols = ["CONCEPTO", "UNIDAD", "CANTIDAD", "PU", "TOTAL $", "PAGADO_ACUMULADO", "SALDO PENDIENTE", "PAGO ESTA SEMANA"]
    
    st.subheader(f"Estado de Cuenta: {obra_sel}")
    tabla = st.data_editor(df_obra[cols], num_rows="dynamic")
    
    if st.button("💾 Guardar Pago y Actualizar"):
        # Sumar el pago nuevo al acumulado
        tabla["PAGADO_ACUMULADO"] = tabla["PAGADO_ACUMULADO"] + tabla["PAGO ESTA SEMANA"]
        tabla["Obra"] = obra_sel
        
        # Guardar solo las columnas necesarias
        otros_datos = datos[datos["Obra"] != obra_sel]
        datos_finales = pd.concat([otros_datos, tabla[["Obra", "CONCEPTO", "UNIDAD", "CANTIDAD", "PU", "PAGADO_ACUMULADO"]]], ignore_index=True)
        datos_finales.to_csv(ARCHIVO_DATOS, index=False)
        
        pago_total_hoy = tabla["PAGO ESTA SEMANA"].sum()
        st.success(f"✅ Guardado. Total a pagar hoy: ${pago_total_hoy:,.2f}")
        st.rerun()