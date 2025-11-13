# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

# FOLDER_PATH = '/media/zzl/LidarTrans/v2x-real_new/train/2023-03-17-16-03-02_11_0/1'

import os
import glob
import yaml
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from collections import defaultdict

# ==== parameters configuration ====
FOLDER_PATH = '/media/zzl/LidarTrans/v2x-real_new/train/2023-03-17-16-11-12_2_0/-2'
FRAME_INTERVAL = 0.1  # Time between frames in seconds

# nw corner position
nw_x = 29.252044126767487
nw_y = -157.99108715588525
# se corner position
se_x = 61.98441460456385
se_y = -125.25871658325195
# center
center_x = 45.618
center_y = -167.495
area_width = 25

x_dir_len = abs(se_x - nw_x)
y_dir_len = abs(se_y - nw_y)
# define ROI
# ROI_X_MIN, ROI_X_MAX = center_x - x_dir_len/2, center_x + x_dir_len/2
ROI_X_MIN, ROI_X_MAX = center_x - area_width, center_x + area_width
ROI_Y_MIN, ROI_Y_MAX = center_y - y_dir_len/2, center_y + y_dir_len/2
# ROI_Y_MIN, ROI_Y_MAX = center_y - area_width, center_y + area_width

def output_file_name():
    """
    Construct the output CSV filename in the format:
      ./<parent_folder>_<child_folder>.csv
    """
    road_name = 'road_y'
    child = os.path.basename(FOLDER_PATH)
    parent = os.path.basename(os.path.dirname(FOLDER_PATH))
    return f"./{parent}_{child}_{road_name}.csv"

def output_two_road_files():
    road1_name = 'road_x'
    road2_name = 'road_y'
    child = os.path.basename(FOLDER_PATH)
    parent = os.path.basename(os.path.dirname(FOLDER_PATH))

    final1_name = f"./{parent}_{child}_{road1_name}.csv"
    final2_name = f"./{parent}_{child}_{road2_name}.csv"

    return final1_name, final2_name    

def is_in_roi(x, y):
    """
    Check whether a point (x, y) lies within the predefined ROI.
    """
    return ROI_X_MIN <= x <= ROI_X_MAX and ROI_Y_MIN <= y <= ROI_Y_MAX

def load_car_tracks(folder_path):
    """
    Load all YAML files in the given folder and record each vehicle's position per frame.
    Returns a dict:
      { car_id: [ {'frame': int, 'x': float, 'y': float}, ... ], ... }
    """
    yaml_files = sorted(glob.glob(os.path.join(folder_path, '*.yaml')))
    car_tracks = defaultdict(list)

    for frame_idx, file_path in enumerate(yaml_files):
        with open(file_path, 'r') as f:
            data = yaml.safe_load(f)

        # The YAML key is 'vehicles'
        vehicles = data.get('vehicles', {})
        for car_id_raw, info in vehicles.items():
            car_id = str(car_id_raw)
            x, y = info['location'][0], info['location'][1]
            car_tracks[car_id].append({
                'frame': frame_idx,
                'x': x,
                'y': y
            })

    return car_tracks

def compute_instantaneous_speeds(car_tracks, dt):
    """
    Given car_tracks without speed entries, compute instantaneous speed between
    consecutive frames for each vehicle: distance / dt. Add a 'speed' field to each record.
    """
    for car_id, recs in car_tracks.items():
        # sort records by frame index
        recs.sort(key=lambda r: r['frame'])
        # initialize speed=0 for the first appearance
        if recs:
            recs[0]['speed'] = 0.0
        # compute speed for subsequent frames
        for i in range(1, len(recs)):
            x1, y1 = recs[i-1]['x'], recs[i-1]['y']
            x2, y2 = recs[i]['x'], recs[i]['y']
            dist = math.hypot(x2 - x1, y2 - y1)
            recs[i]['speed'] = dist / dt

    return car_tracks

def analyze_traffic_flow(car_tracks):
    """
    Analyze traffic flow within the ROI:
      - vehicle_count: number of vehicles in ROI per frame
      - new_entries: count of vehicles entering ROI for the first time
      - avg_speed: mean of computed instantaneous speeds of vehicles in ROI per frame
    Returns a pandas DataFrame with columns: frame, time, vehicle_count, new_entries, avg_speed
    """
    frame_records = defaultdict(list)
    entered_cars = set()
    flow_stats = []

    # collect speed records for vehicles inside ROI
    for car_id, track in car_tracks.items():
        for rec in track:
            if is_in_roi(rec['x'], rec['y']):
                frame_records[rec['frame']].append((car_id, rec['speed']))

    # compute statistics per frame
    for frame in sorted(frame_records.keys()):
        records = frame_records[frame]
        car_ids = set(cid for cid, _ in records)
        new_cars = car_ids - entered_cars
        entered_cars.update(new_cars)
        speeds = [spd for _, spd in records]
        avg_speed = np.mean(speeds) if speeds else 0.0

        flow_stats.append({
            'frame': frame,
            'time': frame * FRAME_INTERVAL,
            'vehicle_count': len(car_ids),
            'new_entries': len(new_cars),
            'avg_speed': avg_speed
        })

    return pd.DataFrame(flow_stats)

