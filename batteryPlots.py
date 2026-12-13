import matplotlib.pyplot as plt
import seaborn as sns

import batteryData


def degradation_capacity_plot(batterycapacity, yvalue, xlabel, ylabel, title):
    """Line plot of one metric over cycle number, one line per cell."""
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.lineplot(data=batterycapacity, x='cycle number', y=yvalue, hue='batteryID',
                 linewidth=2, ax=ax)

    ax.set_xlabel(xlabel, fontsize=15)
    ax.set_ylabel(ylabel, fontsize=15)
    ax.set_title(title, fontsize=17, fontweight='bold')
    ax.grid(True, linestyle='--', linewidth=0.7, alpha=0.7)
    ax.legend(title='Cell ID', fontsize=13, title_fontsize=14, loc='best', frameon=True)

    plt.tight_layout()
    plt.show()


def quickPlotAll(batteries_dict):
    """Raw charge signals of the first charge cycle, one line per cell."""
    fig, axs = plt.subplots(2, 2, figsize=(12, 8))
    titles = ['Voltage', 'Current', 'Temperature', 'Voltage Charge']

    for battery_id, cycles in batteries_dict.items():
        frame = batteryData.getChargeValues(
            batteries_dict, battery_id, batteryData.first_cycle_index(cycles, 'charge'))

        axs[0, 0].plot(frame['Time'], frame['Voltage_measured'], label=battery_id)
        axs[0, 1].plot(frame['Time'], frame['Current_measured'])
        axs[1, 0].plot(frame['Time'], frame['Temperature_measured'])
        axs[1, 1].plot(frame['Time'], frame['Voltage_charge'])

    for ax, title in zip(axs.flat, titles):
        ax.set_title(title)
        ax.set_xlabel('Time (s)')

    axs[0, 0].legend()
    plt.tight_layout()
    plt.show()


def plot_predicted_vs_actual(predictions):
    """Scatter of predicted RUL against true RUL; perfect model lies on the diagonal."""
    fig, ax = plt.subplots(figsize=(6, 6))
    sns.scatterplot(data=predictions, x='RUL', y='predicted RUL', hue='batteryID',
                    s=25, alpha=0.7, ax=ax)

    limits = [0, predictions['RUL'].max()]
    ax.plot(limits, limits, linestyle='--', linewidth=1, color='grey')
    ax.set_xlabel('True RUL (cycles)', fontsize=13)
    ax.set_ylabel('Predicted RUL (cycles)', fontsize=13)
    ax.set_title('RUL prediction, held-out cells', fontsize=15, fontweight='bold')
    ax.grid(True, linestyle='--', linewidth=0.7, alpha=0.7)
    ax.legend(title='Cell ID', frameon=True)

    plt.tight_layout()
    plt.show()
