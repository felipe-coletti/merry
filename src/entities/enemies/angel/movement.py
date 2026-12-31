import pygame


def keep_distance(position, target, distance, tolerance, speed, dt):
    '''
    New position that moves `position` toward or away from `target`.

    Stays put while the distance is within `distance ± tolerance`;
    otherwise moves up to `speed` pixels per second, without overshooting
    the desired distance.
    '''
    position = pygame.Vector2(position)
    offset = pygame.Vector2(target) - position

    current = offset.length()

    if current == 0:
        return position

    if current > distance + tolerance:
        step = min(speed * dt, current - distance)
    elif current < distance - tolerance:
        step = -min(speed * dt, distance - current)
    else:
        return position

    return position + offset.normalize() * step
