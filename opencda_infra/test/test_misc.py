import unittest
import carla
from opencda_infra.utils.misc import convert_list_to_carla_pos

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

if __name__ == '__main__':
    unittest.main()
    
