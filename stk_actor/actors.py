import gymnasium as gym
import torch
import numpy as np
from bbrl.agents import Agent

class MyWrapper(gym.ActionWrapper):
    def __init__(self, env, option: int):
        super().__init__(env)
        self.option = option

    def action(self, action):
        return action

# Liste des sous-variables que je veux concaténer
OBS_SUBVAR_NAMES = [
    "velocity",
    "center_path_distance",
    "max_steer_angle",
    "front",
    "center_path",
    "paths_start",
    "paths_width",
    "paths_end",
]

def gather_obs_from_workspace(workspace, t, prefix="env/env_obs/"):
    """
    Rassemble en un seul vecteur 1D toutes les sous-observations
    mentionnées dans OBS_SUBVAR_NAMES, dans l'ordre donné.
    """
    arrays = []
    for subvar in OBS_SUBVAR_NAMES:
        full_var_name = prefix + subvar
        # Récupération du tenseur dans la workspace
        data_t = workspace.get(full_var_name, t)  # -> torch.Tensor               +
        arrays.append(data_t.flatten())
    # Concaténation en un seul tableau 1D
    obs = np.concatenate(arrays)
    return obs


class Actor(Agent):
    """BBRL Actor compatible avec les modèles PPO de Stable Baselines3"""

    def __init__(self, model, action_space: gym.Space):
        super().__init__()
        self.model = model
        self.action_space = action_space

    def forward(self, t: int):
        # Récupérer l'observation en concaténant toutes les sous-variables
        obs = gather_obs_from_workspace(self.workspace, t, prefix="env/env_obs/")

        # obs est maintenant un np.array 1D que le PPO saura lire
        # (sous réserve que c'est bien la même structure que lors de l'entraînement)
        action, _states = self.model.predict(obs, deterministic=True)

        # `action` peut être un int, ou un vecteur d'int, etc.
        # Mais dans STK, l'action attend un dict (acceleration, brake, drift, ...).
        # --> Il faut faire la transformation "action PPO" => "dict"

        # Pour illustrer, supposons que 'action' est un array de 7 éléments
        # [accel, brake, drift, fire, nitro, rescue, steer], dans le même ordre
        # qu'on a défini lors de l'entraînement. 
        # EXEMPLE simplifié:
        # action = [0.8, 0, 1, 1, 0, 0, -0.4]

        # On crée le dict "acceleration, brake, drift, ..." manuellement
        act_dict = {
            "acceleration": action[0],
            "brake": 0,
            "drift": 0,
            "fire": 0,
            "nitro": 0,
            "rescue": 0,
            "steer": action[1]
        }

        # Ensuite, on découpe chaque champ en un tenseur distinct :
        for k, v in act_dict.items():
            # Choix: int => LongTensor, float => FloatTensor
            if isinstance(v, (int, np.integer)):
                tensor_v = torch.LongTensor([v])
            else:
                tensor_v = torch.FloatTensor([v])
            self.set((f"action/{k}", t), tensor_v)


class SamplingActor(Agent):
    """Samples random actions"""

    def __init__(self, action_space: gym.Space):
        super().__init__()
        self.action_space = action_space

    def forward(self, t: int):
        sample = self.action_space.sample()  
        # sample est un OrderedDict, ex:
        # {
        #   'acceleration': array([0.8685806], dtype=float32),
        #   'brake': 0,
        #   'drift': 1,
        #   'fire': 1,
        #   'nitro': 1,
        #   'rescue': 0,
        #   'steer': array([-0.42069033], dtype=float32),
        # }

        # Pour chaque sous-champ, on convertit en tenseur et on le stocke dans
        # ("action/nom_champ", t).

        for k, v in sample.items():
            # Convertissons la valeur v en torch.Tensor
            #   - si c'est un int/np.int64 => LongTensor
            #   - si c'est un float/np.float => FloatTensor
            #   - si c'est un np.array => from_numpy etc.
            if isinstance(v, np.ndarray):
                # On suppose que c'est un float, alors:
                # -> c'est un tenseur de shape [1, ...]
                tensor_v = torch.from_numpy(v).float().unsqueeze(0)
            elif isinstance(v, (int, np.integer)):
                tensor_v = torch.LongTensor([v])
            elif isinstance(v, (float, np.floating)):
                tensor_v = torch.FloatTensor([v])
            else:
                # Autre cas improbable
                raise ValueError(f"Type inconnu pour la clé {k}: {type(v)}")

            self.set((f"action/{k}", t), tensor_v)



class ArgmaxActor(Agent):
    """Actor that computes the action"""

    def forward(self, t: int):
        # Selects the best actions according to the policy
        pass
