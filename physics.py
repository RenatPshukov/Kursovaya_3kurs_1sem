"""Диски без трения. Расстояния в пикселях, время в секундах."""
from pygame.math import Vector2 as V

W, H = 800, 520
DT = 1 / 240
SCALE = 100  # пикселей в метре


class Ball:
    def __init__(self, pos, velocity, radius, mass, color=0):
        self.p, self.v = V(pos), V(velocity)
        self.r, self.m, self.color = radius, mass, color

    def walls(self):
        for i, size in enumerate((W, H)):
            if self.p[i] <= self.r:
                self.p[i] = self.r
                self.v[i] = abs(self.v[i])
            elif self.p[i] >= size - self.r:
                self.p[i] = size - self.r
                self.v[i] = -abs(self.v[i])


def collide(a, b):
    delta = b.p - a.p
    radius = a.r + b.r
    if delta.length_squared() > radius ** 2:
        return
    d = delta.length()
    n = delta / d if d else V(1, 0)
    # Убираем перекрытие, сохраняя центр масс.
    shift = n * ((radius - d) / (a.m + b.m))
    a.p -= shift * b.m
    b.p += shift * a.m
    speed = (b.v - a.v).dot(n)
    if speed < 0:
        impulse = n * (-2 * speed / (1 / a.m + 1 / b.m))
        a.v -= impulse / a.m
        b.v += impulse / b.m


def step(balls):
    for a in balls:
        a.p += a.v * DT
        a.walls()
    for i, a in enumerate(balls):
        for b in balls[i+1:]:
            collide(a, b)
    for a in balls:
        a.walls()


def energy(balls):
    return sum(a.m * a.v.length_squared() for a in balls) / (2 * SCALE**2)
