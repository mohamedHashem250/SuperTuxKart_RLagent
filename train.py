"""Train a PPO kart with the same race setup and dashboard used for testing."""

import argparse
import time
from collections import deque
from pathlib import Path
from statistics import fmean

from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.vec_env import DummyVecEnv, VecMonitor

from stk_actor.race_dashboard import RaceDashboard
from stk_actor.race_setup import HEIGHT, WIDTH, agent_frame, make_race_env


class TrainingProgressCallback(BaseCallback):
    """Report rollout rewards and RL state, with an optional live dashboard."""

    def __init__(self, difficulty, total_timesteps, log_every_rollouts,
                 log_every_steps, log_every_seconds, visualize):
        super().__init__()
        self.difficulty = difficulty
        self.total_timesteps = total_timesteps
        self.log_every_rollouts = log_every_rollouts
        self.log_every_steps = log_every_steps
        self.log_every_seconds = log_every_seconds
        self.visualize = visualize
        self.dashboard = None
        self.rollouts = 0
        self.episodes = 0
        self.recent_episode_rewards = deque(maxlen=20)
        self.reward_since_report = 0.0
        self.steps_since_report = 0
        self.steering = 0.0
        self.current_race_reward = 0.0
        self.last_report_step = 0
        self.last_report_time = time.monotonic()

    def _on_training_start(self):
        self.last_report_time = time.monotonic()
        print(f"[Training] started | target {self.total_timesteps} steps "
              f"| progress every {self.log_every_steps} steps or "
              f"{self.log_every_seconds:g} seconds", flush=True)
        if self.visualize:
            race = self.training_env.envs[0].unwrapped
            self.dashboard = RaceDashboard(WIDTH, HEIGHT, race.track,
                                           difficulty=self.difficulty)

    def _on_step(self):
        reward = float(self.locals["rewards"][0])
        self.reward_since_report += reward
        self.current_race_reward += reward
        self.steps_since_report += 1
        episode = self.locals["infos"][0].get("episode")
        if episode is not None:
            self.episodes += 1
            self.recent_episode_rewards.append(float(episode["r"]))
            self.current_race_reward = 0.0
        self.steering = (0.0 if self.locals["dones"][0]
                         else float(self.locals["clipped_actions"][0][1]))
        now = time.monotonic()
        if (self.num_timesteps - self.last_report_step >= self.log_every_steps
                or now - self.last_report_time >= self.log_every_seconds):
            self._report_progress("progress", now)
        if self.dashboard is None:
            return True
        race = self.training_env.envs[0].unwrapped
        return self.dashboard.update(agent_frame(race),
                                     race, steering=self.steering)

    def _on_rollout_end(self):
        self.rollouts += 1
        if self.rollouts % self.log_every_rollouts:
            return
        self._report_progress(f"rollout {self.rollouts}", time.monotonic())

    def _report_progress(self, label, now):
        race = self.training_env.envs[0].unwrapped
        agent = race.world.karts[race.kart_ix]
        mean_step_reward = self.reward_since_report / max(self.steps_since_report, 1)
        episode_reward = (f"{fmean(self.recent_episode_rewards):.2f}"
                          if self.recent_episode_rewards else "pending")
        total_distance = race.track.length * race.laps
        remaining = max(0.0, total_distance - race.progress[race.kart_ix])
        center_offset = float(race.get_observation(race.kart_ix, False)["center_path_distance"][0])
        print(f"[Training] {label} | steps {self.num_timesteps}/{self.total_timesteps} "
              f"| PPO epochs completed {self.model._n_updates} | episodes {self.episodes}", flush=True)
        print(f"  Reward: {mean_step_reward:+.3f}/step over last {self.steps_since_report} steps "
              f"| current race: {self.current_race_reward:+.2f} "
              f"| recent episode mean: {episode_reward}", flush=True)
        print(f"  RL state: rank {agent.position}/{len(race.world.karts)} "
              f"| speed {abs(agent.speed) * 3.6:.0f} km/h | steering {self.steering:+.2f} "
              f"| center offset {center_offset:+.2f} m | to finish {remaining:.0f} m",
              flush=True)
        self.reward_since_report = 0.0
        self.steps_since_report = 0
        self.last_report_step = self.num_timesteps
        self.last_report_time = now

    def close(self):
        if self.dashboard is not None:
            self.dashboard.close()
            self.dashboard = None


def main():
    parser = argparse.ArgumentParser(description="Train PPO on the USA race.")
    parser.add_argument("--difficulty", type=int, choices=(0, 1, 2), default=0,
                        help="AI opponent difficulty: 0=easy (default), 1=medium, 2=hard")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--timesteps", type=int, default=250_000)
    parser.add_argument("--rollout-steps", type=int, default=2048)
    parser.add_argument("--log-every-rollouts", type=int, default=1,
                        help="Print an additional summary every N rollouts (default: 1)")
    parser.add_argument("--log-every-steps", type=int, default=100,
                        help="Print progress after this many steps (default: 100)")
    parser.add_argument("--log-every-seconds", type=float, default=10.0,
                        help="Print progress after this many seconds (default: 10)")
    parser.add_argument("--headless", action="store_true",
                        help="Train without the dashboard for faster execution")
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).resolve().parent / "models" / "my_model",
                        help="Path for the trained PPO model")
    args = parser.parse_args()
    if (args.timesteps < 1 or args.rollout_steps < 2
            or args.log_every_rollouts < 1 or args.log_every_steps < 1
            or args.log_every_seconds <= 0):
        parser.error("timesteps and logging intervals must be positive; "
                     "--rollout-steps must be at least 2")

    envs = DummyVecEnv([lambda: make_race_env(args.difficulty,
                                               visualize=not args.headless)])
    envs = VecMonitor(envs)
    callback = TrainingProgressCallback(args.difficulty, args.timesteps,
                                        args.log_every_rollouts,
                                        args.log_every_steps, args.log_every_seconds,
                                        not args.headless)
    try:
        model = PPO("MlpPolicy", envs, verbose=1, n_steps=args.rollout_steps,
                    batch_size=min(64, args.rollout_steps), learning_rate=2.5e-4,
                    gamma=0.99, gae_lambda=0.95, device="cpu", seed=args.seed)
        model.learn(total_timesteps=args.timesteps, callback=callback)
        print(f"[Training] finished {model.num_timesteps} steps, "
              f"{model._n_updates} PPO epochs, {callback.episodes} completed races",
              flush=True)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        model.save(args.output)
        saved_path = args.output if args.output.suffix == ".zip" else Path(f"{args.output}.zip")
        print(f"Saved model to {saved_path}")
    finally:
        callback.close()
        envs.close()


if __name__ == "__main__":
    main()
