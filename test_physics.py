import unittest
from physics import Ball, V, collide, energy, step
from main import scene


class PhysicsTests(unittest.TestCase):
    def test_equal(self):
        a,b = scene(0)
        for _ in range(430):
            step([a,b])
        self.assertEqual(a.v, V())
        self.assertEqual(b.v, V(220,0))

    def test_unequal(self):
        a,b = scene(1)
        for _ in range(300):
            step([a,b])
        self.assertAlmostEqual(a.v.x,-170)
        self.assertAlmostEqual(b.v.x,85)

    def test_oblique(self):
        a = Ball((100,100),(240,-20),25,2)
        b = Ball((130,140),(-60,30),25,4)
        momentum = a.m*a.v+b.m*b.v
        initial = energy([a,b])
        collide(a,b)
        self.assertLess((a.m*a.v+b.m*b.v-momentum).length(),1e-8)
        self.assertAlmostEqual(initial,energy([a,b]))
        self.assertNotEqual(a.v.y,-20)

    def test_wall(self):
        a = Ball((20,100),(-200,44),20,1)
        step([a])
        self.assertEqual(a.v,V(200,44))

    def test_many(self):
        balls = scene(2)
        initial = energy(balls)
        for _ in range(14400):
            step(balls)
        self.assertAlmostEqual(initial,energy(balls),places=9)


if __name__ == "__main__":
    unittest.main()
