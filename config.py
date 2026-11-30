"""Параметры среды и поведения. Скорости заданы в пикселях за шаг."""

WIDTH = 1000
HEIGHT = 700
FISH_COUNT = 40
FISH_RADIUS = 7
MAX_SPEED = 3.0
MAX_FORCE = 0.12
NEIGHBOR_RADIUS = 75
SEPARATION_RADIUS = 25
OBSTACLE_RADIUS = 65  # расстояние от поверхности камня
COHESION_WEIGHT = 0.8
ALIGNMENT_WEIGHT = 1.0
SEPARATION_WEIGHT = 1.6
OBSTACLE_WEIGHT = 3.0
FPS = 60
SEED = 42

# Координаты центра и радиус каждого камня, в пикселях.
OBSTACLES = [(350, 210, 48), (650, 220, 60), (500, 460, 65)]
