class ScoringStrategy:
    def calculate_points(self, timing_error_ms):
        raise NotImplementedError

class EasyScoring(ScoringStrategy):
    def calculate_points(self, timing_error_ms):
        return 100 if timing_error_ms <= 120 else 50 if timing_error_ms <= 250 else 0

class MediumScoring(ScoringStrategy):
    def calculate_points(self, timing_error_ms):
        return 150 if timing_error_ms <= 80 else 75 if timing_error_ms <= 180 else 0

class HardScoring(ScoringStrategy):
    def calculate_points(self, timing_error_ms):
        return 200 if timing_error_ms <= 50 else 100 if timing_error_ms <= 120 else 0

class GameSession:
    def __init__(self, user_id, track_id, difficulty):
        self.user_id = user_id
        self.track_id = track_id
        self.difficulty = difficulty
        self.score = 0
        self.perfect_count = 0
        self.good_count = 0
        self.miss_count = 0

    def scoring_strategy(self):
        strategies = {"easy": EasyScoring, "medium": MediumScoring, "hard": HardScoring}
        return strategies.get(self.difficulty, EasyScoring)()

    def record_hit(self, timing_error_ms):
        points = self.scoring_strategy().calculate_points(abs(int(timing_error_ms)))
        self.score += points
        if points >= 100:
            self.perfect_count += 1
        elif points > 0:
            self.good_count += 1
        else:
            self.miss_count += 1
        return points
