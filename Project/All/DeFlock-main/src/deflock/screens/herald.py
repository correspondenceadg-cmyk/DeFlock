from deflock.engine.scenes import pick_scene, get_scene_data

# Herald Logic

def get_herald_text(campaign):
    # Base Foresight
    next_id = pick_scene(campaign, turn_offset=1)
    next_scene = get_scene_data(next_id)
    
    text = f"[b]Tomorrow:[/b] {next_scene.name}\nYou will be compelled to {next_scene.compelled_action} {next_scene.compelled_object}."
    
    # Upgraded Foresight
    if campaign.sacrifice_active > 0:
        next2_id = pick_scene(campaign, turn_offset=2)
        next2_scene = get_scene_data(next2_id)
        text = f"[b][color=ff4d4d]The Entrails Reveal (Tomorrow):[/color][/b]\n{next_scene.name}\nCompelled: {next_scene.compelled_action} {next_scene.compelled_object}\n\n[b][color=ff4d4d]The Entrails Reveal (Day After):[/color][/b]\n{next2_scene.name}\nCompelled: {next2_scene.compelled_action} {next2_scene.compelled_object}"
        
    elif campaign.haruspex_active > 0:
        text = f"[b][color=ffcc00]The Entrails Reveal (Tomorrow):[/color][/b]\n{next_scene.name}\nCompelled: {next_scene.compelled_action} {next_scene.compelled_object}"
        
    # Desperation Demand
    if campaign.sacrifice_demand > 0:
        text += f"\n\n[color=ff4d4d]The blood demands a law. You must write a doctrine.[/color]"
        
    return text