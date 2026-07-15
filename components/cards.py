import streamlit as st

def render_kpi_card(title: str, value: str, icon: str, gradient_class: str, trend: str = None):
    """
    Renders a premium glassmorphic KPI card.
    
    Parameters:
    - title: Metric heading text
    - value: The main number/stat to display
    - icon: Emoji or icon representation
    - gradient_class: 'text-gradient-blue', 'text-gradient-teal', 'text-gradient-purple', or 'text-gradient-amber'
    - trend: Optional small subtext explaining change (e.g. "+5% this month")
    """
    trend_html = f"<div style='font-size: 0.85rem; color: #10b981; margin-top: 4px;'>{trend}</div>" if trend else ""
    
    card_html = f"""
    <div class="kpi-card">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
            <span style="font-size: 0.9rem; font-weight: 500; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.05em;">{title}</span>
            <span style="font-size: 1.5rem;">{icon}</span>
        </div>
        <div>
            <h2 class="{gradient_class}" style="margin: 0; font-size: 2.2rem; font-weight: 800; letter-spacing: -0.03em; line-height: 1;">{value}</h2>
            {trend_html}
        </div>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)

def render_welcome_card(user_name: str, role: str):
    """Renders a sleek welcome banner card."""
    card_html = f"""
    <div class="glass-card" style="background: linear-gradient(135deg, rgba(37, 99, 235, 0.15), rgba(79, 70, 229, 0.15)) !important; border: 1px solid rgba(37, 99, 235, 0.2) !important;">
        <h1 style="margin: 0 0 8px 0; font-size: 2rem; font-weight: 800; background: linear-gradient(135deg, #3b82f6, #14b8a6); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            Welcome back, {user_name}! 👋
        </h1>
        <p style="margin: 0; color: #cbd5e1; font-size: 1.05rem;">
            You are logged in as <strong style="color: #14b8a6;">{role}</strong>. Here is a summary of the Smart Campus operations today.
        </p>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)

def render_quick_action_card(title: str, description: str, emoji: str):
    """Renders a small card indicating a quick action category."""
    card_html = f"""
    <div style="background: rgba(30, 41, 59, 0.4); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 12px; padding: 16px; transition: all 0.2s ease-in-out; height: 100%;">
        <div style="font-size: 1.8rem; margin-bottom: 8px;">{emoji}</div>
        <h4 style="margin: 0 0 4px 0; color: #f8fafc; font-size: 1.1rem; font-weight: 600;">{title}</h4>
        <p style="margin: 0; color: #94a3b8; font-size: 0.85rem; line-height: 1.4;">{description}</p>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)
