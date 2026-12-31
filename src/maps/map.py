from maps.level_01 import Level01
from maps.level_02 import Level02


class Map:
    '''
    The levels, in the order they are played.
    '''

    LEVELS = [
        Level01,
        Level02,
    ]

    @classmethod
    def get_level(cls, index):
        '''
        A new copy of the level at that index.
        '''
        return cls.LEVELS[index]()

    @classmethod
    def level_count(cls):
        '''
        The number of levels.
        '''
        return len(cls.LEVELS)
