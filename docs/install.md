# Installation

## Requirements

To get started, the following requirements should be fulfilled.

- **System requirements.** Any 64-bits OS should run OpenCDA-Infra. We highly recommends Ubuntu 18.04/20.04/22.04.
- **Adequate GPU.** CARLA is a realistic simulation platform based on Unreal Engine 4, which requires at least a 4GB GPU for smooth scene rendering, though 8GB is recommended.
- **Disk Space.** Estimate 100GB of space is recommended to install CARLA.
- **Python** Python3.7 or higher version is required for full functions.

## Local Installation

### Step 0: Install CARLA Simulator

Before setting up OpenCDA-Infra, you must first install a compatible prebuilt version of [CARLA Simulator](https://carla.org/), such as **0.9.11** or **0.9.12**. Make sure to extract the CARLA package to a known location, as you will need to reference this path later during setup.

---
### Step 1: Clone the OpenCDA-Infra Repository
Clone the repository from GitHub:
```bash
git clone https://github.com/zhz03/OpenCDA-Infra.git
```

---
### Step 2: Navigate into the Project Directory
Move into the newly cloned directory:
```bash
cd OpenCDA-Infra
```

---

### Step 3: Create a Conda Environment

Create a dedicated Conda environment named `opencda_infra` with Python 3.7:

```bash
conda create -n opencda_infra python=3.7
```

---


### Step 4: Activate the Conda Environment

Activate your environment to isolate dependencies:

```bash
conda activate opencda_infra
```

---

### Step 5: Switch to the Development Branch

Switch your branch to the latest development version:

```bash
git checkout dev
```

---

### Step 6: Install Python Dependencies

Install required Python packages specified in `requirements.txt`:

```bash
pip install -r requirements.txt
```

---

### Step 7: Install the Project in Development Mode

Set up the package to reflect changes immediately (editable mode):

```bash
python setup.py develop
```

---

### Step 8: Set Environment Variables

Export the necessary environment variables. Replace the placeholders below with your actual CARLA installation details:

```bash
export CARLA_HOME=/path/to/your/CARLA_ROOT    # Example: /home/yourname/Carla/CARLA_0.9.12
export CARLA_VERSION=0.9.11                   # Set this based on your installed CARLA version (0.9.11 or 0.9.12)
```

> **Important:**  
> - Ensure that these environment variables are correctly set every time you activate the conda environment. You can add these lines to your `.bashrc` or `.zshrc` to set them automatically upon startup.

---

### Step 9: Finalize Setup with Script

Execute the provided setup script to finalize your installation:

```bash
. setup.sh
```

This script configures your environment by adjusting necessary paths and permissions.

---
