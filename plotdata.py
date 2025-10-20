import matplotlib
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import matplotlib.patches as mpatches
from matplotlib.table import Table
import seaborn as sns
import pandas as pd
from matplotlib.patches import Circle
import numpy as np
import io

matplotlib.use('Agg')

discretion = "Not financial advice. There is no guarantee of future returns. Investing is extremely risky. Every investment decision must be made at your own discretion."

# Helper for drawing our stock data tables for buy and sell signals
def draw_signal_data_table(data, title):
    dark_red = '#bf4045'
    dark_green = '#2f9e4f'
    gold = '#ffbb00'
    blue = '#0095ff'

    if 'Buy' in title:
        face_color = dark_green
    else:
        face_color = dark_red

    if 'Pre' in title:
        pre_color = gold
    else:
        pre_color = blue

    # Create a DataFrame
    df = pd.DataFrame(data, columns=["Metric", "Value"])

    # Plot the DataFrame as a table with a title
    fig, ax = plt.subplots(figsize=(9, 9))  # Adjust size to be more square
    ax.axis('off')
    fig.patch.set_facecolor('#171717')
    ax.set_facecolor('#171717')

    # Add the title
    plt.title(title, fontsize=14, fontweight='bold', color='white', pad=20)

    # Create table
    table = Table(ax, bbox=[0, 0, 1, 1])
    
    for i, (metric, value) in enumerate(data):
        table.add_cell(i, 0, width=0.5, height=0.1, text=metric, loc='center', facecolor='#202020', edgecolor='white')
        table.add_cell(i, 1, width=0.5, height=0.1, text=value, loc='center', facecolor='#202020', edgecolor='white')

    # Add the table to the axes
    ax.add_table(table)

    # Adjust font color
    table.auto_set_font_size(False)
    table.set_fontsize(12)
    for key, cell in table.get_celld().items():
        cell.set_text_props(color='white')

    #pre_circle = Circle((0.06, 0.94), 0.02, transform=fig.transFigure, color=pre_color, zorder=10)
    circle = Circle((0.94, 0.94), 0.02, transform=fig.transFigure, color=face_color, zorder=10)
    fig.patches.append(circle)
    #fig.patches.append(pre_circle)
    plt.tight_layout(pad=6)

    add_footer(fig, discretion)

    # Create an in-memory buffer
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png')
    plt.close()
    
    # Seek to the start of the buffer
    buffer.seek(0)
    
    return buffer

# Helper for drawing our historical averages box plots
def draw_historical_box_plots(ticker, day_one, day_five, day_twenty, todays_change, big_move_counter, averages, classification, date, streak = 0):
    dark_gray = '#171717'
    dark_red = '#8b444e'
    dark_green = '#35764e'
    medium_red = '#bf4045'
    medium_green = '#2f9e4f'
    bright_red = '#f63538'
    bright_green = '#30cc5a'
    flat_gray = '#414554'

    # Combine the lists into a single list of lists
    x_axis_data = [day_one, day_five, day_twenty]

    if todays_change > 0:
        color = "Green"
        todays_change = f'+{todays_change:.2f}%'
    else:
        color = "Red"
        todays_change = f'{todays_change:.2f}%'

    # Create a figure and axis
    fig, ax = plt.subplots()

    # Set the background color
    fig.patch.set_facecolor(dark_gray)
    ax.set_facecolor(dark_gray)

    meanprops = dict(marker='s', markerfacecolor='yellow', markeredgecolor='black', markersize=5)

    # Create the box and whisker plot
    box = ax.boxplot(x_axis_data, vert=True, patch_artist=True,
                    medianprops=dict(color='yellow'), whiskerprops=dict(color='white'), capprops=dict(color='white'), 
                    boxprops=dict(color='white'), flierprops=dict(markeredgecolor='white'), showmeans=True, meanprops=meanprops)

    # Set the title and labels
    if classification == "Big Mover":
        ax.set_title(f'Historical % Changes After Big {color} Move for ${ticker}', color='white')
        ax.set_xlabel(f'Number of Trading Days After Big {color} Move', color='white', labelpad=7)
    elif classification == "Five Day Trend":
        ax.set_title(f'Historical % Changes After 5+ Straight {color} Days for ${ticker}', color='white')
        ax.set_xlabel(f'Number of Trading Days After 5+ Straight {color} Days', color='white', labelpad=7)
    ax.set_ylabel('% Change', color='white')

    # Set the x-axis tick labels
    ax.set_xticklabels(['Day 1', 'Day 5', 'Day 20'], color='white')
    ax.tick_params(axis='both', colors='white')

    # Set the grid lines and borders
    ax.yaxis.grid(True, linestyle=':', color='gray', alpha=0.5)
    ax.xaxis.grid(True, linestyle=':', color='gray', alpha=0.5)
    ax.spines['top'].set_color('gray')
    ax.spines['bottom'].set_color('gray')
    ax.spines['left'].set_color('gray')
    ax.spines['right'].set_color('gray')

    # Create custom legend handles
    mean_marker = mlines.Line2D([], [], color='yellow', marker='s', linestyle='None', markersize=7, label='Mean')
    median_line = mlines.Line2D([], [], color='yellow', linestyle='-', label='Median')
    today_move_patch = mpatches.Patch(color='none', label=f"Today's Move: {todays_change}")
    num_data_points_patch = mpatches.Patch(color='none', label=f"# of Data Points: {big_move_counter}")
    date_patch = mpatches.Patch(color='none', label=f"Date: {date}")

    if streak != 0:
        streak_patch = mpatches.Patch(color='none', label=f"{color} Day Streak: {streak}")
        # Add a legend
        ax.legend(handles=[mean_marker, median_line, today_move_patch, num_data_points_patch, streak_patch, date_patch],
            loc='upper left', facecolor=dark_gray, edgecolor='white', labelcolor='white')
    else:
        # Add a legend
        ax.legend(handles=[mean_marker, median_line, today_move_patch, num_data_points_patch, date_patch],
            loc='upper left', facecolor=dark_gray, edgecolor='white', labelcolor='white')

    # Dynamically set the y-axis limits based on the data
    all_data = day_one + day_five + day_twenty
    y_min = min(all_data)
    y_max = max(all_data)
    # Calculate the adjustment (10% of the range)
    adjustment = 0.1 * (y_max - y_min)
    # Set the new y-axis limits
    ax.set_ylim([y_min - adjustment, y_max + adjustment])

    # Change the box colors
    for index in range(len(box['boxes'])):
        avg = averages[index]
        # flat
        if avg > -0.2 and avg < 0.2:
            list(box['boxes'])[index].set_facecolor(flat_gray)
        # reds
        elif avg <= -0.2 and avg > -1:
            list(box['boxes'])[index].set_facecolor(dark_red)
        elif avg <= -1 and avg > -2:
            list(box['boxes'])[index].set_facecolor(medium_red)
        elif avg <= -2:
            list(box['boxes'])[index].set_facecolor(bright_red)
        # greens
        elif avg >= 0.2 and avg < 1:
            list(box['boxes'])[index].set_facecolor(dark_green)
        elif avg >= 1 and avg < 2:
            list(box['boxes'])[index].set_facecolor(medium_green)
        elif avg >= 2:
            list(box['boxes'])[index].set_facecolor(bright_green)

    # Display the average value within the chart
    for i, data in enumerate(x_axis_data, start=1):
        mean_val = np.mean(data)
        if mean_val > 0:
            mean_val = f'+{mean_val:.2f}%'
        elif mean_val < 0:
            mean_val = f'{mean_val:.2f}%'
        else:
            mean_val = '0.00%'
        ax.text(i, y_min - adjustment / 1.1, mean_val, ha='center', va='bottom', color='white')  # Display average value

    fig.set_figheight(9)
    fig.set_figwidth(8)

    add_footer(fig, discretion)

    # Create an in-memory buffer
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png')
    plt.close()
    
    # Seek to the start of the buffer
    buffer.seek(0)
    
    return buffer

