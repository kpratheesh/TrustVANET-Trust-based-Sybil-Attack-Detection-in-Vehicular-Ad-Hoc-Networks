import random
import time
import numpy as np
from bsm import BSM


class TrafficSimulator:

  def __init__(
      self,
      num_honest=10,
      num_sybil=4,
      gps_noise_std=2.0,
      scenario="Normal Attack",
  ):
    self.num_honest = num_honest
    self.num_sybil = num_sybil
    self.gps_noise_std = gps_noise_std
    self.scenario = scenario
    self.step_count = 0
    self.ground_truth_sybils = set()

    # Initialize honest vehicles
    self.vehicles = {}
    for i in range(num_honest):
      vid = f"V10{i}"
      self.vehicles[vid] = {
          "x": random.uniform(0, 100),
          "y": (
              random.uniform(10, 20)
              if scenario == "Traffic Jam (Edge Case)"
              else random.uniform(0, 100)
          ),
          "speed": (
              random.uniform(1, 3)
              if scenario == "Traffic Jam (Edge Case)"
              else random.uniform(15, 25)
          ),
          "heading": 0.0,
          "payload": f"MSG_HONEST_{i}",
      }

    # Initialize physical transceiver base for the Sybil attacker
    self.sybil_base = {
        "x": 50.0,
        "y": 50.0,
        "speed": 20.0,
        "heading": 0.0,
        "payload": "ALERT_ACCIDENT_AHEAD",
    }

  def step(self) -> tuple[list[BSM], set[str]]:
    self.step_count += 1
    current_time = time.time()
    bsm_list = []

    # 1. Update kinematics and generate BSMs for honest vehicles
    for vid, state in self.vehicles.items():
      dt = 0.1
      state["x"] += state["speed"] * dt

      # Inject Gaussian GPS position drift
      noisy_x = state["x"] + np.random.normal(0, self.gps_noise_std)
      noisy_y = state["y"] + np.random.normal(0, self.gps_noise_std)

      bsm_list.append(
          BSM(
              vehicle_id=vid,
              x=noisy_x,
              y=noisy_y,
              speed=max(0.0, state["speed"] + np.random.normal(0, 0.2)),
              heading=state["heading"],
              timestamp=current_time,
              seq_num=self.step_count,
              payload=(
                  state["payload"]
                  if self.scenario != "Traffic Jam (Edge Case)"
                  else f"SLOW_TRAFFIC_{vid}"
              ),
          )
      )

    # 2. Generate broadcast clones for Sybil identities
    if self.scenario != "No Attack":
      dt = 0.1
      self.sybil_base["x"] += self.sybil_base["speed"] * dt

      for s in range(self.num_sybil):
        sybil_id = f"V90{s}"
        self.ground_truth_sybils.add(sybil_id)

        # Clones originate from the exact same physical position with minor hardware variance
        noisy_x = self.sybil_base["x"] + np.random.normal(0, 0.3)
        noisy_y = self.sybil_base["y"] + np.random.normal(0, 0.3)

        bsm_list.append(
            BSM(
                vehicle_id=sybil_id,
                x=noisy_x,
                y=noisy_y,
                speed=max(
                    0.0, self.sybil_base["speed"] + np.random.normal(0, 0.05)
                ),
                heading=self.sybil_base["heading"],
                timestamp=current_time,
                seq_num=self.step_count,
                payload=self.sybil_base["payload"],  # Identical spoofed payload
            )
        )

    return bsm_list, self.ground_truth_sybils