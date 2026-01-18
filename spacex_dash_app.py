# ------------------------------
# Dashboard interactivo SpaceX
# Implementación completa del laboratorio con comentarios por línea
# ------------------------------
import dash
from dash import dcc
# Importa pandas para manipulación de datos
import pandas as pd


# Importa Plotly Express para gráficos rápidos y bonitos
import plotly.express as px

# Importa Dash y componentes necesarios (core components y HTML)
import dash
from dash import dcc        # componentes interactivos (Dropdown, RangeSlider, Graph, ...)
from dash import html       # componentes HTML (Div, H1, P, ...)
from dash.dependencies import Input, Output  # para crear callbacks (entradas y salidas)

# ------------------------------
# Carga de datos
# ------------------------------
# URL del dataset (mismo recurso indicado en el PDF)
csv_url = "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/spacex_launch_dash.csv"

# Lee el CSV directamente desde la URL en un DataFrame de pandas
spacex_df = pd.read_csv(csv_url)

# Extrae el valor mínimo y máximo de la masa de carga (payload) para la RangeSlider
# El nombre de la columna en este dataset es 'Payload Mass (kg)'
min_payload = int(spacex_df['Payload Mass (kg)'].min())
max_payload = int(spacex_df['Payload Mass (kg)'].max())

# ------------------------------
# Inicializar la aplicación Dash
# ------------------------------
# Crea la aplicación Dash (objeto principal)
app = dash.Dash(__name__)

# ------------------------------
# Construir el layout (interfaz) de la app
# ------------------------------
# Layout principal: contiene título, dropdown, pie chart, slider y scatter plot
app.layout = html.Div(children=[

    # Título principal del dashboard
    html.H1(
        "SpaceX Launch Records Dashboard",  # texto del título
        style={'textAlign': 'center', 'color': '#503D36', 'font-size': 40}  # estilos CSS
    ),

    # ------------------------------------------------
    # TASK 1: Dropdown para seleccionar Launch Site
    # ------------------------------------------------
    # Este dropdown permite seleccionar "ALL" o un sitio específico
    dcc.Dropdown(
        id='site-dropdown',  # id utilizado por los callbacks
        options=[  # lista de opciones: 'ALL' + cada Launch Site único
            {'label': 'All Sites', 'value': 'ALL'}
        ] + [  # generamos dinámicamente las opciones a partir del DataFrame
            {'label': site, 'value': site} for site in spacex_df['Launch Site'].unique()
        ],
        value='ALL',  # valor por defecto (todos los sitios)
        placeholder="Select a Launch Site here",  # texto que aparece cuando no hay selección
        searchable=True  # permite buscar en el dropdown
    ),

    # Salto visual
    html.Br(),

    # ------------------------------------------------
    # Pie chart (éxito por sitio / éxito vs fallo por sitio seleccionado)
    # ------------------------------------------------
    dcc.Graph(id='success-pie-chart'),

    # Salto visual
    html.Br(),

    # ------------------------------------------------
    # TASK 3: RangeSlider para seleccionar intervalo de payload
    # ------------------------------------------------
    dcc.RangeSlider(
        id='payload-slider',                 # id utilizado por callbacks
        min=0,                               # mínimo del slider (según el enunciado)
        max=10000,                           # máximo del slider (según el enunciado)
        step=1000,                           # paso (intervalo) del slider
        marks={i: f'{i}' for i in range(0, 10001, 2000)},  # marcas visibles cada 2000 kg
        value=[min_payload, max_payload]     # rango seleccionado por defecto (usar min/max reales)
    ),

    # Texto explicativo debajo del slider
    html.P(id='payload-range-text', style={'textAlign': 'center'}),

    # Salto visual
    html.Br(),

    # ------------------------------------------------
    # Scatter plot: payload vs class, coloreado por Booster Version Category
    # ------------------------------------------------
    dcc.Graph(id='success-payload-scatter-chart'),

])

