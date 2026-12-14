import random

def apply_drift(campaign, action):
    for f in campaign.followers:
        zeal_d = 0
        comfort_d = 0
        
        # 1. Scene Response
        if action == "comply":
            zeal_d -= 3
            comfort_d += 2
        elif action == "refuse":
            if f.zeal > 60:
                zeal_d += 2
            else:
                zeal_d -= 4
            comfort_d -= 3
        elif action == "social":
            zeal_d += 1
            comfort_d += 1
        elif action == "decree":
            zeal_d -= 2
            comfort_d -= 1
            
        # 2. Trait Modifiers (Scene Response)
        if f.trait == "DEVOUT" and zeal_d < 0:
            zeal_d = int(zeal_d * 0.5)
        if f.trait == "SOCIABLE":
            if action == "refuse": comfort_d -= 2
            if action == "comply": comfort_d += 1
        if f.trait == "SOLITARY":
            if action == "refuse": comfort_d += 2
            if action == "comply": comfort_d -= 1
        if f.trait == "PROUD" and action == "decree":
            zeal_d -= 1
            
        # 3. Trait Passive Drift
        if f.trait == "ZEALOUS":
            if f.zeal > 50: zeal_d += 1
            else: zeal_d -= 1
        elif f.trait == "DEVOUT":
            zeal_d -= 1
        elif f.trait == "DISLOYAL" and action == "decree":
            zeal_d -= 2
            
        # 4. Random Drift
        rng = random.Random(campaign.seed + campaign.turn + int(f.id[1:]))
        zeal_d += rng.randint(-1, 1)
        comfort_d += rng.randint(-1, 1)
        
        # Clamp and apply
        f.zeal = max(0, min(100, f.zeal + zeal_d))
        f.comfort = max(0, min(100, f.comfort + comfort_d))
        
    # Update Pools
    campaign.zeal_pool = sum(f.zeal for f in campaign.followers)
    campaign.comfort_pool = sum(f.comfort for f in campaign.followers)
    
    # 5. Attrition Check
    if campaign.followers:
        avg_comfort = campaign.comfort_pool / len(campaign.followers)
        if avg_comfort < 25:
            weakest = min(campaign.followers, key=lambda x: x.comfort + x.zeal)
            if weakest.trait != "LOYAL" or weakest.comfort < 15:
                campaign.followers.remove(weakest)
                campaign.flock_size = len(campaign.followers)
                campaign.events.append({
                    "turn": campaign.turn, 
                    "kind": "attrition", 
                    "text": f"{weakest.name} has left the flock. The hardship was too much to bear."
                })
                campaign.zeal_pool = sum(f.zeal for f in campaign.followers)
                campaign.comfort_pool = sum(f.comfort for f in campaign.followers)