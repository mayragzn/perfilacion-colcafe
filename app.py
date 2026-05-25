import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from weasyprint import HTML
import base64

# Configuración de la Fuente de Datos
SHEET_ID = "1sO32mtSHH7wolck_VpPm-EeCrLtLtlxc5cvSn2vMZME"
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid=0"

def load_data():
    return pd.read_csv(SHEET_URL)

def create_radar_chart(attributes, values, output_path):
    label_loc = np.linspace(start=0, stop=2 * np.pi, num=len(values), endpoint=False)
    plt.figure(figsize=(6, 6))
    ax = plt.subplot(111, polar=True)
    values_plot = list(values) + [values[0]]
    label_loc_plot = list(label_loc) + [label_loc[0]]
    ax.plot(label_loc_plot, values_plot, color='#C00000', linewidth=2)
    ax.fill(label_loc_plot, values_plot, color='#C00000', alpha=0.1)
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    plt.xticks(label_loc, attributes, color='grey', size=10)
    ax.set_rlabel_position(0)
    plt.yticks([2, 4, 6, 8], ["2.0", "4.0", "6.0", "8.0"], color="grey", size=8)
    plt.ylim(0, 9)
    plt.savefig(output_path, transparent=True, bbox_inches='tight')
    plt.close()

def generate_pdf(row):
    tipo = row['Tipo de café']
    mapping = {
        "Soluble": ["Aroma", "Acidez", "Amargo", "Cuerpo", "Postgusto", "Impresión global"],
        "Excelso": ["Fragancia", "Aroma", "Acidez", "Cuerpo", "Postgusto", "Impresión global"],
        "Molido Mezcla": ["Fragancia", "Aroma", "Acidez", "Amargo", "Cuerpo", "Postgusto", "Impresión global"]
    }
    attrs = mapping.get(tipo, mapping["Soluble"])
    # Ajuste dinámico de columnas basado en los antecedentes
    vals = row.iloc[3:3+len(attrs)].values
    
    create_radar_chart(attrs, vals, "radar.png")
    
    html_content = f"""
    <html>
    <head>
        <style>
            @page {{ size: A4; margin: 15mm; }}
            body {{ font-family: Arial, sans-serif; }}
            .header {{ background-color: #F2F2F2; padding: 20px; }}
            .title {{ color: #C00000; font-weight: bold; font-size: 26pt; text-transform: uppercase; margin: 0; }}
            .table-head {{ background-color: #C00000; color: white; text-align: center; font-weight: bold; }}
            .table-val {{ background-color: #F2F2F2; text-align: center; font-size: 14pt; padding: 10px; }}
            .desc-box {{ background-color: #F2F2F2; padding: 15px; margin-top: 20px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1 class="title">{row['Nombre del producto']}</h1>
            <p>Tipo de producto: Café {tipo} | SAP: {row['Código SAP']}</p>
        </div>
        <table style="width:100%; border-collapse: collapse; margin: 20px 0;">
            <tr class="table-head">{''.join([f"<th>{a}</th>" for a in attrs])}</tr>
            <tr class="table-val">{''.join([f"<td>{str(v).replace('.',',')}</td>" for v in vals])}</tr>
        </table>
        <div style="text-align:center;"><img src="radar.png" width="400"></div>
        <div class="desc-box"><strong>Descripción:</strong> {row['Descripción del producto']}</div>
        <div style="text-align:right; margin-top:30px;">
            <img src="https://colcafe.com/wp-content/uploads/2021/08/red-logo-colcafe.svg" width="120">
        </div>
    </body>
    </html>
    """
    HTML(string=html_content).write_pdf("informe.pdf")

# Interfaz
st.set_page_config(page_title="Colcafé Profiler", page_icon="☕")
st.title("Generador de Perfiles Colcafé")
try:
    df = load_data()
    busqueda = st.text_input("Busca por nombre de producto o código SAP")
    if busqueda:
        resultados = df[df.apply(lambda r: busqueda.lower() in str(r).lower(), axis=1)]
        if not resultados.empty:
            seleccion = st.selectbox("Selecciona el producto exacto:", resultados['Nombre del producto'])
            fila = resultados[resultados['Nombre del producto'] == seleccion].iloc[0]
            if st.button("Generar PDF de Perfil"):
                generate_pdf(fila)
                with open("informe.pdf", "rb") as f:
                    st.download_button("Descargar Informe PDF", f, file_name=f"Perfil_{seleccion}.pdf")
        else:
            st.warning("No se encontraron productos.")
except Exception as e:
    st.error(f"Error al conectar con la base de datos: {e}")
