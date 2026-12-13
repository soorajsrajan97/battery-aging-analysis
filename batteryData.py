import pandas as pd

SIGNALS = ['Time', 'Voltage_measured', 'Current_measured', 'Temperature_measured']


def getAllBatteryCapacities(batteries_dict):
    """One row per discharge cycle: cycle number, capacity, batteryID."""
    rows = []
    for battery_id, cycles in batteries_dict.items():
        discharges = [cycle for cycle in cycles if cycle['cycle_type'] == 'discharge']
        for number, cycle in enumerate(discharges, start=1):
            rows.append({
                'cycle number': number,
                'capacity': float(cycle['data']['Capacity'][0]),
                'batteryID': battery_id,
            })
    return pd.DataFrame(rows)


def add_soh(df):
    """State of Health in % of the first measured discharge capacity."""
    df = df.copy()
    df['Q0'] = df.groupby('batteryID')['capacity'].transform('first')
    df['SOH'] = df['capacity'] / df['Q0'] * 100
    return df


def add_rul(df, eol_threshold):
    """Remaining useful life in cycles until SOH first drops below the threshold.

    RUL is clipped at 0: once a cell is past end of life there is nothing left
    to predict. A cell that never reaches the threshold gets NaN, because its
    end of life is unknown and any number would be invented.
    """
    df = df.sort_values(['batteryID', 'cycle number']).copy()

    below = df['SOH'] < eol_threshold
    n_eol = df['cycle number'].where(below).groupby(df['batteryID']).transform('min')

    df['RUL'] = (n_eol - df['cycle number']).clip(lower=0)
    return df


def first_cycle_index(cycles, cycle_type):
    """Index of the first cycle of the given type, e.g. the first charge."""
    return next(i for i, cycle in enumerate(cycles) if cycle['cycle_type'] == cycle_type)


def _cycle_frame(cycles, battery_id, cycle_index, voltage_column):
    """Measured signals of one cycle as a DataFrame, one row per sample."""
    data = cycles[cycle_index]['data']
    frame = pd.DataFrame({name: data[name] for name in SIGNALS + [voltage_column]})
    frame.insert(0, 'Battery_ID', battery_id)
    return frame


def getChargeValues(batteries_dict, battery_id, cycle_index):
    return _cycle_frame(batteries_dict[battery_id], battery_id, cycle_index, 'Voltage_charge')


def getDischargeValues(batteries_dict, battery_id, cycle_index):
    return _cycle_frame(batteries_dict[battery_id], battery_id, cycle_index, 'Voltage_load')
