import gymnasium as gym
from gymnasium import spaces
from gymnasium.spaces import Box
import numpy as np


import numpy as np
import gymnasium as gym


class TrackOneHotWrapper(gym.ObservationWrapper):
    """
    Wrapper qui ajoute un vecteur one-hot représentant la map courante aux observations
    """
    def __init__(self, env):
        super().__init__(env)
        # Récupérer la liste des tracks depuis l'environnement
        self.tracks = env.unwrapped.TRACKS
        self.num_tracks = len(self.tracks)

        # Créer le nouvel espace d'observation qui inclut le one-hot des tracks
        # On récupère les dimensions de l'espace d'observation original
        original_space = self.env.observation_space
        original_low = original_space.low
        original_high = original_space.high

        # On ajoute les dimensions pour le vecteur one-hot (0 ou 1 pour chaque track)
        new_low = np.concatenate([original_low, np.zeros(self.num_tracks)])
        new_high = np.concatenate([original_high, np.ones(self.num_tracks)])

        # On définit le nouvel espace
        self.observation_space = spaces.Box(
            low=new_low,
            high=new_high,
            dtype=np.float32
        )

    def observation(self, obs):
        # Créer le vecteur one-hot pour la track courante
        current_track = self.env.unwrapped.current_track
        track_index = self.tracks.index(current_track)
        track_one_hot = np.zeros(self.num_tracks, dtype=np.float32)
        track_one_hot[track_index] = 1.0

        # Concaténer les observations originales avec le vecteur one-hot
        return np.concatenate([obs, track_one_hot])



class FilteredObservationWrapper(gym.ObservationWrapper):
    """
    Wrapper permettant de garder uniquement les observations présentes dans keys_to_keep
    Gère à la fois les espaces Box et Discrete
    """
    def __init__(self, env, keys_to_keep):
        super().__init__(env)
        self.keys_to_keep = keys_to_keep

        # Filtrage des dimensions et transformation en espace Box
        low = []
        high = []
        for key in keys_to_keep:
            space = self.env.observation_space[key]
            if isinstance(space, spaces.Box):
                low.extend(space.low.flatten())
                high.extend(space.high.flatten())
            elif isinstance(space, spaces.Discrete):
                # Pour un espace discret de taille n, on crée un vecteur one-hot de taille n
                low.extend([0] * space.n)
                high.extend([1] * space.n)
            else:
                raise ValueError(f"Espace d'observation non supporté pour la clé {key}: {type(space)}")

        # Définir le nouvel espace d'observation comme un Box 1D
        self.observation_space = spaces.Box(
            low=np.asarray(low, dtype=np.float32),
            high=np.asarray(high, dtype=np.float32),
            dtype=np.float32,
        )

    def observation(self, observation):
        # Filtrage des clés et conversion en vecteur 1D
        filtered_values = []
        for key in self.keys_to_keep:
            value = observation[key]
            if isinstance(self.env.observation_space[key], spaces.Box):
                # print(key, len(value.flatten()))
                filtered_values.append(value.flatten())
            elif isinstance(self.env.observation_space[key], spaces.Discrete):
                # Conversion de la valeur discrète en one-hot
                one_hot = np.zeros(self.env.observation_space[key].n, dtype=np.float32)
                one_hot[value] = 1.0
                # print(key, len(one_hot))
                filtered_values.append(one_hot)
        return np.concatenate(filtered_values)

# class FilteredObservationWrapper(gym.ObservationWrapper):
#     """
#     Wrapper permettant de garder uniquement les observations présentes dans keys_to_keep
#     """
#     def __init__(self, env, keys_to_keep):
#         super().__init__(env)
#         self.keys_to_keep = keys_to_keep

#         # Filtrage des dimensions et transformation en espace Box
#         low = []
#         high = []
#         for key in keys_to_keep:
#             space = self.env.observation_space[key]
#             low.extend(space.low.flatten())
#             high.extend(space.high.flatten())

#         # Définir le nouvel espace d'observation comme un Box 1D
#         self.observation_space = spaces.Box(low=np.array(low), high=np.array(high), dtype=np.float32)

#     def observation(self, observation):
#         # Filtrage des clés et conversion en vecteur 1D
#         # for key in self.keys_to_keep:
#         #     print(key, len(observation[key].flatten()))
#         filtered_values = [observation[key].flatten() for key in self.keys_to_keep]
#         return np.concatenate(filtered_values)

class DictToBoxActionWrapper(gym.ActionWrapper):
    """
    Wrapper permettant de passer d'un dictionnaire d'actions à des actions sous forme matricielle pour PPO après
    """
    def __init__(self, env):
        super().__init__(env)
        # Définir l'espace d'action en tant que Box 1D qui combine l'accélération et la direction
        self.action_space = Box(
            low=np.array([0.0, -1.0], dtype=np.float32),
            high=np.array([1.0, 1.0], dtype=np.float32),
            dtype=np.float32,
        )

    def action(self, action):
        # Diviser l'action en 'acceleration' et 'steer' à partir du vecteur 1D
        return {
            'acceleration': np.array([action[0]], dtype=np.float32),
            'steer': np.array([action[1]], dtype=np.float32)
        }


# class DictToBoxActionWrapper2(gym.ActionWrapper):
#     """
#     Wrapper permettant de passer d'un dictionnaire d'actions à des actions sous forme matricielle pour PPO après
#     """
#     def __init__(self, env):
#         super().__init__(env)
#         # Définir l'espace d'action en tant que Box 1D qui combine l'accélération et la direction
#         self.action_space = Box(low=np.array([0.95,-1,0]), high=np.array([1.0,1.0,1]), dtype=np.float32)

#     def action(self, action):
#         # Diviser l'action en 'acceleration' et 'steer' à partir du vecteur 1D
#         action = {'acceleration': np.array(action[0], dtype=np.float32), 'steer': np.array([action[1]], dtype=np.float32),
#                 'nitro' : 1, 'fire' : 1, 'drift' : int(action[2]>0.5), 'rescue' : 0, 'brake': 0}
#         return action
