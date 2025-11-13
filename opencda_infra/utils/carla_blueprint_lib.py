
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

# version: 0.9.15 https://carla.readthedocs.io/en/0.9.15/catalogue_vehicles/
# version: 0.9.12 https://carla.readthedocs.io/en/0.9.13/bp_library/#vehicle
# TODO: need to test these new blueprints in carla
def ped_blueprint_filter(blueprint_library, carla_version='0.9.12'):
    """
    Filter pedestrian blueprints for the specified CARLA version.

    Parameters
    ----------
    blueprint_library : carla.blueprint_library
        The blueprint library that contains all models.

    carla_version : str
        CARLA simulator version, currently supporting 0.9.12.

    Returns
    -------
    blueprints : list
        The list of suitable blueprints for pedestrians.
    """
    if carla_version == '0.9.12':
        print("carla_version:",carla_version)
        blueprints = [
            #Female
            blueprint_library.find("walker.pedestrian.0001"),
            blueprint_library.find("walker.pedestrian.0002"),
            blueprint_library.find("walker.pedestrian.0016"),
            blueprint_library.find("walker.pedestrian.0026"),
            blueprint_library.find("walker.pedestrian.0032"),
            blueprint_library.find("walker.pedestrian.0034"),
            blueprint_library.find("walker.pedestrian.0035"),
            blueprint_library.find("walker.pedestrian.0037"),
            #Children,
            blueprint_library.find("walker.pedestrian.0011"),
            blueprint_library.find("walker.pedestrian.0014"),
            blueprint_library.find("walker.pedestrian.0034"),
            blueprint_library.find("walker.pedestrian.0010"),
            blueprint_library.find("walker.pedestrian.0009"),
            #police
            blueprint_library.find("walker.pedestrian.0030"),
            blueprint_library.find("walker.pedestrian.0032"),
        ]

    return blueprints

def truck_blueprint_filter(blueprint_library,carla_version='0.9.12'):
    """
    Filter truck blueprints for the specified CARLA version.

    Parameters
    ----------
    blueprint_library : carla.blueprint_library
        The blueprint library that contains all models.

    carla_version : str
        CARLA simulator version, currently supporting 0.9.12.

    Returns
    -------
    blueprints : list
        The list of suitable blueprints for trucks.
    """
    if carla_version == '0.9.12':
        print("carla_version:",carla_version)
        blueprints = [
            blueprint_library.find("vehicle.tesla.cybertruck"),
            # blueprint_library.find("vehicle.carlamotors.firetruck"),
            blueprint_library.find("vehicle.volkswagen.t2"),
            blueprint_library.find("vehicle.carlamotors.carlacola"),
            # blueprint_library.find("vehicle.volkswagen.t2_2021"),
        ]

    return blueprints

def van_blueprint_filter(blueprint_library,carla_version='0.9.12'):
    """
    Filter van blueprints for the specified CARLA version.

    Parameters
    ----------
    blueprint_library : carla.blueprint_library
        The blueprint library that contains all models.

    carla_version : str
        CARLA simulator version, currently supporting 0.9.12.

    Returns
    -------
    blueprints : list
        The list of suitable blueprints for vans.
    """
    if carla_version == '0.9.12':
        print("carla_version:",carla_version)
        blueprints = [
            blueprint_library.find("vehicle.ford.ambulance"),
            blueprint_library.find("vehicle.mercedes.sprinter"),
            blueprint_library.find("vehicle.volkswagen.t2"),
        ]

    return blueprints    

def bus_blueprint_filter(blueprint_library,carla_version='0.9.12'):
    """
    Filter bus blueprints for the specified CARLA version.

    Parameters
    ----------
    blueprint_library : carla.blueprint_library
        The blueprint library that contains all models.

    carla_version : str
        CARLA simulator version, currently supporting 0.9.15.

    Returns
    -------
    blueprints : list
        The list of suitable blueprints for buses.
    """
    if carla_version == '0.9.15':
        print("carla_version:",carla_version)
        blueprints = [
            blueprint_library.find("vehicle.mitsubishi.fusorosa"),
        ]
    else:
        blueprints = []
    return blueprints

def cyclist_blueprint_filter(blueprint_library,carla_version='0.9.12'):
    """
    Filter cyclist blueprints for the specified CARLA version.

    Parameters
    ----------
    blueprint_library : carla.blueprint_library
        The blueprint library that contains all models.

    carla_version : str
        CARLA simulator version, currently supporting 0.9.12.

    Returns
    -------
    blueprints : list
        The list of suitable blueprints for cyclists.
    """
    if carla_version == '0.9.12':
        print("carla_version:",carla_version)
        blueprints = [
            blueprint_library.find("vehicle.harley-davidson.low_rider"),
            blueprint_library.find("vehicle.kawasaki.ninja"), 
            blueprint_library.find("vehicle.bh.crossbike"),
            blueprint_library.find("vehicle.diamondback.century"),
            blueprint_library.find("vehicle.gazelle.omafiets"),
        ]

    return blueprints

