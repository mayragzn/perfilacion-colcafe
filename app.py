import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from weasyprint import HTML
import base64
import os

# Fuente de Datos
SHEET_ID = "1sO32mtSHH7wolck_VpPm-EeCrLtLtlxc5cvSn2vMZME"
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid=0"

def load_data():
    df = pd.read_csv(SHEET_URL)
    # Limpiamos nombres de columnas por si acaso hay espacios extra
    df.columns = df.columns.str.strip()
    return df

def create_radar_chart(attributes, values, output_path):
    # Convertir a float y manejar posibles errores
    values = [float(str(v).replace(',', '.')) for v in values]
    
    label_loc = np.linspace(start=0, stop=2 * np.pi, num=len(values), endpoint=False)
    plt.figure(figsize=(5, 5))
    ax = plt.subplot(111, polar=True)
    
    # Cerrar el polígono
    values_plot = list(values) + [values[0]]
    label_loc_plot = list(label_loc) + [label_loc[0]]
    
    ax.plot(label_loc_plot, values_plot, color='#C00000', linewidth=2)
    ax.fill(label_loc_plot, values_plot, color='#C00000', alpha=0.1)
    
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    
    plt.xticks(label_loc, attributes, color='grey', size=9)
    ax.set_rlabel_position(0)
    plt.yticks([2, 4, 6, 8], ["2", "4", "6", "8"], color="grey", size=7)
    plt.ylim(0, 9)
    
    # Guardar con alta resolución
    plt.savefig(output_path, transparent=False, bbox_inches='tight', dpi=150)
    plt.close()

def generate_pdf(row):
    tipo = str(row['Tipo de café']).strip()
    
    # Mapeo exacto de columnas según tus antecedentes
    # Soluble: D=Aroma, E=Acidez, F=Amargo, G=Cuerpo, H=Postgusto, I=Imp Global
    # Excelso: D=Fragancia, E=Aroma, F=Acidez, G=Cuerpo, H=Postgusto, I=Imp Global
    # Mezcla: D=Frag, E=Aroma, F=Acidez, G=Amargo, H=Cuerpo, I=Postgusto, J=Imp Global

    if "Soluble" in tipo:
        attrs = ["AROMA", "ACIDEZ", "AMARGO", "CUERPO", "POSTGUSTO", "IMP. GLOBAL"]
        vals = [row.iloc[4], row.iloc[5], row.iloc[6], row.iloc[7], row.iloc[8], row.iloc[9]]
    elif "Excelso" in tipo:
        attrs = ["FRAGANCIA", "AROMA", "ACIDEZ", "CUERPO", "POSTGUSTO", "IMP. GLOBAL"]
        vals = [row.iloc[3], row.iloc[4], row.iloc[5], row.iloc[7], row.iloc[8], row.iloc[9]]
    else: # Molido Mezcla
        attrs = ["FRAGANCIA", "AROMA", "ACIDEZ", "AMARGO", "CUERPO", "POSTGUSTO", "IMP. GLOBAL"]
        vals = [row.iloc[3], row.iloc[4], row.iloc[5], row.iloc[6], row.iloc[7], row.iloc[8], row.iloc[9]]

    img_path = "radar_chart.png"
    create_radar_chart(attrs, vals, img_path)
    
    # Leer imagen para incrustarla en el PDF (esto asegura que salga)
    with open(img_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode()

    html_content = f"""
    <html>
    <head>
        <style>
            @page {{ size: A4; margin: 15mm; }}
            body {{ font-family: 'Helvetica', Arial, sans-serif; padding: 20px; }}
            .header-box {{ background-color: #F2F2F2; padding: 20px; margin-bottom: 20px; }}
            .title {{ color: #C00000; font-weight: bold; font-size: 24pt; text-transform: uppercase; margin: 0; }}
            .subtitle {{ color: #666; font-size: 12pt; }}
            .table-data {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            .th-red {{ background-color: #C00000; color: white; text-align: center; font-size: 9pt; padding: 8px; text-transform: uppercase; }}
            .td-grey {{ background-color: #F2F2F2; text-align: center; font-size: 11pt; padding: 10px; font-weight: bold; color: #444; }}
            .chart-box {{ text-align: center; margin-top: 30px; }}
            .desc-box {{ background-color: #F2F2F2; padding: 15px; margin-top: 30px; border-left: 4px solid #C00000; }}
            .footer {{ text-align: center; margin-top: 40px; }}
        </style>
    </head>
    <body>
        <div class="header-box">
            <h1 class="title">{row['Nombre del producto']}</h1>
            <p class="subtitle">Tipo de producto: Café {tipo} | SAP: {row['Código SAP']}</p>
        </div>
        
        <table class="table-data">
            <tr>{''.join([f'<th class="th-red">{a}</th>' for a in attrs])}</tr>
            <tr>{''.join([f'<td class="td-grey">{str(v).replace(".",",")}</td>' for v in vals])}</tr>
        </table>

        <div class="chart-box">
            <img src="data:image/png;base64,{encoded_string}" width="400">
        </div>

        <div class="desc-box">
            <p style="font-size: 11pt; margin: 0;"><strong>DESCRIPCIÓN:</strong> {row['Descripción del producto']}</p>
        </div>

        <div class="footer">
            <img src="https://colcafe.com/wp-content/uploads/2021/08/red-logo-colcafe.svg" width="100">
        </div>
    </body>
    </html>
    """
    HTML(string=html_content).write_pdf("perfil_final.pdf")

# Streamlit UI
st.set_page_config(page_title="Colcafé Perfiles", layout="centered")
st.title("☕ Generador de Perfiles Sensoriales")

try:
    df = load_data()
    search = st.text_input("Buscar por Nombre o SAP:")
    
    if search:
        mask = df.apply(lambda r: search.lower() in str(r).lower(), axis=1)
        res = df[mask]
        
        if not res.empty:
            selected_name = st.selectbox("Producto encontrado:", res['Nombre del producto'])
            row = res[res['Nombre del producto'] == selected_name].iloc[0]
            
            if st.button("Generar y Descargar Informe"):
                with st.spinner('Generando gráfico y PDF...'):
                    generate_pdf(row)
                    with open("perfil_final.pdf", "rb") as f:
                        st.download_button("📩 Click aquí para descargar PDF", f, 
                                         file_name=f"Perfil_{selected_name.replace(' ','_')}.pdf")
        else:
            st.warning("No se encontraron coincidencias.")
except Exception as e:
    st.error(f"Error: {e}")
