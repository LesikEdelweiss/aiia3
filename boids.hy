(import math)
(import pygame.math [Vector2])

(defn limit [vector maximum]
  (if (> (.length vector) maximum)
    (* (.normalize vector) maximum)
    vector))

(defn steering [direction velocity cfg]
  (if (> (.length-squared direction) 0)
    (limit (- (* (.normalize direction) cfg.MAX_SPEED) velocity) cfg.MAX_FORCE)
    (Vector2)))

(defn collision-time [position velocity center radius]
  (setv offset (- position center)
        a (.length-squared velocity))
  (if (= a 0)
    None
    (do
      (setv b (* 2 (.dot offset velocity))
            c (- (.length-squared offset) (* radius radius))
            discriminant (- (* b b) (* 4 a c)))
      (if (< discriminant 0)
        None
        (do
          (setv t (/ (- (- b) (math.sqrt discriminant)) (* 2 a)))
          (if (and (<= 0 t) (<= t 1)) t None))))))

(defn step [fish obstacles cfg]
  "Вычислить новый список (позиция, скорость) и число защитных отражений."
  (setv result [] hits 0)
  (for [[position velocity] fish]
    (setv center (Vector2) average-velocity (Vector2)
          separation (Vector2) avoidance (Vector2) count 0)
    (for [[other-position other-velocity] fish]
      (when (is-not position other-position)
        (setv difference (- other-position position)
              distance (.length difference))
        (when (< distance cfg.NEIGHBOR_RADIUS)
          (+= center other-position)
          (+= average-velocity other-velocity)
          (+= count 1))
        (when (and (> distance 0) (< distance cfg.SEPARATION_RADIUS))
          (+= separation (/ (- difference) (* distance distance))))))
    (setv acceleration (Vector2))
    (when (> count 0)
      (+= acceleration (* cfg.COHESION_WEIGHT
                           (steering (- (/ center count) position) velocity cfg)))
      (+= acceleration (* cfg.ALIGNMENT_WEIGHT
                           (steering (/ average-velocity count) velocity cfg))))
    (+= acceleration (* cfg.SEPARATION_WEIGHT (steering separation velocity cfg)))
    (setv ahead (+ position (* velocity 12)))
    (for [[x y radius] obstacles]
      (setv center-point (Vector2 x y)
            away (- ahead center-point)
            distance (.length away)
            safe-radius (+ radius cfg.FISH_RADIUS))
      (when (< distance (+ safe-radius cfg.OBSTACLE_RADIUS))
        (when (< distance 0.001)
          (setv away (- position center-point) distance (.length away)))
        (when (> distance 0)
          (+= avoidance (* (/ away distance)
                           (/ (- (+ safe-radius cfg.OBSTACLE_RADIUS) distance)
                              cfg.OBSTACLE_RADIUS))))))
    (+= acceleration (* cfg.OBSTACLE_WEIGHT (steering avoidance velocity cfg)))
    (setv new-velocity (limit (+ velocity acceleration) cfg.MAX_SPEED)
          first-time None hit-center None)
    (for [[x y radius] obstacles]
      (setv center-point (Vector2 x y)
            time (collision-time position new-velocity center-point
                                 (+ radius cfg.FISH_RADIUS 0.01)))
      (when (and (is-not time None) (or (is first-time None) (< time first-time)))
        (setv first-time time hit-center center-point)))
    (if (is first-time None)
      (setv new-position (+ position new-velocity))
      (do
        (setv new-position (+ position (* new-velocity (max 0 (- first-time 0.0001))))
              normal (.normalize (- new-position hit-center))
              new-velocity (- new-velocity (* 2 (.dot new-velocity normal) normal)))
        (+= hits 1)))
    (when (or (< new-position.x cfg.FISH_RADIUS)
              (> new-position.x (- cfg.WIDTH cfg.FISH_RADIUS)))
      (setv new-position.x (max cfg.FISH_RADIUS (min (- cfg.WIDTH cfg.FISH_RADIUS) new-position.x))
            new-velocity.x (- new-velocity.x)))
    (when (or (< new-position.y cfg.FISH_RADIUS)
              (> new-position.y (- cfg.HEIGHT cfg.FISH_RADIUS)))
      (setv new-position.y (max cfg.FISH_RADIUS (min (- cfg.HEIGHT cfg.FISH_RADIUS) new-position.y))
            new-velocity.y (- new-velocity.y)))
    (.append result #(new-position new-velocity)))
  #(result hits))
