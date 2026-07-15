import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import streamlit as st

def _apply_dark_glass_theme(fig, title: str):
    """Internal helper to apply premium dark glass layout to Plotly figures."""
    fig.update_layout(
        title={
            'text': title,
            'y': 0.95,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top',
            'font': {'size': 16, 'color': '#f8fafc', 'family': 'Inter, sans-serif'}
        },
        paper_bgcolor='rgba(0, 0, 0, 0)',
        plot_bgcolor='rgba(0, 0, 0, 0)',
        font=dict(color='#94a3b8', family='Inter, sans-serif'),
        margin=dict(l=40, r=40, t=60, b=40),
        legend=dict(
            bgcolor='rgba(15, 23, 42, 0.6)',
            bordercolor='rgba(255, 255, 255, 0.08)',
            borderwidth=1,
            font=dict(color='#cbd5e1')
        ),
        xaxis=dict(
            gridcolor='rgba(255, 255, 255, 0.04)',
            linecolor='rgba(255, 255, 255, 0.08)',
            zeroline=False
        ),
        yaxis=dict(
            gridcolor='rgba(255, 255, 255, 0.04)',
            linecolor='rgba(255, 255, 255, 0.08)',
            zeroline=False
        )
    )
    return fig

def render_bar_chart(df: pd.DataFrame, x_col: str, y_col: str, title: str, color_hex: str = "#2563eb"):
    """Render a clean bar chart with customized single-color styling."""
    if df.empty:
        st.warning("No data available for chart.")
        return
        
    fig = px.bar(
        df, 
        x=x_col, 
        y=y_col,
        color_discrete_sequence=[color_hex]
    )
    fig.update_traces(
        marker_line_color='rgba(255,255,255,0.1)',
        marker_line_width=1,
        opacity=0.85
    )
    fig = _apply_dark_glass_theme(fig, title)
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

def render_pie_chart(df: pd.DataFrame, names_col: str, values_col: str, title: str):
    """Render a beautiful circular donut pie chart."""
    if df.empty:
        st.warning("No data available for chart.")
        return
        
    fig = px.pie(
        df, 
        names=names_col, 
        values=values_col,
        hole=0.45,
        color_discrete_sequence=px.colors.qualitative.Dark24
    )
    fig.update_traces(
        textposition='inside', 
        textinfo='percent+label',
        marker=dict(line=dict(color='rgba(255,255,255,0.1)', width=1.5))
    )
    fig = _apply_dark_glass_theme(fig, title)
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

def render_line_chart(df: pd.DataFrame, x_col: str, y_col: str, title: str, color_hex: str = "#14b8a6"):
    """Render a clean lines chart."""
    if df.empty:
        st.warning("No data available for chart.")
        return
        
    fig = px.line(df, x=x_col, y=y_col, color_discrete_sequence=[color_hex])
    fig.update_traces(line=dict(width=3), marker=dict(size=8, symbol="circle"))
    fig = _apply_dark_glass_theme(fig, title)
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

def render_area_chart(df: pd.DataFrame, x_col: str, y_col: str, title: str, color_hex: str = "#4f46e5"):
    """Render a beautiful area/fill chart."""
    if df.empty:
        st.warning("No data available for chart.")
        return
        
    fig = px.area(df, x=x_col, y=y_col, color_discrete_sequence=[color_hex])
    fig.update_traces(line=dict(width=2), fillcolor=f"rgba{tuple(list(int(color_hex.lstrip('#')[i:i+2], 16) for i in (0, 2, 4)) + [0.2])}")
    fig = _apply_dark_glass_theme(fig, title)
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
