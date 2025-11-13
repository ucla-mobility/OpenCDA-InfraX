# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

from opencda_infra.core.common.misc import get_speed

class LocalizationManager(object):
    def __init__(self, config_yaml=None, vehicle =None):

        self.vehicle = vehicle if vehicle is not None else None
        self.activate = config_yaml['activate'] if config_yaml is not None else False

        # speed and transform and current timestamp
        self._ego_pos = None
        self.true_ego_pos = None
        self._speed = 0

    def localize(self, center_pos=None):
        """
        Update the localization information.
        If center_pos is given, then directly use it as ego pose.
        """
        if center_pos is None:
            if not self.activate: # this is for vehicle localization
                self._ego_pos = self.vehicle.get_transform()
                self.true_ego_pos = self.vehicle.get_transform()
                self._speed = get_speed(self.vehicle)
            else:
                raise NotImplementedError("Localization is not implemented yet.")
        else: # This is for infrastructure localization
            # if center_pos is given, then directly use it as ego pose and true ego pose
            self._ego_pos = center_pos
            self.true_ego_pos = center_pos

    def get_ego_pose(self):
        return self._ego_pos
    
    def get_ego_speed(self):
        return self._speed

    def destroy(self):
        pass


if __name__ == "__main__":
    pass
