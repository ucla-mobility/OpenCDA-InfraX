# README

## Installation

Make sure your are in the root directory of this repo. We highly recommend to use conda environment to install packages.

```
conda create --name opencda python=3.7
conda activate opencda
pip install -r requirements.txt
```

After dependencies are installed, we need to install the CARLA python library into opencda conda environment. You can do this by running this script:

```
# for example: export CARLA_HOME=/home/zhaoliang/zzl/carla/CARLA_0.9.12
export CARLA_HOME=/path/to/your/CARLA_ROOT 
export CARLA_VERSION=0.9.12 #or 0.9.15 depends on your CARLA
. setup.sh
```

If everything works correctly, you will see a cache folder is created in your OpenCDA root dir, and the terminal shows “Successful Setup!”. To double check the carla package is correctly installed, run the following command and there should be no error.

```
python -c "import carla" # check whether carla is installed correctly.
```

Install our opencda_infra as a development package.

```
python setup.py develop
```

