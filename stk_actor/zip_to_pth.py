import torch
from stable_baselines3 import PPO


# 2) Recharge le modèle depuis le zip
model_loaded = PPO.load("../models/test_multienv4_ravencrest")

# 3) Récupère le state_dict PyTorch de la policy
policy_state_dict = model_loaded.policy.state_dict()

# 4) Sauvegarde le state_dict dans un .pth
torch.save(policy_state_dict, "pystk_actor.pth")

