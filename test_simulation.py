import unittest

from pygame import Vector2

import main


class SimulationTests(unittest.TestCase):
    def test_swept_collision_and_reflection(self):
        cfg = main.settings(OBSTACLES=[(100, 100, 20)], MAX_SPEED=10,
                            MAX_FORCE=0, FISH_RADIUS=5)
        fish = [(Vector2(70, 100), Vector2(10, 0))]
        updated, hits = main.boids.step(fish, cfg.OBSTACLES, cfg)
        self.assertEqual(hits, 1)
        self.assertGreaterEqual(updated[0][0].distance_to((100, 100)), 25)
        self.assertLess(updated[0][1].x, 0)

    def test_synchronous_update(self):
        cfg = main.settings()
        fish = main.create_fish(cfg, 42)
        forward, _ = main.boids.step(fish, cfg.OBSTACLES, cfg)
        reverse, _ = main.boids.step(list(reversed(fish)), cfg.OBSTACLES, cfg)
        for (p1, v1), (p2, v2) in zip(forward, reversed(reverse)):
            self.assertLess(p1.distance_to(p2), 1e-8)
            self.assertLess(v1.distance_to(v2), 1e-8)

    def test_500_steps_no_overlaps_or_excess_speed(self):
        cfg = main.settings()
        fish = main.create_fish(cfg, 42)
        for _ in range(500):
            fish, _ = main.boids.step(fish, cfg.OBSTACLES, cfg)
            for position, velocity in fish:
                self.assertLessEqual(velocity.length(), cfg.MAX_SPEED + 1e-8)
                self.assertTrue(cfg.FISH_RADIUS <= position.x <= cfg.WIDTH - cfg.FISH_RADIUS)
                self.assertTrue(cfg.FISH_RADIUS <= position.y <= cfg.HEIGHT - cfg.FISH_RADIUS)
                for x, y, radius in cfg.OBSTACLES:
                    self.assertGreaterEqual(position.distance_to((x, y)) + 1e-6,
                                            radius + cfg.FISH_RADIUS)


if __name__ == "__main__":
    unittest.main()
