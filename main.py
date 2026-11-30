"""Визуализация косяка рыб; расчёт движения находится в boids.hy."""

import argparse
import math
import random
from types import SimpleNamespace

import hy  # включает импорт файлов .hy
import pygame
from pygame.math import Vector2

import boids
import config


def settings(**changes):
    values = {name: getattr(config, name) for name in dir(config) if name.isupper()}
    values.update(changes)
    return SimpleNamespace(**values)


def create_fish(cfg, seed):
    rng = random.Random(seed)
    fish = []
    for _ in range(cfg.FISH_COUNT):
        for attempt in range(10000):
            position = Vector2(rng.uniform(cfg.FISH_RADIUS, cfg.WIDTH - cfg.FISH_RADIUS),
                               rng.uniform(cfg.FISH_RADIUS, cfg.HEIGHT - cfg.FISH_RADIUS))
            if all(position.distance_to((x, y)) > radius + cfg.FISH_RADIUS + 1
                   for x, y, radius in cfg.OBSTACLES):
                break
        else:
            raise ValueError("Не удалось разместить рыб: слишком много препятствий")
        angle = rng.uniform(0, 2 * math.pi)
        velocity = Vector2(math.cos(angle), math.sin(angle)) * rng.uniform(1.5, cfg.MAX_SPEED)
        fish.append((position, velocity))
    return fish


def draw(screen, fish, cfg, step, paused=False, trails=None):
    screen.fill((10, 42, 60))
    for x, y, radius in cfg.OBSTACLES:
        pygame.draw.circle(screen, (80, 102, 107), (x, y), radius)
        pygame.draw.circle(screen, (130, 151, 150), (x, y), radius, 2)
    if trails:
        for trail in trails:
            if len(trail) > 1:
                pygame.draw.lines(screen, (30, 93, 108), False, trail, 1)
    for position, velocity in fish:
        direction = velocity.normalize() if velocity.length_squared() else Vector2(1, 0)
        side = Vector2(-direction.y, direction.x)
        points = [position + direction * cfg.FISH_RADIUS,
                  position - direction * cfg.FISH_RADIUS * 0.8 + side * cfg.FISH_RADIUS * 0.5,
                  position - direction * cfg.FISH_RADIUS * 0.8 - side * cfg.FISH_RADIUS * 0.5]
        pygame.draw.polygon(screen, (100, 222, 230), points)
    font = pygame.font.Font(None, 24)
    label = f"Step: {step}  Fish: {len(fish)}  Space: pause  R: restart  T: trails  Esc: quit"
    if paused:
        label += "  PAUSED"
    screen.blit(font.render(label, True, (235, 245, 245)), (12, 10))


def main():
    parser = argparse.ArgumentParser(description="Симуляция косяка рыб с препятствиями")
    parser.add_argument("--seed", type=int, default=config.SEED, help="начальное значение генератора")
    parser.add_argument("--steps", type=int, default=0, help="завершить после N шагов (0 — без ограничения)")
    parser.add_argument("--screenshot", help="сохранить последний кадр в PNG")
    args = parser.parse_args()
    if args.steps < 0:
        parser.error("--steps должен быть неотрицательным")

    cfg = settings()
    pygame.init()
    screen = pygame.display.set_mode((cfg.WIDTH, cfg.HEIGHT))
    pygame.display.set_caption("Boids: fish and obstacles")
    clock = pygame.time.Clock()
    fish = create_fish(cfg, args.seed)
    trails = [[] for _ in fish]
    step = 0
    paused = False
    show_trails = False
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_t:
                    show_trails = not show_trails
                elif event.key == pygame.K_r:
                    fish = create_fish(cfg, args.seed)
                    trails = [[] for _ in fish]
                    step = 0
        if not running:
            break
        if not paused:
            fish, _ = boids.step(fish, cfg.OBSTACLES, cfg)
            step += 1
            if show_trails:
                for trail, (position, _) in zip(trails, fish):
                    trail.append((position.x, position.y))
                    del trail[:-40]
        draw(screen, fish, cfg, step, paused, trails if show_trails else None)
        pygame.display.flip()
        if args.steps and step >= args.steps:
            break
        clock.tick(cfg.FPS)
    if args.screenshot:
        draw(screen, fish, cfg, step, paused, trails if show_trails else None)
        pygame.image.save(screen, args.screenshot)
    pygame.quit()


if __name__ == "__main__":
    main()
