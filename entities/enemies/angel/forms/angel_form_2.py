import math

import pygame

from entities.enemies.angel.angel_beam import AngelBeam
from entities.enemies.angel.movement import keep_distance
from graphics.spritesheet import Spritesheet
from utils.assets import load_image


class AngelForm2:
    EYE_SCALE = 4

    # At scale 1 the last orb frame (48px) is as wide as the eye's iris
    # (12px x EYE_SCALE): the orb covers the iris, and the beam, which is
    # the stretched orb, comes out with the same width.
    ORB_SCALE = 1

    # angel_eye.png: 5x5 grid of 24x24 eyes, with a 27px step.
    # The center (2, 2) looks forward; the inner 3x3 is a moderate gaze
    # and the outer ring an extreme gaze (only in the 8 main directions).
    EYE_GRID_ORIGIN = 3
    EYE_GRID_STEP = 27
    EYE_SIZE = 24

    # angel_beam.png: 5 frames of 48x48 of a growing orb. The first 4
    # animate the charge; the last one becomes the beam when firing.
    ORB_SIZE = 48
    ORB_FRAMES = 5

    # Targets farther than this make the eye turn to its extreme gaze.
    FAR_GAZE_DISTANCE = 200

    # Keeps its distance to use the beam safely.
    MOVE_SPEED = 80
    PREFERRED_DISTANCE = 380
    DISTANCE_TOLERANCE = 60

    IDLE_TIME = 1000
    CHARGE_TIME = 1000  # aim is locked while charging
    FIRE_TIME = 1500

    # While firing, the beam chases the player, but slower than they can
    # run: it can hit, but a hit is not guaranteed.
    BEAM_TURN_SPEED = 25  # degrees per second


    def __init__(self, angel):
        self.angel = angel

        self.eye_frames, self.iris_offsets = self._load_eye_frames()
        self.orb_frames = self._load_orb_frames()

        self.gaze = (0, 0)

        self.rect = self.image.get_rect(center=self.position)

        self.aim_direction = pygame.Vector2(0, 1)

        self.state = "idle"
        self.state_start = 0

        self.beam = None


    def enter(self):
        self.rect.center = self.position
        self._change_state("idle", pygame.time.get_ticks())


    @property
    def position(self):
        return self.angel.position


    def _load_eye_frames(self):
        sheet = Spritesheet(
            load_image(
                "images",
                "enemies",
                "angel",
                "angel_2",
                "angel_eye.png"
            )
        )

        frames = {}
        iris_offsets = {}

        for row in range(5):
            for column in range(5):
                gaze = (column - 2, row - 2)

                # The outer ring only has the 8 main directions.
                if 2 in map(abs, gaze) and 1 in map(abs, gaze):
                    continue

                frame = sheet.get_image(
                    self.EYE_GRID_ORIGIN + column * self.EYE_GRID_STEP,
                    self.EYE_GRID_ORIGIN + row * self.EYE_GRID_STEP,
                    self.EYE_SIZE,
                    self.EYE_SIZE,
                    self.EYE_SCALE
                )

                frames[gaze] = frame
                iris_offsets[gaze] = self._find_iris_offset(frame)

        return frames, iris_offsets


    @staticmethod
    def _find_iris_offset(frame):
        '''
        Offset of the iris center from the frame center.

        The iris is the blue area of the eye; measuring it on the sprite
        makes the beam start at the right spot for every gaze direction,
        even if the art changes.
        '''
        width, height = frame.get_size()

        xs = []
        ys = []

        for x in range(width):
            for y in range(height):
                red, _, blue, alpha = frame.get_at((x, y))

                if alpha and blue > red + 40:
                    xs.append(x)
                    ys.append(y)

        if not xs:
            return pygame.Vector2()

        return pygame.Vector2(
            (min(xs) + max(xs) + 1) / 2 - width / 2,
            (min(ys) + max(ys) + 1) / 2 - height / 2
        )


    def _load_orb_frames(self):
        sheet = Spritesheet(
            load_image(
                "images",
                "enemies",
                "angel",
                "angel_2",
                "angel_beam.png"
            )
        )

        return [
            sheet.get_image(
                index * self.ORB_SIZE,
                0,
                self.ORB_SIZE,
                self.ORB_SIZE,
                self.ORB_SCALE
            )
            for index in range(self.ORB_FRAMES)
        ]


    @property
    def image(self):
        return self.eye_frames[self.gaze]


    @property
    def pupil_position(self):
        return self.position + self.iris_offsets[self.gaze]


    def _distance_from_pupil(self, target):
        return self.pupil_position.distance_to(target)


    @property
    def projectile_blockers(self):
        return []


    def take_damage(self, damage):
        # One shot to the eye kills on purpose; a defense is being designed.
        # For now any damage counts as a shot to the eye.
        self.angel.next_form()


    def release_objects(self):
        return []


    def attack(self, player, dt):
        # The damage area around the tip has a radius equal to Merry's
        # height, simulating the beam's tilt.
        if self.beam and self.beam.hits(
            player.rect.midbottom,
            player.rect.height
        ):
            player.take_damage_over_time(
                self.beam.DAMAGE_PER_SECOND,
                dt
            )


    def _change_state(self, state, current_time):
        self.state = state
        self.state_start = current_time


    def _update_gaze(self, offset):
        if self.state != "idle":
            # Charging or firing: look where it is aiming.
            offset = self.aim_direction
            reach = 2
        else:
            distance = offset.length()

            if distance < self.rect.width / 2:
                self.gaze = (0, 0)
                return

            reach = 2 if distance >= self.FAR_GAZE_DISTANCE else 1

        # Round the angle to one of the 8 directions.
        octant = round(math.atan2(offset.y, offset.x) / (math.pi / 4))
        angle = octant * math.pi / 4

        self.gaze = (
            round(math.cos(angle)) * reach,
            round(math.sin(angle)) * reach
        )


    def _turn_aim_towards(self, offset, max_degrees):
        difference = self.aim_direction.angle_to(offset)
        difference = (difference + 180) % 360 - 180

        step = max(-max_degrees, min(difference, max_degrees))

        self.aim_direction = self.aim_direction.rotate(step)


    def update(self, player, dt, level):
        # The angel flies: the beam comes down at an angle and only touches
        # the ground at its tip. That is why it aims at Merry's feet, the
        # part of her that is on the ground.
        target = player.rect.midbottom

        position = keep_distance(
            self.position,
            target,
            self.PREFERRED_DISTANCE,
            self.DISTANCE_TOLERANCE,
            self.MOVE_SPEED,
            dt
        )

        self.angel.move_to(position, level)

        self.rect.center = self.position

        offset = pygame.Vector2(target) - self.position

        # Before the state machine: the beam starts at the iris of the
        # frame drawn this frame.
        self._update_gaze(offset)

        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.state_start

        if self.state == "idle":
            if offset.length_squared() > 0:
                self.aim_direction = offset.normalize()

            if elapsed >= self.IDLE_TIME:
                # From here on the aim stays locked until it fires.
                self._change_state("charging", current_time)

        elif self.state == "charging":
            if elapsed >= self.CHARGE_TIME:
                self._change_state("firing", current_time)

                self.beam = AngelBeam(
                    self.orb_frames[-1],
                    self.pupil_position,
                    self.aim_direction,
                    self._distance_from_pupil(target)
                )

        elif self.state == "firing":
            if offset.length_squared() > 0:
                self._turn_aim_towards(offset, self.BEAM_TURN_SPEED * dt)

            self.beam.update(
                self.pupil_position,
                self.aim_direction,
                self._distance_from_pupil(target),
                dt
            )

            if elapsed >= self.FIRE_TIME:
                self._change_state("idle", current_time)

                self.beam = None


    def _orb_frame(self):
        # While firing, the orb is already part of the beam.
        if self.state == "charging":
            progress = (
                pygame.time.get_ticks() - self.state_start
            ) / self.CHARGE_TIME

            charge_frames = self.ORB_FRAMES - 1
            index = min(int(progress * charge_frames), charge_frames - 1)

            return self.orb_frames[index]

        return None


    def draw(self, screen, camera):
        screen.blit(self.image, camera.apply(self.rect))

        if self.beam:
            self.beam.draw(screen, camera)

        orb = self._orb_frame()

        if orb:
            orb_rect = orb.get_rect(center=self.pupil_position)

            screen.blit(orb, camera.apply(orb_rect))
