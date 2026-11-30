"""Shared race settings for PPO training and evaluation."""

import gymnasium as gym
import pystk2
from pystk2_gymnasium import AgentSpec, ConstantSizedObservations, PolarObservations
from pystk2_gymnasium.envs import STKRaceEnv
from pystk2_gymnasium.stk_wrappers import OnlyContinuousActionsWrapper

from stk_actor.wrappers import DictToBoxActionWrapper, FilteredObservationWrapper


WIDTH = 1280
HEIGHT = 720
TRACK = "abyss"
OBSERVATION_KEYS = (
    "velocity", "center_path_distance", "max_steer_angle",
    "front", "center_path", "paths_start", "paths_width", "paths_end",
)


class VisualRaceEnv(STKRaceEnv):
    """Render one camera per race position for selecting the RL kart view."""

    def warmup_race(self):
        # STK's camera slots follow race positions, not fixed player IDs.
        # Hide STK's own HUD and large kart nameplates; the dashboard labels
        # every racer without covering the road.
        self.config.overlay = False
        self.config.players[0].name = ""
        self.config.players[0].camera_mode = pystk2.PlayerConfig.CameraMode.ON
        for index, kart in ((1, "nolok"), (2, "sara_the_racer")):
            player = self.config.players[index]
            player.name = ""
            player.kart = kart
            player.camera_mode = pystk2.PlayerConfig.CameraMode.ON
        super().warmup_race()


def agent_frame(race):
    """Select the camera for the RL kart's current race position."""
    frames = race._stk.race.render_data
    position = race.world.karts[race.kart_ix].position
    if not 1 <= position <= len(frames):
        raise RuntimeError(f"RL kart position {position} has no matching camera")
    return frames[position - 1].image


def make_race_env(difficulty=0, visualize=True):
    """Build the same action and observation spaces for training and testing."""
    graphics = None
    if visualize:
        graphics = pystk2.GraphicsConfig.hd()
        graphics.screen_width = WIDTH
        graphics.screen_height = HEIGHT
        graphics.display = False

    env = gym.wrappers.TimeLimit(
        VisualRaceEnv(
            agent=AgentSpec(use_ai=False, name="RL Agent", kart="tux",
                            color=0.15, rank_start=0),
            track=TRACK,
            difficulty=difficulty,
            render_mode="human" if visualize else None,
            use_subprocess=False,
            graphics_config=graphics,
            num_cameras=3 if visualize else 0,
        ),
        max_episode_steps=1500,
    )
    env = OnlyContinuousActionsWrapper(PolarObservations(ConstantSizedObservations(env)))
    env = FilteredObservationWrapper(env, OBSERVATION_KEYS)
    return DictToBoxActionWrapper(env)
