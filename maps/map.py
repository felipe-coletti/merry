from maps.level_01 import Level01
from maps.level_02 import Level02


class Map:
    LEVELS = [
        Level01,
        Level02,
    ]


    @classmethod
    def get_level(cls, index):
        return cls.LEVELS[index]()


    @classmethod
    def level_count(cls):
        return len(cls.LEVELS)