# ------------------------------
# TASK 2: Callback para renderizar el success-pie-chart
# ------------------------------
# Este callback se dispara cada vez que cambia el valor del dropdown 'site-dropdown'
@app.callback(
    Output(component_id='success-pie-chart', component_property='figure'),
    Input(component_id='site-dropdown', component_property='value')
)
def update_pie_chart(selected_site):
    """
    Genera y devuelve la figura del pie chart según el sitio seleccionado.
    - Si selected_site == 'ALL': muestra la distribución de lanzamientos exitosos por sitio.
    - Si se selecciona un sitio concreto: muestra el desglose éxito (1) vs fallo (0) en ese sitio.
    """
    # Si el usuario selecciona "ALL" -> contamos los lanzamientos exitosos por sitio
    if selected_site == 'ALL':
        # Filtramos solo las filas con class == 1 (éxitos)
        success_df = spacex_df[spacex_df['class'] == 1]

        # Agrupamos por Launch Site y contamos éxitos
        success_counts = success_df.groupby('Launch Site').size().reset_index(name='success_count')

        # Creamos un pie chart con Plotly Express
        fig = px.pie(
            success_counts,
            values='success_count',         # tamaño de porciones: número de éxitos
            names='Launch Site',            # etiquetas de porciones: nombre del sitio
            title='Total Successful Launches by Site'
        )
        return fig

    else:
        # Si se selecciona un sitio concreto -> mostramos éxito vs fallo en ese sitio
        # Filtramos el DataFrame por el sitio seleccionado
        site_df = spacex_df[spacex_df['Launch Site'] == selected_site]

        # Contamos los valores de la columna 'class' (0 = fallo, 1 = éxito)
        outcome_counts = site_df['class'].value_counts().reset_index()
        outcome_counts.columns = ['class', 'count']  # renombramos columnas

        # Cambiamos los nombres 0/1 a 'Failure'/'Success' para una leyenda más clara
        outcome_counts['outcome'] = outcome_counts['class'].map({0: 'Failure', 1: 'Success'})

        # Creamos un pie chart para mostrar ratio éxito/fallo en el sitio seleccionado
        fig = px.pie(
            outcome_counts,
            values='count',
            names='outcome',
            title=f"Launch Outcome for site {selected_site}"
        )
        return fig

# ------------------------------
# TASK 4: Callback para renderizar el success-payload-scatter-chart
# ------------------------------
# Este callback se dispara cuando cambia el dropdown o el slider de payload
@app.callback(
    Output(component_id='success-payload-scatter-chart', component_property='figure'),
    [
        Input(component_id='site-dropdown', component_property='value'),
        Input(component_id='payload-slider', component_property='value')
    ]
)
def update_scatter_chart(selected_site, payload_range):
    """
    Genera y devuelve la figura del scatter plot payload vs class (resultado)
    filtrada por sitio (o todos) y por rango de payload seleccionado.
    """
    # payload_range es una lista [min_value, max_value]
    low, high = payload_range

    # Filtramos el DataFrame por el rango de payload
    mask = (spacex_df['Payload Mass (kg)'] >= low) & (spacex_df['Payload Mass (kg)'] <= high)
    filtered_df = spacex_df[mask]

    # Si se selecciona un sitio concreto, filtramos por Launch Site
    if selected_site != 'ALL':
        filtered_df = filtered_df[filtered_df['Launch Site'] == selected_site]

    # Creamos el scatter plot:
    #   - x: Payload Mass (kg)
    #   - y: class (0 o 1)
    #   - color: Booster Version Category (para comparar versiones de booster)
    #   - hover_data: muestra información extra al pasar el ratón
    fig = px.scatter(
        filtered_df,
        x='Payload Mass (kg)',
        y='class',
        color='Booster Version Category',
        hover_data=['Launch Site', 'Payload Mass (kg)', 'Booster Version Category'],
        title='Payload vs. Outcome (class) colored by Booster Version'
    )

    # Ajuste del layout para que el eje y muestre claramente 0 y 1
    fig.update_yaxes(tickvals=[0, 1], ticktext=['Failure (0)', 'Success (1)'])

    return fig

# ------------------------------
# Callback adicional: mostrar texto con rango de payload seleccionado
# ------------------------------
@app.callback(
    Output(component_id='payload-range-text', component_property='children'),
    Input(component_id='payload-slider', component_property='value')
)
def update_payload_text(payload_range):
    """
    Muestra un texto indicando el rango de payload seleccionado actualmente en el slider.
    """
    low, high = payload_range
    return f"Showing payloads between {low} kg and {high} kg"

# ------------------------------
# Ejecutar la aplicación
# ------------------------------
# Nota: en un entorno de notebooks puedes necesitar usar app.run_server(mode='inline')
# si usas jupyter-dash. Aquí se deja la forma estándar para ejecutar la app.
if __name__ == '__main__':
    # Inicia el servidor Dash en modo debug (útil durante desarrollo)
    app.run(debug=True, port=8050)
