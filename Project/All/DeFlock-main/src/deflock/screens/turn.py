from deflock.engine.state import Campaign
from deflock.engine.scenes import pick_scene, get_scene_data
from deflock.engine.drift import apply_drift
from deflock.engine.doctrine import check_action_violation, check_contradictions
from deflock.engine.factions import check_faction_formation, resolve_faction

def resolve(campaign: Campaign, action: str, new_doctrine: dict = None):
    turn = campaign.turn
    
    # Ritual Intercepts
    if action == "haruspicy" and not campaign.haruspex_used_turn:
        campaign.haruspex_used_turn = True
        campaign.haruspex_active += 1
        campaign.comfort_pool = max(0, campaign.comfort_pool - 8)
        campaign.zeal_pool = min(100 * campaign.flock_size, campaign.zeal_pool + 8)
        campaign.events.append({"turn": turn, "kind": "action", "text": "You read the entrails. Comfort -8, Zeal +8."})
        return campaign
        
    if action == "sacrifice" and not campaign.sacrifice_used_turn:
        campaign.sacrifice_used_turn = True
        campaign.sacrifice_active += 2
        campaign.sacrifice_demand = 2
        campaign.comfort_pool = max(0, campaign.comfort_pool - 30)
        campaign.zeal_pool = min(100 * campaign.flock_size, campaign.zeal_pool + 8)
        campaign.events.append({"turn": turn, "kind": "action", "text": "You perform a human sacrifice. Comfort -30, Zeal +8."})
        return campaign

    events = []

    if new_doctrine:
        campaign.doctrines.append(new_doctrine)
        events.append({"turn": turn, "kind": "doctrine", "text": f"Published: '{new_doctrine['verse']}'"})
        
        conflicts = check_contradictions(campaign, new_doctrine)
        if conflicts > 0:
            strain_added = conflicts * 20
            campaign.strain += strain_added
            events.append({"turn": turn, "kind": "violation", "text": f"CONTRADICTION! Strain +{strain_added}."})
    else:
        if action != "decree" and turn > 0:
            campaign.strain += 2

    if action == "comply":
        scene = get_scene_data(campaign.current_scene)
        events.append({"turn": turn, "kind": "action", "text": f"You {scene.compelled_action} {scene.compelled_object}."})
        violated = check_action_violation(campaign, scene.compelled_action, scene.compelled_object)
        if violated:
            events.append({"turn": turn, "kind": "violation", "text": f"HERESY! You broke: '{violated[0]['verse']}'"})
            campaign.violations_log.append({"turn": turn, "doctrine": violated[0]})
            campaign.zeal_pool = max(0, campaign.zeal_pool - 30)
    elif action == "refuse":
        events.append({"turn": turn, "kind": "action", "text": "You refuse the world's demands."})
    elif action == "social":
        events.append({"turn": turn, "kind": "action", "text": "You converse with the flock."})
    elif action == "decree":
        events.append({"turn": turn, "kind": "action", "text": "You withdraw to write."})
    elif action == "coverup":
        if campaign.strain > 20:
            campaign.strain = max(0, campaign.strain - 20)
            campaign.coverup_turns = 3
            events.append({"turn": turn, "kind": "action", "text": "You hide the contradictions. The flock is placated. For now."})
        else:
            events.append({"turn": turn, "kind": "action", "text": "You try to cover up the flaws, but the flock doesn't buy it."})
    elif action == "purge":
        if not campaign.active_faction and campaign.strain < 40:
            events.append({"turn": turn, "kind": "action", "text": "You call for a purge, but the flock is unified. Nothing happens."})
        elif not campaign.active_faction and campaign.strain >= 40:
            removed = campaign.followers[:2]
            campaign.followers = campaign.followers[2:]
            campaign.flock_size = len(campaign.followers)
            campaign.zeal_pool += 20
            campaign.strain = max(0, campaign.strain - 30)
            events.append({"turn": turn, "kind": "action", "text": f"You purge dissenters ({removed[0].name}, {removed[1].name})."})

    campaign.events.extend(events)
    
    if turn > 0:
        apply_drift(campaign, action)
        
    if campaign.active_faction:
        resolve_faction(campaign, action)
    else:
        check_faction_formation(campaign)
        
    # End of Turn Cleanup
    campaign.haruspex_used_turn = False
    campaign.sacrifice_used_turn = False
    if campaign.haruspex_active > 0: campaign.haruspex_active -= 1
    if campaign.sacrifice_active > 0: campaign.sacrifice_active -= 1
    if campaign.sacrifice_demand > 0: campaign.sacrifice_demand -= 1
    
    # Coverup Burst
    if campaign.coverup_turns > 0:
        campaign.coverup_turns -= 1
        if campaign.coverup_turns == 0:
            campaign.strain += 40
            campaign.events.append({"turn": turn, "kind": "violation", "text": "COVERUP BURST! The flock discovers the hidden contradictions. Strain +40."})

    # Win / Loss Checks
    if campaign.strain >= 80:
        campaign.game_over = True
        campaign.game_over_reason = "schism"
        
    elif campaign.flock_size <= 20:
        campaign.game_over = True
        campaign.game_over_reason = "collapse"
        
    campaign.turn += 1

    if campaign.mode == "campaign" and campaign.turn > campaign.max_turns:
        campaign.game_over = True
        campaign.game_over_reason = "year_end"
        return campaign
        
    if campaign.game_over:
        return campaign

    campaign.current_scene = pick_scene(campaign)
    return campaign