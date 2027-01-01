import numpy as np
from scipy.spatial.distance import euclidean
from bsm import BSM

class TrustEngine:
    def __init__(self, initial_trust=100.0, decay_rate=12.0, recovery_rate=1.0):
        self.trust_scores = {}
        self.decay_rate = decay_rate
        self.recovery_rate = recovery_rate

    def evaluate_bsms(self, bsms: list[BSM]) -> dict[str, float]:
        n = len(bsms)

        # Initialize new nodes with baseline trust
        for bsm in bsms:
            if bsm.vehicle_id not in self.trust_scores:
                self.trust_scores[bsm.vehicle_id] = 100.0

        if n < 2:
            return self.trust_scores

        penalty_accumulator = {bsm.vehicle_id: 0.0 for bsm in bsms}

        # Pairwise multi-factor correlation checks
        for i in range(n):
            for j in range(i + 1, n):
                b1, b2 = bsms[i], bsms[j]

                # Factor 1: Position Similarity (inverse distance)
                dist = euclidean([b1.x, b1.y], [b2.x, b2.y])
                pos_sim = max(0.0, 1.0 - (dist / 10.0))

                # Factor 2: Trajectory Similarity (speed difference)
                speed_diff = abs(b1.speed - b2.speed)
                traj_sim = max(0.0, 1.0 - (speed_diff / 5.0))

                # Factor 3: Message & Timestamp Synchronization
                payload_match = 1.0 if b1.payload == b2.payload else 0.0
                time_delta = abs(b1.timestamp - b2.timestamp)
                time_sync = max(0.0, 1.0 - (time_delta / 0.05))

                # Weighted Composite Correlation Score
                correlation = (0.4 * pos_sim) + (0.3 * traj_sim) + (0.3 * payload_match * time_sync)

                # Flag high pairwise correlation (> 0.75)
                if correlation > 0.75:
                    penalty_accumulator[b1.vehicle_id] += correlation
                    penalty_accumulator[b2.vehicle_id] += correlation

        # Apply trust updates
        for bsm in bsms:
            vid = bsm.vehicle_id
            penalty = penalty_accumulator[vid]

            if penalty > 0:
                self.trust_scores[vid] -= penalty * self.decay_rate
            else:
                self.trust_scores[vid] += self.recovery_rate

            # Clamp scores within [0.0, 100.0]
            self.trust_scores[vid] = max(0.0, min(100.0, self.trust_scores[vid]))

        return self.trust_scores