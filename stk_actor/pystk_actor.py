import gymnasium as gym
from bbrl.agents import Agent
from .actors import Actor, SamplingActor, ArgmaxActor, MyWrapper
from stable_baselines3 import PPO
from .wrappers import DictToBoxActionWrapper, FilteredObservationWrapper
from pystk2_gymnasium import PolarObservations, ConstantSizedObservations
from pystk2_gymnasium.stk_wrappers import OnlyContinuousActionsWrapper

# Spécifications de l'environnement et du joueur
env_name = "supertuxkart/full-v0"
player_name = "Hatem"

# Chargement du modèle et préparation de l'agent
def get_actor(state, observation_space: gym.spaces.Space, action_space: gym.spaces.Space) -> Agent:
    model_path = "models/ppo_supertuxkart_3_updated_again.zip"
    model = PPO.load(model_path)
    
    actor = Actor(model,action_space)

    return actor

def get_wrappers():
    return [lambda env: ConstantSizedObservations(env),
            lambda env: PolarObservations(env),
            lambda env: OnlyContinuousActionsWrapper(env)]
