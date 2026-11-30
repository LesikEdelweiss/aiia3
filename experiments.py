"""Воспроизводимые эксперименты без открытия окна: python experiments.py."""

import json
from pathlib import Path

import pygame

import main


SCENARIOS = {
    "baseline": {},
    "few_obstacles": {"OBSTACLES": [(500, 350, 45)]},
    "dense_obstacles": {"OBSTACLES": [(240, 180, 55), (500, 180, 65), (760, 180, 55),
                                      (240, 480, 60), (500, 480, 75), (760, 480, 60)]},
    "small_radius": {"NEIGHBOR_RADIUS": 35},
    "strong_cohesion": {"COHESION_WEIGHT": 2.0, "ALIGNMENT_WEIGHT": 0.6,
                        "SEPARATION_WEIGHT": 1.0},
    "weak_avoidance": {"OBSTACLE_WEIGHT": 0.3},
    "strong_avoidance": {"OBSTACLE_WEIGHT": 5.0},
}
STEPS = 1000
SAMPLE_EVERY = 20


def measure(fish, cfg):
    """Число соседей, размер крупнейшей группы и согласованность направлений."""
    links = [[] for _ in fish]
    for i, (position, _) in enumerate(fish):
        for j in range(i + 1, len(fish)):
            if position.distance_to(fish[j][0]) < cfg.NEIGHBOR_RADIUS:
                links[i].append(j)
                links[j].append(i)
    seen = set()
    largest = 0
    for i in range(len(fish)):
        if i in seen:
            continue
        stack = [i]
        seen.add(i)
        size = 0
        while stack:
            current = stack.pop()
            size += 1
            for neighbor in links[current]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
        largest = max(largest, size)
    directions = [v.normalize() for _, v in fish if v.length_squared() > 0]
    polarization = sum(directions, pygame.Vector2()).length() / len(fish)
    return sum(map(len, links)) / len(fish), largest, polarization


def run(name, changes, output):
    cfg = main.settings(**changes)
    fish = main.create_fish(cfg, cfg.SEED)
    if name == "baseline":
        save_frame(output / "start.png", fish, cfg, 0)
    observations = []
    reflections = 0
    min_clearance = float("inf")
    max_speed = 0
    for step in range(1, STEPS + 1):
        fish, hits = main.boids.step(fish, cfg.OBSTACLES, cfg)
        reflections += hits
        for position, velocity in fish:
            max_speed = max(max_speed, velocity.length())
            for x, y, radius in cfg.OBSTACLES:
                clearance = position.distance_to((x, y)) - radius - cfg.FISH_RADIUS
                min_clearance = min(min_clearance, clearance)
                if clearance < -1e-6:
                    raise AssertionError(f"Рыба пересекла препятствие: {name}, шаг {step}")
        if step % SAMPLE_EVERY == 0:
            observations.append(measure(fish, cfg))
    if name in ("baseline", "dense_obstacles"):
        save_frame(output / f"{name}.png", fish, cfg, STEPS)
    averages = [sum(row[i] for row in observations) / len(observations) for i in range(3)]
    return {
        "scenario": name,
        "seed": cfg.SEED,
        "steps": STEPS,
        "fish": cfg.FISH_COUNT,
        "obstacles": cfg.OBSTACLES,
        "neighbor_radius": cfg.NEIGHBOR_RADIUS,
        "weights": {"cohesion": cfg.COHESION_WEIGHT, "alignment": cfg.ALIGNMENT_WEIGHT,
                    "separation": cfg.SEPARATION_WEIGHT, "obstacle": cfg.OBSTACLE_WEIGHT},
        "mean_neighbors": round(averages[0], 3),
        "mean_largest_group": round(averages[1], 3),
        "mean_polarization": round(averages[2], 3),
        "safety_reflections": reflections,
        "min_clearance": round(min_clearance, 4),
        "max_speed": round(max_speed, 4),
    }


def save_frame(path, fish, cfg, step):
    surface = pygame.Surface((cfg.WIDTH, cfg.HEIGHT))
    main.draw(surface, fish, cfg, step)
    pygame.image.save(surface, path)


def main_experiments():
    output = Path("results")
    output.mkdir(exist_ok=True)
    pygame.font.init()
    results = []
    for name, changes in SCENARIOS.items():
        result = run(name, changes, output)
        results.append(result)
        print(json.dumps(result, ensure_ascii=False), flush=True)
    (output / "experiments.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main_experiments()
