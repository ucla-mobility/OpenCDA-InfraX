# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import os
import glob
import yaml
import matplotlib.pyplot as plt
import pandas as pd

FOLDER_PATH = './your_yaml_folder_path_here'

def load_positions(folder_path):
    yaml_files = sorted(glob.glob(os.path.join(folder_path, '*.yaml')))
    positions = []

    for file in yaml_files:
        with open(file, 'r') as f:
            data = yaml.safe_load(f)
        cars = data.get('cars', {})
        for info in cars.values():
            x, y = info['location'][0], info['location'][1]
            positions.append((x, y))

    return pd.DataFrame(positions, columns=['x', 'y'])

def plot_heatmap(df):
    plt.figure(figsize=(10, 8))
    plt.hist2d(df['x'], df['y'], bins=100, cmap='hot')
    plt.colorbar(label='Density')
    plt.xlabel('X')
    plt.ylabel('Y')
    plt.title('Vehicle Position Heatmap')
    plt.grid(True)
    plt.tight_layout()
    plt.show()

if __name__ == '__main__':
    df = load_positions(FOLDER_PATH)
    plot_heatmap(df)
