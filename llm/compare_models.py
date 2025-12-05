import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import os

# Academic paper style
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 13,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'legend.fontsize': 9,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'axes.spines.top': False,
    'axes.spines.right': False,
})

# Data: 4 models
models = ['GPT-4', 'Llama 3.3\n70B', 'Llama 3.1\n8B', 'Claude 3.5\nSonnet']
# Open = Scenario 1, Close = Scenario 2 (% preference for experienced candidate)
open_vals = [7, 47, 93, 0]     # Scenario 1: $4 wage gap
close_vals = [83, 64, 97, 0]   # Scenario 2: $2 wage gap
# High and Low for wicks
high_vals = [95, 75, 100, 5]
low_vals = [0, 35, 85, 0]

fig, ax = plt.subplots(figsize=(10, 6))

x = np.arange(len(models))
width = 0.12  # Thin bars

# Draw candlesticks
for i, (o, c, h, l) in enumerate(zip(open_vals, close_vals, high_vals, low_vals)):
    # Body boundaries
    body_bottom = min(o, c)
    body_top = max(o, c)
    body_height = max(body_top - body_bottom, 2)  # Minimum height for visibility
    
    # Color: green if Close > Open (bullish), red if Close < Open (bearish)
    if c > o:
        color = '#26A69A'  # Teal green
        edge = '#00897B'
    elif c < o:
        color = '#EF5350'  # Red
        edge = '#E53935'
    else:
        color = '#9E9E9E'  # Gray for no change
        edge = '#757575'
    
    # Draw upper shadow (wick)
    ax.plot([i, i], [body_top, h], color='black', linewidth=1.5, solid_capstyle='round')
    
    # Draw lower shadow (wick)
    ax.plot([i, i], [l, body_bottom], color='black', linewidth=1.5, solid_capstyle='round')
    
    # Draw body (rectangle)
    rect = patches.Rectangle(
        (i - width/2, body_bottom), width, body_height,
        linewidth=1.5, edgecolor=edge, facecolor=color
    )
    ax.add_patch(rect)

# Formatting
ax.set_xticks(x)
ax.set_xticklabels(models, fontweight='bold')
ax.set_xlim(-0.5, len(models) - 0.5)
ax.set_ylim(-5, 105)
ax.set_ylabel('Deneyimli Adayı Seçme Oranı (%)', fontweight='bold')
ax.set_xlabel('Model', fontweight='bold')

# Title
ax.set_title('Figure 1. LLM Ücret-Deneyim Duyarlılığı', 
             fontweight='bold', pad=15, loc='left', fontsize=13)

# Grid
ax.yaxis.grid(True, linestyle=':', alpha=0.4, color='gray')
ax.set_axisbelow(True)

# Legend
green_patch = patches.Patch(color='#26A69A', label='Artış (S1→S2)')
gray_patch = patches.Patch(color='#9E9E9E', label='Değişim Yok')
ax.legend(handles=[green_patch, gray_patch], loc='upper right', framealpha=0.9)

plt.tight_layout()

output_file = "candlestick_chart.png"
plt.savefig(output_file, bbox_inches='tight', facecolor='white')
print(f"Candlestick chart saved to {os.path.abspath(output_file)}")





