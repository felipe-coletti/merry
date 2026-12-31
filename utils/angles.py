def angle_difference(current, target):
    '''
    Shortest difference (in degrees, -180 to 180) from `current` to `target`.
    '''
    return (target - current + 180) % 360 - 180


def approach_angle(current, target, max_step):
    '''
    Turns `current` toward `target` by at most `max_step` degrees.

    Returns (new_angle, arrived).
    '''
    difference = angle_difference(current, target)

    if abs(difference) <= max_step:
        return target, True

    return current + max_step * (1 if difference > 0 else -1), False
