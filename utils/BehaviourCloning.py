import pickle
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from tqdm import tqdm
import os
from stk_actor.wrappers import FilteredObservationWrapper

class BCModel(nn.Module):

    # Ce modèle est conçu pour être identique à la branche "actor"
    # de la MlpPolicy par défaut (FlattenExtractor puis MlpExtractor
    # avec net_arch = dict(pi=[64, 64], vf=[64, 64]) et enfin une couche linéaire).

    def __init__(self, obs_dim, action_dim):
        """
        :param obs_dim: Dimension de l'observation aplatie.
        :param action_dim: Dimension de l'action (ici 7, pour [acceleration, steer, brake, drift, fire, nitro, rescue]).
        """
        super(BCModel, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, 64),
            nn.Tanh(),
            nn.Linear(64, 64),
            nn.Tanh(),
            nn.Linear(64, action_dim)
        )

    def forward(self, x):
        return self.net(x)



def prepare_dataset(dataset_paths, action_to_keep, all_tracks, add_map=False, all_keys=None, keys_to_remove=None):
    """
    Convertit le dataset en tableaux NumPy X et Y, en supprimant certaines clés des observations.

    Args:
        - dataset_path: Chemin du fichier pickle contenant les données.
        - action_to_keep: Liste des actions à prédire.
        - all_keys: Liste complète des clés d'observation disponibles (avec leur dimension).
        - keys_to_remove: Liste des clés à exclure des observations.

    Returns:
        - X: Numpy array contenant les observations (filtrées).
        - Y: Numpy array contenant les actions.
    """

    datasets = []
    track_names = []

    for dataset_path in dataset_paths:
        track_name = os.path.basename(dataset_path).replace("dataset_", "").replace(".pkl", "")
        track_names.append(track_name)
        with open(dataset_path, "rb") as f:
            dataset = pickle.load(f)
        print(f"[INFO] Preparing {len(dataset['observations'])} observations and {len(dataset['bot_actions'])} actions")
        datasets.append(dataset)

    print(f"Track names {track_names}")

    obs_list = []
    act_list = []

    # Calcul de la taille de chaque variable dans all_keys
    key_sizes = {
        "velocity": 3,
        "center_path_distance": 1,
        "max_steer_angle": 1,
        "front": 3,
        "center_path": 3,
        "paths_start": 15,
        "paths_width": 5,
        "paths_end": 15,
        "skeed_factor": 1,
        "energy": 1,
        "attachment" : 10,
        "attachment_time_left" : 1
    }

    # Vérifier que toutes les clés sont bien dans la liste des clés disponibles
    if keys_to_remove is not None and all_keys is not None:
        keys_to_remove = [k for k in keys_to_remove if k in all_keys]  # Évite les erreurs si une clé n'existe pas
        # Trouver les indices des valeurs à supprimer
        cols_to_remove = []
        index = 0
        for key in all_keys:
            if key in keys_to_remove:
                cols_to_remove.extend(range(index, index + key_sizes[key]))  # Ajoute les indices de la variable entière
            index += key_sizes[key]  

    for dataset, track_name in zip(datasets, track_names):
        if add_map:
            track_index = all_tracks.index(track_name) 
        for obs, a in zip(dataset["observations"], dataset["bot_actions"]):
            obs_vec = np.array(obs).flatten()  # Transformation en vecteur 1D
            # Supprimer les colonnes inutiles
            if keys_to_remove is not None and all_keys is not None:
                obs_vec = np.delete(obs_vec, cols_to_remove, axis=0)

            if add_map:
                track_one_hot = np.zeros(len(all_tracks), dtype=np.float32)
                track_one_hot[track_index] = 1.0
                obs_vec = np.concatenate([obs_vec, track_one_hot])

            obs_list.append(obs_vec)

            act_vec = np.concatenate([np.array(a[action]).flatten() for action in action_to_keep])
            act_list.append(act_vec)

    X = np.stack(obs_list)  # Shape: (num_samples, obs_dim)
    Y = np.stack(act_list)  # Shape: (num_samples, action_dim)

    print(f"Observation shape : {X.shape}, Action shape : {Y.shape}")
    return X, Y


def train_bc_model(X, Y, num_epochs=10, batch_size=64, lr=1e-3, model_save_path="bc_model.pth"):

    obs_dim = X.shape[1]
    action_dim = Y.shape[1] 

    device = "cuda" if torch.cuda.is_available() else "cpu"

    model = BCModel(obs_dim, action_dim)
    model.to(device)
    optimizer = optim.AdamW(model.parameters(), lr=lr)
    criterion = nn.MSELoss()
    
    X_tensor = torch.tensor(X, dtype=torch.float32, device=device)
    Y_tensor = torch.tensor(Y, dtype=torch.float32, device=device)

    dataset_size = X_tensor.shape[0]
    print(f"Dataset size : {dataset_size}")    
    losses = []
    for epoch in range(num_epochs):
        permutation = torch.randperm(dataset_size)
        epoch_loss = 0.0
        for i in range(0, dataset_size, batch_size):
            indices = permutation[i:i+batch_size]
            batch_X = X_tensor[indices]
            batch_Y = Y_tensor[indices]
            optimizer.zero_grad()
            predictions = model(batch_X)
            loss = criterion(predictions, batch_Y)
            loss.backward()
            optimizer.step()
            epoch_loss += loss.item() * batch_X.size(0)
        epoch_loss /= dataset_size
        losses.append(epoch_loss)
        print(f"Epoch {epoch+1}/{num_epochs} - Loss: {epoch_loss:.4f}")
    
    torch.save(model.state_dict(), model_save_path)
    print(f"BCModel sauvegardé dans '{model_save_path}'")
    return model, losses


def load_bc_weights_into_ppo(ppo_model, bc_model_path):
    """
    Charge les poids du modèle BC dans la branche "actor" de la politique PPO.
    On suppose que le PPO a été créé avec "MlpPolicy" (configuration par défaut)
    et que la partie actor est définie dans ppo_model.policy.mlp_extractor.policy_net et action_net.
    """
    bc_state = torch.load(bc_model_path, map_location=ppo_model.device)
    ppo_state = ppo_model.policy.state_dict()
    
    new_state = {}
    # Mapping des poids de BCModel vers la branche actor de la PPO MlpPolicy
    new_state["mlp_extractor.policy_net.0.weight"] = bc_state["net.0.weight"]
    new_state["mlp_extractor.policy_net.0.bias"]   = bc_state["net.0.bias"]
    new_state["mlp_extractor.policy_net.2.weight"] = bc_state["net.2.weight"]
    new_state["mlp_extractor.policy_net.2.bias"]   = bc_state["net.2.bias"]
    new_state["action_net.weight"]                 = bc_state["net.4.weight"]
    new_state["action_net.bias"]                   = bc_state["net.4.bias"]
    
    ppo_state.update(new_state)
    ppo_model.policy.load_state_dict(ppo_state)
    print("Poids du BCModel chargés dans la branche actor de la PPO MlpPolicy.")
    return ppo_model