def car_blueprint_filter(blueprint_library, carla_version='0.9.11'):
    """
    Exclude the uncommon vehicles from the default CARLA blueprint library
    (i.e., isetta, carlacola, cybertruck, t2).

    Parameters
    ----------
    blueprint_library : carla.blueprint_library
        The blueprint library that contains all models.

    carla_version : str
        CARLA simulator version, currently support 0.9.11 and 0.9.12. We need
        this as since CARLA 0.9.12 the blueprint name has been changed a lot.

    Returns
    -------
    blueprints : list
        The list of suitable blueprints for vehicles.
    """

    if carla_version == '0.9.11':
        print('old version')
        blueprints = [
            blueprint_library.find('vehicle.audi.a2'),
            blueprint_library.find('vehicle.audi.tt'),
            blueprint_library.find('vehicle.dodge_charger.police'),
            blueprint_library.find('vehicle.jeep.wrangler_rubicon'),
            blueprint_library.find('vehicle.chevrolet.impala'),
            blueprint_library.find('vehicle.mini.cooperst'),
            # blueprint_library.find('vehicle.audi.etron'),
            blueprint_library.find('vehicle.mercedes-benz.coupe'),
            blueprint_library.find('vehicle.bmw.grandtourer'),
            blueprint_library.find('vehicle.toyota.prius'),
            blueprint_library.find('vehicle.citroen.c3'),
            blueprint_library.find('vehicle.mustang.mustang'),
            blueprint_library.find('vehicle.tesla.model3'),
            blueprint_library.find('vehicle.lincoln.mkz2017'),
            blueprint_library.find('vehicle.seat.leon'),
            blueprint_library.find('vehicle.nissan.patrol'),
            blueprint_library.find('vehicle.nissan.micra'),
        ]

    else:
        blueprints = [
            blueprint_library.find('vehicle.audi.a2'),
            blueprint_library.find('vehicle.audi.tt'),
            blueprint_library.find('vehicle.dodge.charger_police'),
            blueprint_library.find('vehicle.dodge.charger_police_2020'),
            blueprint_library.find('vehicle.dodge.charger_2020'),
            blueprint_library.find('vehicle.jeep.wrangler_rubicon'),
            blueprint_library.find('vehicle.chevrolet.impala'),
            blueprint_library.find('vehicle.mini.cooper_s'),
            # blueprint_library.find('vehicle.audi.etron'),
            blueprint_library.find('vehicle.mercedes.coupe'),
            blueprint_library.find('vehicle.mercedes.coupe_2020'),
            blueprint_library.find('vehicle.bmw.grandtourer'),
            blueprint_library.find('vehicle.toyota.prius'),
            blueprint_library.find('vehicle.citroen.c3'),
            blueprint_library.find('vehicle.ford.mustang'),
            blueprint_library.find('vehicle.tesla.model3'),
            blueprint_library.find('vehicle.lincoln.mkz_2017'),
            blueprint_library.find('vehicle.lincoln.mkz_2020'),
            blueprint_library.find('vehicle.seat.leon'),
            blueprint_library.find('vehicle.nissan.patrol'),
            blueprint_library.find('vehicle.nissan.micra'),
        ]

    return blueprints

def get_vehicle_model_name_list(carla_version):
    """
    Get the vehicle model name for the specified CARLA version.

    Parameters
    ----------
    carla_version : str
        CARLA simulator version, currently supporting 0.9.12.

    Returns
    -------
    vehicle_model_name : str
        The vehicle model name.
    """
    if carla_version == '0.9.12' or carla_version == '0.9.13' or carla_version == '0.9.14':
        car_models = [
            'vehicle.audi.a2',
            'vehicle.chevrolet.impala',
            'vehicle.citroen.c3',
            'vehicle.tesla.model3',
            'vehicle.dodge.charger_police_2020',
            'vehicle.dodge.charger_police',
            'vehicle.dodge.charger_2020',
            'vehicle.lincoln.mkz_2020',
            'vehicle.lincoln.mkz_2017',
            'vehicle.audi.etron',
            'vehicle.seat.leon',
            'vehicle.bmw.grandtourer',
            'vehicle.audi.tt',
            'vehicle.jeep.wrangler_rubicon',
            'vehicle.nissan.patrol_2021',
            'vehicle.nissan.patrol',
            'vehicle.nissan.micra',
            'vehicle.mini.cooper_s',
            'vehicle.mini.cooper_s_2021',
            'vehicle.mercedes.coupe',
            'vehicle.mercedes.coupe_2020',
            'vehicle.toyota.prius',
            'vehicle.ford.mustang'
        ]

        truck_models = [
            'vehicle.tesla.cybertruck',
            'vehicle.volkswagen.t2',
            'vehicle.carlamotors.carlacola',
            'vehicle.carlamotors.firetruck'
        ]

        van_models = [
            'vehicle.ford.ambulance',
            'vehicle.mercedes.sprinter'
        ]

        bus_models = [
            'vehicle.mitsubishi.fusorosa'
        ]

        cyclist_models = [
            'vehicle.harley-davidson.low_rider',
            'vehicle.kawasaki.ninja',
            'vehicle.bh.crossbike',
            'vehicle.diamondback.century',
            'vehicle.gazelle.omafiets',
            'vehicle.yamaha.yzf'
        ]


    return car_models, truck_models, van_models, bus_models, cyclist_models

def check_matched_model_name(carla_version,vehicle_model):

    if vehicle_model == 'default':
        vehicle_model = 'vehicle.lincoln.mkz_2017'
        return vehicle_model
    else:

        car_models, truck_models, van_models, bus_models, cyclist_models = get_vehicle_model_name_list(carla_version)

        if vehicle_model in car_models or \
            vehicle_model in truck_models or \
            vehicle_model in van_models or \
            vehicle_model in bus_models or \
            vehicle_model in cyclist_models:
            return vehicle_model
        else:
            return None