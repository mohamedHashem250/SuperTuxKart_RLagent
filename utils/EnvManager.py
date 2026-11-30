import gymnasium as gym
from pystk2_gymnasium import AgentSpec
from pystk2_gymnasium import PolarObservations, ConstantSizedObservations
from pystk2_gymnasium.stk_wrappers import OnlyContinuousActionsWrapper
from stk_actor.wrappers import FilteredObservationWrapper, DictToBoxActionWrapper, TrackOneHotWrapper

# os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

class EnvManager():
    @staticmethod
    def make_env(track, keys_to_keep):
        def _init():
            env = gym.make(
                "supertuxkart/full-v0",
                agent=AgentSpec(use_ai=False, name="Hatem"),
                render_mode=None,
                track=track
            )
            env = OnlyContinuousActionsWrapper(PolarObservations(ConstantSizedObservations(env)))
            env = FilteredObservationWrapper(env, keys_to_keep)
            env = DictToBoxActionWrapper(env)
            env = TrackOneHotWrapper(env)  

            return env
        return _init