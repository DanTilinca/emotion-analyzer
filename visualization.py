import plotly.graph_objects as go
from typing import Dict

# Harmonized color palette for Plutchik's basic emotions
EMOTION_COLORS = {
    "Joy": "#FFC107",          # Amber / Gold
    "Trust": "#00BCD4",        # Teal / Cyan
    "Fear": "#9C27B0",         # Purple / Amethyst
    "Surprise": "#FF5722",     # Coral / Orange-Red
    "Sadness": "#2196F3",      # Blue / Sky
    "Disgust": "#4CAF50",      # Green / Sage
    "Anger": "#F44336",        # Red / Crimson
    "Anticipation": "#FF9800"  # Orange / Golden
}

def create_emotion_chart(percentages: Dict[str, float], text_color: str = "#262730") -> go.Figure:
    """
    Creates a premium horizontal bar chart showing the percentage score of emotions.
    
    Args:
        percentages (dict): Dict of emotion names and their percentage scores.
        text_color (str): Font color for labels to match Streamlit theme.
        
    Returns:
        plotly.graph_objects.Figure: The styled bar chart figure.
    """
    # Sort them in ascending order of score so that the highest is at the top of the horizontal chart.
    sorted_emotions = sorted(percentages.items(), key=lambda x: x[1])
    
    emotions = [k.capitalize() for k, _ in sorted_emotions]
    values = [v for _, v in sorted_emotions]
    
    # Map colors to the sorted keys
    colors = [EMOTION_COLORS.get(key.capitalize(), "#90A4AE") for key, _ in sorted_emotions]
    
    # Construct the Plotly Bar chart
    fig = go.Figure(go.Bar(
        x=values,
        y=emotions,
        orientation="h",
        marker=dict(
            color=colors,
            line=dict(width=0),
        ),
        text=[f"{v:.1f}%" if v > 0 else "0.0%" for v in values],
        textposition="inside",
        insidetextanchor="middle",
        textfont=dict(
            family="Plus Jakarta Sans, system-ui, sans-serif",
            size=12,
            weight="bold"
        ),
        hoverinfo="x+y",
        hovertemplate="<b>%{y}</b><br>Score: %{x:.1f}%<extra></extra>"
    ))
    
    # Modern, minimalist layout styling
    fig.update_layout(
        xaxis=dict(
            range=[0, 100],  # Centered inside labels, full width scale
            showgrid=False,
            showline=False,
            zeroline=False,
            showticklabels=False
        ),
        yaxis=dict(
            showgrid=False,
            showline=False,
            zeroline=False,
            tickfont=dict(
                size=13,
                color=text_color,
                family="Inter, system-ui, sans-serif"
            )
        ),
        paper_bgcolor="rgba(0,0,0,0)",  # Transparent background
        plot_bgcolor="rgba(0,0,0,0)",   # Transparent plot area
        margin=dict(l=10, r=40, t=10, b=10),
        height=350,
        font=dict(
            family="Inter, system-ui, sans-serif",
            size=12,
            color=text_color
        ),
        showlegend=False,
        dragmode=False  # Disable drag interactions for dashboard feel
    )
    
    return fig
