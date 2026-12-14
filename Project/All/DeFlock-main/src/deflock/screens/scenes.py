from dataclasses import dataclass
from typing import List
import random

@dataclass
class Scene:
    id: str
    name: str
    prose_variants: List[str]
    compelled_action: str
    compelled_object: str
    conditions: List[str]
    social_action: str
    social_object: str
    withdrawable: bool
    sacrificeable: bool
    weight: float = 1.0

SCENES = {
    "creation": Scene("creation", "The First Dawn", ["The flock gathers in the dirt. They look to you for meaning. You have nothing to give them but your words."], "speak", "a blessing", ["always"], "speak", "a blessing", True, False),
    "feast_new_moon": Scene("feast_new_moon", "The Feast of the New Moon", ["The table is set under the new moon. The elder lifts a cup."], "eat", "flesh", ["on new moons"], "speak", "with the elder", True, True, 1.5),
    "sabbath_dispute": Scene("sabbath_dispute", "The Sabbath Dispute", ["A field lies half-harvested. The flock looks to you. It is the day of rest."], "work", "the field", ["on the day of rest"], "pray", "with the flock", False, False),
    "stranger_door": Scene("stranger_door", "The Stranger at the Door", ["A traveller stands at the gate. The flock watches."], "speak", "with the stranger", ["in the presence of outsiders"], "give", "alms without speaking", False, False),
    "funeral": Scene("funeral", "The Funeral", ["A body lies on the bier. The mourners wait for your hand."], "touch", "the dead", ["while in grief"], "speak", "a blessing", False, True),
    "sick_bed": Scene("sick_bed", "The Sick Bed", ["A child lies feverish. The mother holds the door open."], "touch", "the sick", ["while sick"], "pray", "over the sick", True, False),
    "marriage_alliance": Scene("marriage_alliance", "The Marriage Alliance", ["A neighbouring elder offers their daughter. The flock waits."], "marry", "the outsider", ["when married"], "speak", "terms instead", False, True),
    "elders_council": Scene("elders_council", "The Elders' Council", ["The elders are seated. They wait for you to speak."], "speak", "a ruling", ["always"], "speak", "a ruling", False, False),
    "blood_rite": Scene("blood_rite", "The Blood Rite", ["The beast is bound. The knife is in your hand."], "touch", "blood", ["on feast days"], "pray", "over the offering", False, True),
    "childrens_lesson": Scene("childrens_lesson", "The Children's Lesson", ["The children are seated in rows. They are waiting to be taught."], "touch", "the children", ["always"], "give", "a coin and a word", True, False),
    "alone_hour": Scene("alone_hour", "The Alone Hour", ["The fire is low. No one is watching. The cup is at your elbow."], "drink", "wine", ["when alone"], "pray", "instead", True, False),
    "grief_encounter": Scene("grief_encounter", "The Grief Encounter", ["A widow sits at her door. She has not eaten in three days."], "fast", "with the grieving", ["while in grief"], "eat", "to comfort them", True, False),
    "wandering_preacher": Scene("wandering_preacher", "The Wandering Preacher", ["A preacher has arrived with a new doctrine. He asks to be heard."], "speak", "with them", ["in the presence of outsiders"], "give", "a coin and a blessing", True, False),
}

SPECIAL_EVENTS = {
    "mutiny": Scene("mutiny", "The Mutiny", ["The elders have gathered. They do not look pleased. 'Your laws contradict themselves,' they say. 'How can we follow a broken book?'"], "speak", "a ruling", ["always"], "give", "a coin", False, False),
    "starvation": Scene("starvation", "The Starving Winter", ["The pantry is empty. The flock looks gaunt. They need food, but the earth is frozen."], "eat", "flesh", ["while sick"], "fast", "with them", True, False),
    "zealotry": Scene("zealotry", "The Fanatics", ["The flock is feverish. They have begun to carve your verses into their own skin. They demand a new law."], "touch", "blood", ["on feast days"], "pray", "over them", True, True),
}

def pick_scene(campaign, turn_offset=0) -> str:
    turn = campaign.turn + turn_offset
    if turn == 0:
        return "creation"
    
    rng = random.Random(campaign.seed * 1000 + turn)
    
    if campaign.strain > 70 and rng.random() < 0.6:
        return "mutiny"
    if (campaign.comfort_pool / max(campaign.flock_size, 1)) < 25 and rng.random() < 0.6:
        return "starvation"
    if (campaign.zeal_pool / max(campaign.flock_size, 1)) > 80 and rng.random() < 0.6:
        return "zealotry"
        
    ids = [k for k in SCENES.keys() if k != "creation"]
    weights = [SCENES[i].weight for i in ids]
    return rng.choices(ids, weights=weights, k=1)[0]

def get_scene_data(scene_id: str) -> Scene:
    if scene_id in SPECIAL_EVENTS:
        return SPECIAL_EVENTS[scene_id]
    return SCENES.get(scene_id, SCENES["elders_council"])

def scene_prose(scene_id: str, seed: int, turn: int) -> str:
    scene = get_scene_data(scene_id)
    rng = random.Random(seed * 2000 + turn * 7 + 17)
    return rng.choice(scene.prose_variants)