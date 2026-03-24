"""********************************************************************************************************************************************************
 * FILE          :  index.py
 * ROLE          :  Main entry point and URL router for the Dash web application
 * VERSION       :  2024 Refactor from Victor Matalonga (Original: June 2022 from Imen L’Hocine Mecerrem)
 ********************************************************************************************************************************************************"""


import dash_core_components as dcc
import dash_html_components as html
import dash_bootstrap_components as dbc
from dash.dependencies import Output, Input

# Local imports
from pages import mydashapp, presentation
from connexion.init_conn import app

# --- Main Application Layout ---
app.layout = html.Div([
    # URL tracker (does not render anything)
    dcc.Location(id='url', refresh=False),
    dbc.NavbarSimple(id='navdbc', children=[
                        dbc.NavItem(dbc.NavLink("À propos", id="desc",href="/pages/presentation")),
                        dbc.NavItem(dbc.NavLink("dashboard",id='dashb', href="/pages/mydashapp")),
                        # Dépôt GitHub de Victor Matalonga
                        dbc.NavItem(dbc.NavLink("code source",id='source', href="https://github.com/silvmad/IED-L2-observatoire-de-la-haine-en-ligne")),


                    ],
                    brand="Online Hate Detection",
                    brand_href="mydashapp.py",
                    brand_style={"font-size":"300%", "color": "white"},
                    color="dark",
                    dark=True,
                ),
    html.Div(id='page-content')
])

# --- Routing Callback ---

@app.callback(
    Output('page-content', 'children'),
    Input('url', 'pathname')
)
def display_page(pathname):
    if pathname == '/pages/mydashapp':
        return mydashapp.layout
    elif pathname == '/pages/presentation':
        return presentation.layout
    else:
        return mydashapp.layout


if __name__ == '__main__':
    app.run_server(debug=True)