def plot_traffic_stats(df):
    """
    Plot three subplots:
      1) Vehicle count in ROI over time
      2) Average speed in ROI over time
      3) New vehicle entries (flow) over time
    """
    # 1) Vehicle count
    plt.figure(figsize=(10, 4))
    plt.plot(df['time'], df['vehicle_count'], color='tab:blue')
    plt.xlabel('Time (s)')
    plt.ylabel('Vehicle Count')
    plt.title('Vehicle Count in ROI Over Time')
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    # 2) Average speed
    plt.figure(figsize=(10, 4))
    plt.plot(df['time'], df['avg_speed'], color='tab:green')
    plt.xlabel('Time (s)')
    plt.ylabel('Average Speed (m/s)')
    plt.title('Average Speed in ROI Over Time')
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    # 3) Traffic flow (new entries)
    plt.figure(figsize=(10, 4))
    plt.plot(df['time'], df['new_entries'], color='tab:red')
    plt.xlabel('Time (s)')
    plt.ylabel('New Vehicle Entries')
    plt.title('Traffic Flow (New Entries) Over Time')
    plt.grid(True)
    plt.tight_layout()
    plt.show()

def plot_two_road_stats1(df1, df2):
    """
    Plot comparisons of two roads:
      - Row 1: Vehicle count over time
      - Row 2: Average speed over time
      - Row 3: New vehicle entries over time

    Each row has two subplots: left = df1 (“Side Road”), right = df2 (“Road 2”).
    """
    metrics = [
        ('vehicle_count', 'Vehicle Count'),
        ('avg_speed',      'Average Speed (m/s)'),
        ('new_entries',    'New Vehicle Entries')
    ]

    fig, axes = plt.subplots(nrows=3, ncols=2, figsize=(12, 10), sharex='col')
    for i, (col, label) in enumerate(metrics):
        # Road 1
        ax1 = axes[i, 0]
        ax1.plot(df1['time'], df1[col], color='tab:blue')
        ax1.set_title(f'{label} – Side Road')
        ax1.set_ylabel(label)
        ax1.grid(True)

        # Road 2
        ax2 = axes[i, 1]
        ax2.plot(df2['time'], df2[col], color='tab:orange')
        ax2.set_title(f'{label} – Main Road')
        # only set ylabel on left column
        ax2.grid(True)

    # set common X label on bottom row
    for ax in axes[2, :]:
        ax.set_xlabel('Time (s)')

    plt.tight_layout()
    plt.show()

def plot_two_road_stats(df1, df2):
    """
    Plot both roads on the same axes for each metric.
    Produces one figure with three stacked subplots:
      1) Vehicle count over time (line)
      2) Average speed over time (line)
      3) New vehicle entries over time (bar with transparency)
    """
    metrics = [
        ('vehicle_count', 'Vehicle Count'),
        ('avg_speed',     'Average Speed (m/s)'),
        ('new_entries',   'New Vehicle Entries')
    ]

    fig, axes = plt.subplots(nrows=3, ncols=1, figsize=(10, 12), sharex=True)
    fig.suptitle('Comparison Between Side Road and Main Road', fontsize=18)

    for i, (col, label) in enumerate(metrics):
        ax = axes[i]
        if col == 'new_entries':
            width = 0.4
            ax.bar(df1['time'] - width/2, df1[col], width=width, color='tab:blue',
                   label='Side Road', alpha=0.5)  # <- set transparency
            ax.bar(df2['time'] + width/2, df2[col], width=width, color='tab:orange',
                   label='Main Road', alpha=0.5)  # <- set transparency
        else:
            ax.plot(df1['time'], df1[col], color='tab:blue', label='Side Road')
            ax.plot(df2['time'], df2[col], color='tab:orange', label='Main Road')

        ax.set_ylabel(label, fontsize=13)
        ax.tick_params(axis='y', labelsize=11)
        ax.tick_params(axis='x', labelsize=11)
        ax.grid(True)
        ax.legend(loc='upper right', fontsize=11)

    axes[-1].set_xlabel('Time (s)', fontsize=13)

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.show()



def main1():
    # 1) Load raw position tracks for all vehicles
    car_tracks = load_car_tracks(FOLDER_PATH)

    # 2) Compute instantaneous speeds and augment the tracks
    car_tracks = compute_instantaneous_speeds(car_tracks, FRAME_INTERVAL)

    # 3) Analyze traffic flow using the computed speeds
    traffic_df = analyze_traffic_flow(car_tracks)

    # 4) Plot the results
    plot_traffic_stats(traffic_df)

    # 5) Save summary to CSV
    output_csv = output_file_name()
    traffic_df.to_csv(output_csv, index=False)
    print(f"Analysis completed, results saved to: {output_csv}")

def main2():
    """
    1) Read the most recent CSV generated by main1
    2) Plot traffic statistics directly from the CSV
    """
    # Determine CSV path
    csv_path = output_file_name()

    # Load DataFrame
    df = pd.read_csv(csv_path)

    # Plot statistics
    plot_traffic_stats(df)
    print(f"Plots generated from CSV: {csv_path}")

def main3():
    # road_y = 3600
    # road_x = 2781
    csv_path1, csv_path2 = output_two_road_files()
    df1 = pd.read_csv(csv_path1)
    df2 = pd.read_csv(csv_path2)
    # Plot statistics
    plot_two_road_stats(df1, df2)


if __name__ == '__main__':
    # main1()
    # main2()
    main3()
