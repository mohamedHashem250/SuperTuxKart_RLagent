# SuperTuxKart RL

**Introduction to Artificial Intelligence course project · University of South Alabama**

This project adapts the [original SuperTuxKart RL repository](https://github.com/h4tem/SuperTuxKart-RL) into a focused, visual three-kart racing demonstration. A reinforcement learning (RL) agent drives Tux against two computer-controlled opponents. The repository includes a pretrained policy for testing and a script for training a new policy.

![RL Agent race dashboard](docs/report_assets/race_dashboard.png)

## The game

[SuperTuxKart](https://supertuxkart.net/) is an open-source kart racing game. Our race uses its underwater **Abyss** track, displayed as **USA Race** in the dashboard. Tux must finish one lap ahead of Nolok and Sara while handling bends, track boundaries, obstacles, and moving opponents. The default opponent difficulty is easy; medium and hard are available as options.

The dashboard follows Tux and shows the course map, race position, distance to the finish, speed, steering, and gaps to the other karts. Its image is for people watching the race; the policy itself uses numeric observations.

## RL model

The controller is [Stable-Baselines3 PPO](https://github.com/DLR-RM/stable-baselines3) with an MLP policy. Each game step supplies a **46-value observation** built from velocity, steering capability, road-center offset, forward direction, and upcoming path geometry. The policy outputs two continuous controls: acceleration in `[0, 1]` and steering in `[-1, 1]`. Rewards favor forward progress, a better race position, and finishing.

The scripts have distinct roles:

| Script | Purpose |
| --- | --- |
| `train.py` | Starts a **new** PPO policy, learns from repeated races, and saves `models/my_model.zip`. |
| `test_pretrained_ppo.py` | Loads the bundled `models/ppo_supertuxkart.zip` policy and runs a race without training. |

The bundled pretrained checkpoint is the same file published in the [original project's models directory](https://github.com/h4tem/SuperTuxKart-RL/tree/main/models). It is separate from any model produced by the current `train.py`.

## Install

The current setup was tested on **Linux/WSL2 with Python 3.14**. A graphical desktop or WSLg is needed to view races. From this repository's root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The first PySTK2 launch may download SuperTuxKart game assets from GitHub, so allow internet access for that initial run. The game engine is supplied through `pystk2-gymnasium`; a separate SuperTuxKart desktop installation is not needed for these scripts.

### Common startup problems

- **`ModuleNotFoundError` for `pystk2`, Gymnasium, or PPO:** activate the virtual environment and rerun `python -m pip install -r requirements.txt`. Use `python -m pip` so packages go into the same interpreter that runs the scripts.
- **Game asset download or DNS error:** connect to the internet and retry the first launch. PySTK2 needs to obtain its assets before it can initialize a race.
- **Old checkpoint schedule deserialization warning:** load the pretrained model through `test_pretrained_ppo.py`. That script supplies replacement schedules for the archived checkpoint when running under newer Python.
- **No game window:** run in a graphical Linux session or WSLg. For training without graphics, use `--headless`. PPO uses the CPU in these scripts.

## Run

Watch the bundled agent race:

```bash
python test_pretrained_ppo.py --seed 1
```

Train a new agent with the same race and dashboard:

```bash
python train.py --timesteps 250000
```

For faster training without the window:

```bash
python train.py --headless --timesteps 250000
```

Training prints current reward and RL state every **100 steps or 10 seconds**, whichever comes first. Adjust the interval with `--log-every-steps` or `--log-every-seconds`. To watch a model trained by the current script, run:

```bash
python test_pretrained_ppo.py --model models/my_model.zip
```

A short training run only checks that the pipeline works; it will not necessarily produce a competitive driver.

## Visualization improvements in this version

- A larger race view and a side dashboard shared by training and testing.
- Tux, Nolok, and Sara have distinct karts and clear labels.
- The camera follows the **RL Agent** as its race position changes.
- A track map, distance to finish, rival gaps, speed, and steering make decisions easier to inspect.
- Opponent difficulty is configurable, and training reports live reward and state in the terminal.

For a concise explanation of the architecture, see the [Word report](docs/SuperTuxKart_RL_Project_Report.docx) and [PowerPoint presentation](docs/SuperTuxKart_RL_Presentation.pptx). In repeatable easy-AI examples with the bundled policy, seed 1 finished **1st/3** and seed 0 finished **3rd/3**; these are examples, not a measured win rate.

To rebuild those two documents from their scripts, install the optional authoring packages with `python -m pip install python-docx Pillow python-pptx`, then run `python docs/report_assets/build_report.py` and `python docs/presentation_assets/build_presentation.py`.

## Sources and acknowledgment

- **Original project and pretrained model:** [h4tem/SuperTuxKart-RL](https://github.com/h4tem/SuperTuxKart-RL). The original repository supplied the starting code and the pretrained checkpoint; this course project adds the current race setup, visualization, and training/test workflow.
- **Game and engine:** [SuperTuxKart](https://supertuxkart.net/) and its [GitHub source](https://github.com/supertuxkart/stk-code).
- **RL implementation:** [Stable-Baselines3](https://github.com/DLR-RM/stable-baselines3) PPO and `pystk2-gymnasium`.