# Helper for drawing our historical averages box plots
def draw_day_in_history_swarmplots(x_axis_data, day, day_counter, year):
    dark_gray = '#171717'
    dark_red = '#8a0000'
    dark_green = '#098a00'
    labels = ['SPX', 'IXIC', 'DJI', 'RUT']
    
    # Prepare data for the swarm plot
    data = []
    for label, sublist in zip(labels, x_axis_data):
        for value in sublist:
            color = dark_green if value > 0 else dark_red
            data.append({'Index': label, 'Value': value, 'Color': color})

    # Convert data to DataFrame
    df = pd.DataFrame(data)

    # Create a figure and axis
    fig, ax = plt.subplots()

    # Set the background color
    fig.patch.set_facecolor(dark_gray)
    ax.set_facecolor(dark_gray)

    # Create the swarm plot
    sns.swarmplot(x='Index', y='Value', data=df, hue='Color', palette={dark_green: dark_green, dark_red: dark_red}, size=7, dodge=False)

    # Remove the legend for colors
    ax.legend_.remove()

    # Set the title and labels
    ax.set_title(f'Average Index Returns on Day {day} since {year}', color='white')
    ax.set_xlabel('Index', color='white')
    ax.set_ylabel('% Change', color='white')

    # Set the x-axis tick labels
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, color='white')
    ax.tick_params(axis='both', colors='white')

    # Set the grid lines and borders
    ax.yaxis.grid(True, linestyle=':', color='gray', alpha=0.5)
    ax.xaxis.grid(True, linestyle=':', color='gray', alpha=0.5)
    ax.spines['top'].set_color('gray')
    ax.spines['bottom'].set_color('gray')
    ax.spines['left'].set_color('gray')
    ax.spines['right'].set_color('gray')

    # Add the text to the legend
    #plt.text(0.03, 0.97, f"# of Data Points: {day_counter}", transform=plt.gca().transAxes,
    #        fontsize=11, verticalalignment='top', horizontalalignment='left', color='white')

    # Dynamically set the y-axis limits based on the data
    y_min = df['Value'].min()
    y_max = df['Value'].max()
    # Calculate the adjustment (10% of the range)
    adjustment = 0.1 * (y_max - y_min)
    # Set the new y-axis limits
    ax.set_ylim([y_min - adjustment, y_max + adjustment])

    # Display the average value within the chart
    for i, sublist in enumerate(x_axis_data):
        mean_val = np.mean(sublist)
        if mean_val > 0:
            mean_val = f'+{mean_val:.2f}%'
        elif mean_val < 0:
            mean_val = f'{mean_val:.2f}%'
        else:
            mean_val = '0.00%'
        ax.text(i, y_min - adjustment / 1.1, mean_val, ha='center', va='bottom', color='white')  # Display average value

    fig.set_figheight(9)
    fig.set_figwidth(8)

    add_footer(fig, discretion)

    # Create an in-memory buffer
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png')
    plt.close()
    
    # Seek to the start of the buffer
    buffer.seek(0)
    
    return buffer

def add_footer(fig, text):
    fig.text(
        0.5,                      # x-coordinate (centered horizontally)
        0.02,                     # y-coordinate (bottom of the figure)
        text,                     # the text to add
        ha='center',              # horizontal alignment
        va='bottom',              # vertical alignment
        fontsize=7,               # very small font size
        color='white'             # white text
    )