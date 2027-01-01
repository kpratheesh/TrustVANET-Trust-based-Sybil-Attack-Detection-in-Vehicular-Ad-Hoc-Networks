from bsm import BSM

class MitigationEngine:
    def __init__(self):
        self.dropped_count = 0
        self.accepted_count = 0

    def filter_bsms(self, bsms: list[BSM], flagged_sybils: set[str]) -> list[BSM]:
        """
        Application Layer Filter: Drops messages coming from flagged Sybil nodes.
        """
        valid_bsms = []
        for bsm in bsms:
            if bsm.vehicle_id in flagged_sybils:
                self.dropped_count += 1
            else:
                self.accepted_count += 1
                valid_bsms.append(bsm)
        return valid_bsms
    