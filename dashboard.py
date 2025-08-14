import streamlit as st 
import pandas as pd 
import plotly.graph_objects as go 

# Cargar datos (ajusta la ruta según la ubicación de tu archivo CSV)
df1 = pd.read_csv('REGISTRO DE ANALISIS DE FILTRO COF  - COF ACTUALIZADO.csv')  # Asegúrate de que este archivo esté en la misma carpeta que dashboard.py
# Configurar la página de Streamlit
# Convert 'PROMEDIO' y 'PESO' to numeric
df1['PROMEDIO'] = pd.to_numeric(df1['PROMEDIO'], errors='coerce')
df1['PESO(gr)'] = pd.to_numeric(df1['PESO(gr)'], errors='coerce')
# Convert 'FECHA DE MUESTREO' to datetime, specifying the dayfirst argument
df1['FECHA DE MUESTREO'] = pd.to_datetime(df1['FECHA DE MUESTREO'], dayfirst=True, errors='coerce') # Added dayfirst=True and errors='coerce'

st.title("Dashboard de Espesor por Flota y Camión")
st.write("Selecciona una flota o camión para visualizar el espesor a lo largo del tiempo.")

# Obtener flotas y camiones únicos
truck_models = df1['FLOTA'].unique()

# Crear el gráfico
fig = go.Figure()

# Añadir trazas para cada combinación de flota y camión
for model in truck_models:
    truck_names = df1[df1['FLOTA'] == model]['EQUIPO'].unique()
    for truck in truck_names:
        truck_data = df1[(df1['FLOTA'] == model) & (df1['EQUIPO'] == truck)]
        fig.add_trace(
            go.Scatter(
                x=truck_data['FECHA DE MUESTREO'],
                y=truck_data['PROMEDIO'],
                mode='lines',
                name=f'{truck} ({model})',
                visible=False  # Todas las trazas ocultas inicialmente
            )
        )

# Crear botones para seleccionar flotas
fleet_buttons = [
    {'label': 'Todas las Flotas', 'method': 'update', 'args': [{'visible': [True] * len(fig.data)}, {'title': 'Todas las Flotas'}]}
]
for model in truck_models:
    visibility = [(trace.name.endswith(f'({model})')) for trace in fig.data]
    fleet_buttons.append(
        {'label': model, 'method': 'update', 'args': [{'visible': visibility}, {'title': f'Flota: {model}'}]}
    )

# Crear botones para camiones
truck_buttons = [
    {'label': 'Todos los Camiones', 'method': 'update', 'args': [{'visible': [True] * len(fig.data)}, {'title': 'Todos los Camiones'}]}
]
for model in truck_models:
    truck_names = df1[df1['FLOTA'] == model]['EQUIPO'].unique()
    for truck in truck_names:
        visibility = [(trace.name == f'{truck} ({model})') for trace in fig.data]
        truck_buttons.append(
            {'label': truck, 'method': 'update', 'args': [{'visible': visibility}, {'title': f'Camión: {truck} ({model})'}]}
        )

# Añadir menús desplegables
fig.update_layout(
    updatemenus=[
        dict(
            active=0,
            buttons=fleet_buttons,
            direction="down",
            pad={"r": 10, "t": 10},
            showactive=True,
            x=0.25,
            xanchor="left",
            y=1.2,
            yanchor="top"
        ),
        dict(
            active=0,
            buttons=truck_buttons,
            direction="down",
            pad={"r": 10, "t": 10},
            showactive=True,
            x=0.4,
            xanchor="left",
            y=1.2,
            yanchor="top"
        ),
    ],
    title_text="ESPESOR(mm) VS FECHA",
    xaxis_title_text="FECHA DE MUESTREO",
    yaxis_title_text="ESPESOR(mm)"
)

# Mostrar el gráfico en Streamlit
st.plotly_chart(fig, use_container_width=True)

# Opcional: Añadir más interactividad con widgets de Streamlit
st.subheader("Filtros Adicionales")
selected_fleet = st.selectbox("Seleccionar Flota", options=['Todas'] + list(truck_models))
if selected_fleet != 'Todas':
    truck_options = df1[df1['FLOTA'] == selected_fleet]['EQUIPO'].unique()
    selected_truck = st.selectbox("Seleccionar Camión", options=['Todos'] + list(truck_options))
else:
    selected_truck = st.selectbox("Seleccionar Camión", options=['Todos'] + list(df1['EQUIPO'].unique()))

# Mostrar datos filtrados (opcional)
if selected_fleet != 'Todas' and selected_truck != 'Todos':
    filtered_data = df1[(df1['FLOTA'] == selected_fleet) & (df1['EQUIPO'] == selected_truck)]
    st.write("Datos filtrados:")
    st.dataframe(filtered_data)