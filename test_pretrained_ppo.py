import argparse
from pathlib import Path

from stable_baselines3 import PPO
from stk_actor.race_dashboard import RaceDashboard
from stk_actor.race_setup import HEIGHT, WIDTH, agent_frame, make_race_env


def main():
    parser = argparse.ArgumentParser(description="Watch the pretrained PPO agent race AI opponents.")
    parser.add_argument("--difficulty", type=int, choices=(0, 1, 2), default=0,
                        help="AI opponent difficulty: 0=easy (default), 1=medium, 2=hard")
    parser.add_argument("--seed", type=int, default=None,
                        help="Race seed for a repeatable starting setup")
    parser.add_argument("--model", type=Path,
                        default=Path(__file__).resolve().parent / "models" / "ppo_supertuxkart.zip",
                        help="PPO model to evaluate (default: pretrained model)")
    args = parser.parse_args()

    env = make_race_env(difficulty=args.difficulty)
    dashboard = None
    try:
        # The archived training schedules cannot be decoded by this Python version.
        # They are needed for training, but prediction only uses the saved policy weights.
        model = PPO.load(
            args.model,
            device="cpu",
            custom_objects={
                "clip_range": lambda _: 0.2,
                "lr_schedule": lambda _: 0.0,
            },
        )
        obs, _ = env.reset(seed=args.seed)
        dashboard = RaceDashboard(WIDTH, HEIGHT, env.unwrapped.track,
                                  difficulty=args.difficulty)
        done = False
        steps = 0
        total_reward = 0.0

        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, _ = env.step(action)
            done = terminated or truncated
            steps += 1
            total_reward += reward
            if not dashboard.update(agent_frame(env.unwrapped),
                                    env.unwrapped, steering=float(action[1])):
                break

        rank = env.unwrapped.world.karts[env.unwrapped.kart_ix].position
        print(f"Episode ended after {steps} steps; RL Agent rank: {rank}/3; "
              f"total reward: {total_reward:.2f}")
    finally:
        if dashboard is not None:
            dashboard.close()
        env.close()


if __name__ == "__main__":
    main()
