import os
import shutil
import random

# Define source and destination directories
source_dir = "/media/guest/LidarData/data_dumping2"
dest_base = "/media/guest/LidarData/organized_data"

# Define search keywords and corresponding output folders
configs = {
    "c_config": "c_c",
    "ds_d1_config": "ds_d1",
    "dn_d2_config": "dn_d2"
}

# Define split percentages
split_ratios = {
    "test": 0.2,
    "train": 0.7,
    "validation": 0.1  # Remaining data
}

print(f"Starting folder organization...\nSource: {source_dir}\nDestination: {dest_base}\n")

# Create global config folders
for config_name in configs.keys():
    config_path = os.path.join(dest_base, config_name)
    os.makedirs(config_path, exist_ok=True)

    # Create test, train, and validation folders
    for split in split_ratios.keys():
        os.makedirs(os.path.join(config_path, split), exist_ok=True)

# Collect all matching folders across towns
config_data = {config_name: [] for config_name in configs.keys()}
# print("config_data:",config_data)

for town in os.listdir(source_dir):
    town_path = os.path.join(source_dir, town)
    # print("town_path:",town_path)

    if not os.path.isdir(town_path):
        continue  # Skip if not a directory

    print(f"Processing town: {town}")

    for config_name, keyword in configs.items():
        # matching_dirs = [
        #     os.path.join(town_path, f) for f in os.listdir(town_path)
        #     if keyword in f and os.path.isdir(os.path.join(town_path, f))
        # ]
        # print("os.listdir(source_dir):",os.listdir(source_dir))
        matching_dirs = [
            os.path.join(source_dir, f) for f in os.listdir(source_dir)
            if keyword in f and os.path.isdir(os.path.join(source_dir, f))
        ]
        if matching_dirs:
            config_data[config_name].extend(matching_dirs)
            print(f"  ✅ Found {len(matching_dirs)} matching folders for {config_name} in {town}")

# Shuffle and distribute the collected folders
for config_name, dirs in config_data.items():
    if not dirs:
        print(f"⚠️ No matching folders found for {config_name}")
        continue

    # Shuffle folders randomly
    random.shuffle(dirs)

    # Determine split sizes
    total_dirs = len(dirs)
    num_test = int(total_dirs * split_ratios["test"])
    num_train = int(total_dirs * split_ratios["train"])

    # Assign directories to each split
    test_dirs = dirs[:num_test]
    train_dirs = dirs[num_test:num_test + num_train]
    validation_dirs = dirs[num_test + num_train:]

    print(f"📝 Splitting {config_name}: {len(test_dirs)} test, {len(train_dirs)} train, {len(validation_dirs)} validation")

    # Copy directories to respective folders
    for folder in test_dirs:
        src = folder
        dst = os.path.join(dest_base, config_name, "test", os.path.basename(folder))
        print(f"    📂 Copying (test): {src} → {dst}")
        shutil.copytree(src, dst, dirs_exist_ok=True)

    for folder in train_dirs:
        src = folder
        dst = os.path.join(dest_base, config_name, "train", os.path.basename(folder))
        print(f"    📂 Copying (train): {src} → {dst}")
        shutil.copytree(src, dst, dirs_exist_ok=True)

    for folder in validation_dirs:
        src = folder
        dst = os.path.join(dest_base, config_name, "validation", os.path.basename(folder))
        print(f"    📂 Copying (validation): {src} → {dst}")
        shutil.copytree(src, dst, dirs_exist_ok=True)

print("\n✅ All folders copied successfully to Extreme SSD without modifying the original data.")
