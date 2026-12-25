"""Editorial copy for the public research index. Paths are relative to the hub."""
WORKS = {
    "RoboTenon": {
        "area": "Lifelong Agents",
        "summary": "A modular runtime for comparing robot policies, planners and verifiers on the same tasks.",
        "featured": ["Quickstart", "Architecture"],
        "intro": "RoboTenon runs robot policies through interchangeable workflows. Hold the tasks and success criteria fixed, change one component and inspect the execution traces to see where the outcomes diverge.",
        "repos": {"RoboTenon": ("code", "Code", "Run experiments, collect traces and compare outcomes in simulation or on robots.")},
        "links": {"Quickstart": "https://github.com/Intelligent-Interaction/RoboTenon/blob/main/docs/quickstart.md", "Architecture": "https://github.com/Intelligent-Interaction/RoboTenon/blob/main/docs/architecture.md", "中文": "https://github.com/Intelligent-Interaction/RoboTenon/blob/main/README.zh-CN.md"},
        "guide": """Run three test episodes on a CPU with Python 3.10 or later on macOS or Linux. The demo runs without weights or robot hardware.

```bash
cd code
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
Tenon run --batch --config docs/tutorials/examples/cpu-demo.json --run-id first-run --output-dir runs --save-traces
```

Open `runs/first-run/summary.json`. Expect three completions, three successes and zero errors. The [benchmark guide](https://github.com/Intelligent-Interaction/RoboTenon/blob/main/docs/benchmarks.md) covers evaluation beyond the CPU example.""",
        "related": "[MOST](../MOST/) provides a policy and task-specific evaluation environment. [PiPER](../PiPER/) provides a hardware-specific workflow for dual-arm experiments."
    },
    "CausGround": {
        "area": "Lifelong Agents",
        "summary": "Causal graphs capture when actions can succeed and what they change, helping agents plan in new settings.",
        "featured": ["Paper", "Project", "Data"],
        "intro": "CausGround compares interaction outcomes to learn action preconditions and effects. Given a goal, it reasons backward to find prerequisites and forward to predict state changes. The planner can reuse this knowledge without updating its model weights.",
        "repos": {"CausGround": ("code", "Code", "Build and query causal graphs for planning and interaction reasoning.")},
        "links": {"Paper": "https://arxiv.org/abs/2610.29702", "Data": "https://huggingface.co/datasets/YijunShen/CausGround", "Project": "https://causground.github.io/"},
        "guide": """Try a planning query with the included RoboCasa graph. Run it from this folder.

```bash
cd code
python3 -m causground query --env robocasa --task "Put the bread into the basket." --mode causal --output outputs/robocasa-task
```

Read `outputs/robocasa-task/context.txt` for the planner input. Inspect `subgraph.json` in the same folder to trace the supporting evidence. The source README also explains how to build a graph from VirtualHome trajectories.""",
        "related": "[SWITCH](../SWITCH/) tests action reasoning on real interfaces. [MOST](../MOST/) studies how a policy remembers object changes while it acts."
    },
    "HEPTA": {
        "area": "Lifelong Agents",
        "summary": "A week-long household scenario tests how a robot remembers requests and adapts as routines change.",
        "featured": ["Project"],
        "intro": "HEPTA follows a household over seven days. In Week 01, a family prepares for Christmas. As the home changes, a robot needs to remember earlier requests, revise its plans and finish tasks across days.",
        "repos": {"HEPTA": ("website", "Website source", "Explore the seven-day scenario and the project website.")},
        "links": {"Project": "https://intelligent-interaction.github.io/HEPTA/"},
        "guide": """Open the project website to follow Week 01. The public repository contains the website. The benchmark implementation and evaluation protocol are still in development.

To preview the site locally, use GitHub CLI to download the video release, then run the following commands from this folder.

```bash
cd website
gh release download site-media-01 --repo Intelligent-Interaction/HEPTA --pattern '*.mp4' --dir site/media
python3 -m http.server 8000 --bind 127.0.0.1 --directory site
```

Open [localhost](http://localhost:8000/) in your browser.""",
        "related": "[SWITCH](../SWITCH/) focuses on the outcome of individual interactions. [MOST](../MOST/) studies how a robot policy remembers changes across multiple steps."
    },
    "SWITCH": {
        "area": "Lifelong Agents",
        "summary": "A video benchmark for reasoning about physical controls, predicting outcomes and detecting errors.",
        "featured": ["Paper", "Data", "Diamond"],
        "intro": "SWITCH tests how models interpret physical controls, predict what an action will change and check the outcome in first-person videos. The original benchmark covers 1,170 videos across nine scene categories.",
        "repos": {
            "SWITCH-website": ("website", "Website source", "Browse recorded interactions and contribute new cases."),
            "SWITCH-Diamond": ("diamond", "Diamond", "Curation protocol for a planned set of 300 challenges."),
        },
        "links": {"Paper": "https://aclanthology.org/2026.findings-emnlp.1127/", "Data": "https://huggingface.co/datasets/BAAI-Agents/SWITCH", "Project": "https://switch-tci-world.poisedbead8.chatgpt.site", "Evaluation": "https://github.com/BAAI-Agents/SWITCH"},
        "guide": """Start with a video on the project page. Identify the initial device state, the control the person used and the visible evidence that the device responded. Use the original SWITCH dataset and evaluation repository to reproduce the benchmark.

**Diamond release status** · The Diamond repository currently documents the selection criteria. Its target is 300 questions. Examples, final counts and evaluation code are pending.

To preview the community site locally with Node.js, run these commands from this folder.

```bash
cd website
node scripts/preview.mjs
```

The original SWITCH code lives in BAAI-Agents. Its GitHub counts are excluded from this index.""",
        "related": "[CausGround](../CausGround/) uses SWITCH to test whether learned action preconditions and effects help a model reason about physical controls."
    },
    "A2-JEPA": {
        "title": "A²-JEPA",
        "area": "World Models & Memory",
        "summary": "Action excitation and inverse dynamics help JEPA world models predict how different actions change the same scene.",
        "featured": ["Paper", "Project", "Code"],
        "intro": "If every demonstration shows a drawer opening, how can a robot learn to close it? A²-JEPA varies expert actions during data collection, then trains an inverse dynamics head to infer the executed action from consecutive latent states. At test time, the world model uses the original planner without the inverse dynamics head.",
        "repos": {},
        "links": {
            "Paper": "https://arxiv.org/abs/2612.28528",
            "Project": "https://jinnnn.dev/a2-jepa/",
            "Code": "https://github.com/lijin686686/a2-jepa",
        },
        "guide": """Watch the drawer example on the project page, then follow the [evaluation guide](https://github.com/lijin686686/a2-jepa#evaluate-the-released-weights) to test a [released checkpoint](https://huggingface.co/lj24/a2-jepa).

Across seven simulated Meta-World tasks and five training seeds, average planning success on goals outside the expert trajectories rose from **23.9%** with expert demonstrations to **71.9%** with action excitation and inverse dynamics.""",
        "related": "[MOST](../MOST/) tracks what has already changed during a task. A²-JEPA predicts what could change under different actions."
    },
    "MOST": {
        "area": "World Models & Memory",
        "summary": "A vision-language-action policy tracks object states and task progress during long-horizon manipulation.",
        "featured": ["Paper", "Project", "Policy", "Simulator"],
        "intro": "MOST keeps a memory of object states and completed steps inside a vision-language-action policy. This lets earlier observations guide the next movement even when an object has left the camera view.",
        "repos": {
            "MOST-vla": ("policy", "Policy", "Train, export and evaluate the memory-augmented policy."),
            "MOST-RoboCasa": ("simulator", "Simulator", "Measure progress on 32 RoboCasa365 composite tasks and three RoboCasa-Long tasks.")
        },
        "links": {"Paper": "https://arxiv.org/abs/2611.00734", "Data": "https://huggingface.co/datasets/diqihe666/robocasa_long", "Project": "https://most-vla.github.io/"},
        "guide": """Start with the policy README for shared setup. Keep policy inference and simulation in separate Python environments. Both evaluation tracks use the MOST simulator and its task-progress metrics.

1. Inspect [memory.py](https://github.com/Intelligent-Interaction/MOST-vla/blob/main/most/models/vla/memory.py) to see how the policy represents history.
2. Follow the [RoboCasa365 guide](https://github.com/Intelligent-Interaction/MOST-vla/blob/main/docs/robocasa365/README.md) for composite tasks or the [RoboCasa-Long guide](https://github.com/Intelligent-Interaction/MOST-vla/blob/main/docs/robocasa_long/README.md) for longer sequences.
3. If using this checkout, the simulator is in `../simulator` relative to the policy root. The upstream guide uses `third_party/most-robocasa` for a separate checkout.""",
        "related": "[CausGround](../CausGround/) represents how actions change the world. MOST tracks which changes have already occurred in the current task."
    },
    "PiPER": {
        "display": "EEG-RLHF on PiPER",
        "area": "Human–AI Symbiosis",
        "summary": "Brain signals help train a reward model from human preferences. The robot needs no EEG input at deployment.",
        "featured": ["Method", "Code"],
        "intro": "Our PiPER experiments study how human feedback can guide a dual-arm robot. In the EEG-RLHF training pipeline, paired trajectories and EEG responses help train a reward model. The policy can then learn from the reward model and run without an EEG sensor. The repository also includes synchronized data collection, dataset conversion and π0.5 fine-tuning.",
        "repos": {"lerobot_piper": ("code", "Code", "Inspect the dual-arm integration, training scripts and inference examples.")},
        "links": {"Method": "https://github.com/Intelligent-Interaction/lerobot_piper/blob/dev/docs/source/eeg_rlhf.mdx", "Examples": "https://github.com/Intelligent-Interaction/lerobot_piper/tree/dev/examples/piper", "Training": "https://github.com/Intelligent-Interaction/lerobot_piper/tree/dev/scripts/train_piper"},
        "guide": """Review the data contract before working with hardware. The current pipeline uses three RGB streams at 30 FPS and 14-dimensional dual-arm state and action vectors.

1. Inspect the [robot adapter](https://github.com/Intelligent-Interaction/lerobot_piper/tree/dev/src/lerobot/robots/bi_piper).
2. Match camera names, dataset versions and local paths to the examples. The original configuration includes machine-specific paths.
3. Check a recorded episode offline before considering hardware deployment. The repository uses the `dev` branch. Model weights and recorded datasets are separate.""",
        "related": "[RoboTenon](../RoboTenon/) shows how to compare workflows and inspect execution traces in a CPU test environment."
    },
}
