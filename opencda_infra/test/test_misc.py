import unittest
import carla
from opencda_infra.utils.misc import convert_list_to_carla_pos
from opencda_infra.utils.misc import modify_actor_id_v2xset, modify_actor_id

class TestConvertListToCarlaPos(unittest.TestCase):

    def test_convert_position_only(self):
        pose_list = [10, 20, 0]
        expected_transform = carla.Transform(carla.Location(x=10, y=20, z=0))
        self.assertEqual(convert_list_to_carla_pos(pose_list), expected_transform)

    def test_convert_pose(self):
        pose_list = [10, 20, 0, 30, 45, 60]  # [x, y, z, pitch, yaw, roll]
        expected_transform = carla.Transform(
            carla.Location(x=10, y=20, z=0),
            carla.Rotation(pitch=30, yaw=45, roll=60)
        )
        self.assertEqual(convert_list_to_carla_pos(pose_list), expected_transform)

    def test_incorrect_pose_list_length(self):
        pose_list = [10, 20]  # Incorrect length
        with self.assertRaises(ValueError):
            convert_list_to_carla_pos(pose_list)

def test1():
    unittest.main()

def test_get_next_actor_id():
    my_path = 'data_dumping/radar_4d_frames'
    actor_id = get_next_actor_id(my_path)
    print(f"Next actor ID: {actor_id}")
    print(f"Next actor ID type: {type(actor_id)}")

def test_modify_actor_id_v2xset():
    actor_ids = ['-1', '0', '-2', '1']
    modified_ids = modify_actor_id_v2xset(actor_ids)
    print(f"Modified IDs: {modified_ids}")
    print(f"Modified IDs type: {type(modified_ids)}")

def test_modify_actor_id():
    rsu_list_param = [{'id': '-123'}, {'id': '123'}, {'id': '-124'}, {'id': '1'}]
    scenario_params_wolrd = {'dataset': 'v2xset'}
    modified_rsu_list_param = modify_actor_id(rsu_list_param, scenario_params_wolrd)
    print(f"Modified RSU list parameter: {modified_rsu_list_param}")
    print(f"Modified RSU list parameter type: {type(modified_rsu_list_param)}")

if __name__ == '__main__':
    test_modify_actor_id()
    
