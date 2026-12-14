import json
import random
import os
from dataclasses import dataclass, field, asdict
from typing import List, Optional

TRAITS = [
    "ZEALOUS", "GLUTTONOUS", "ABSTINENT", "SKEPTICAL", "DEVOUT",
    "SOCIABLE", "SOLITARY", "COWARD", "BLOODTHIRSTY", "MOURNFUL",
    "PROUD", "LOYAL", "DOUBTFUL", "DISLOYAL",
]

FIRST_NAMES = ["Sara", "Elias", "Miriam", "Jonah", "Ada", "Caleb", "Hannah", "Silas", "Ruth", "Amos", "Leah", "Gideon", "Naomi", "Tobias", "Esther", "Pietro", "Marta", "Luca", "Oda", "Ewan"]

@dataclass
class Follower:
    id: str
    name: str
    age: int
    trait: str
    zeal: int
    comfort: int
    obedience: int
    faction: Optional[str] = None
    knowledge: List[str] = field(default_factory=list)
    memory: List[str] = field(default_factory=list)

@dataclass
class Campaign:
    id: str
    seed: int
    turn: int
    max_turns: int
    mode: str
    zeal_pool: int
    comfort_pool: int
    strain: int
    flock_size: int
    followers: List[Follower]
    doctrines: List[dict] = field(default_factory=list)
    events: List[dict] = field(default_factory=list)
    current_scene: Optional[str] = None
    violations_log: List[dict] = field(default_factory=list)
    debug_skip_turn0: bool = False
    active_faction: Optional[dict] = None
    
    # Rituals
    haruspex_active: int = 0
    sacrifice_active: int = 0
    sacrifice_demand: int = 0
    haruspex_used_turn: bool = False
    sacrifice_used_turn: bool = False

    # Game Over / Coverup
    game_over: bool = False
    game_over_reason: str = ""
    coverup_turns: int = 0

    def to_dict(self):
        return asdict(self)

    def save_to_disk(self):
        with open("/sdcard/deflock_save.json", "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load_from_disk(cls):
        if not os.path.exists("/sdcard/deflock_save.json"):
            return None
        try:
            with open("/sdcard/deflock_save.json", "r") as f:
                d = json.load(f)
                
                if "active_faction" not in d: d["active_faction"] = None
                if "haruspex_active" not in d: d["haruspex_active"] = 0
                if "sacrifice_active" not in d: d["sacrifice_active"] = 0
                if "sacrifice_demand" not in d: d["sacrifice_demand"] = 0
                if "haruspex_used_turn" not in d: d["haruspex_used_turn"] = False
                if "sacrifice_used_turn" not in d: d["sacrifice_used_turn"] = False
                if "game_over" not in d: d["game_over"] = False
                if "game_over_reason" not in d: d["game_over_reason"] = ""
                if "coverup_turns" not in d: d["coverup_turns"] = 0
                    
                d["followers"] = [Follower(**fd) for fd in d["followers"]]
                return cls(**d)
        except Exception:
            return None

def _make_followers(rng: random.Random, n: int) -> List[Follower]:
    followers = []
    for i in range(n):
        followers.append(Follower(
            id=f"f{i:03d}", name=rng.choice(FIRST_NAMES), age=rng.randint(16, 68),
            trait=rng.choice(TRAITS), zeal=rng.randint(35, 65), comfort=rng.randint(35, 65), obedience=rng.randint(40, 70),
        ))
    return followers

def new_campaign(mode: str) -> Campaign:
    seed = random.randint(0, 2**31 - 1)
    rng = random.Random(seed)
    followers = _make_followers(rng, rng.randint(8, 14))
    return Campaign(
        id=f"c{seed:08x}", seed=seed, turn=0, max_turns=(999 if mode == "endless" else 24),
        mode=mode, zeal_pool=sum(f.zeal for f in followers), comfort_pool=sum(f.comfort for f in followers),
        strain=0, flock_size=len(followers), followers=followers, current_scene="creation"
    )