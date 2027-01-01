import numpy as np
from scipy.spatial.distance import euclidean
from bsm import BSM

class SybilDetector:
    def __init__(self, sigma_multiplier=2.0):
        self.sigma_multiplier = sigma_multiplier

    def get_adaptive_threshold(self, trust_scores: dict[str, float]) -> float:
        """
        Calculates dynamic adaptive threshold = mean - (2 * std_dev).
        Clamped between 10.0 and 80.0 to prevent runaway thresholds.
        """
        scores = list(trust_scores.values())
        if not scores:
            return 50.0

        mean = float(np.mean(scores))
        std = float(np.std(scores))

        # Adaptive boundary formula: mu - 2*sigma
        threshold = mean - (self.sigma_multiplier * std)
        return max(10.0, min(80.0, threshold))

    def detect_sybil_clusters(self, trust_scores: dict[str, float]) -> set[str]:
        """
        Flags identities sitting below the dynamic adaptive threshold.
        """
        threshold = self.get_adaptive_threshold(trust_scores)
        flagged_nodes = {vid for vid, score in trust_scores.items() if score < threshold}
        return flagged_nodes

    def run_naive_baseline(self, bsms: list[BSM], distance_threshold=8.0) -> set[str]:
        """
        Naive single-factor baseline detector (distance check only).
        """
        naive_flagged = set()
        n = len(bsms)
        for i in range(n):
            for j in range(i + 1, n):
                dist = euclidean([bsms[i].x, bsms[i].y], [bsms[j].x, bsms[j].y])
                if dist < distance_threshold:
                    naive_flagged.add(bsms[i].vehicle_id)
                    naive_flagged.add(bsms[j].vehicle_id)
        return naive_flagged