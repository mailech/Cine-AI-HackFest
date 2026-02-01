def generate_recommendation(variants: list) -> dict:
    """
    Selects the best option based on feasibility score.
    """
    best_variant = None
    best_view = None
    max_score = -1
    
    for v in variants:
        for view, data in v["risk_analysis"].items():
            if data["feasibility_score"] > max_score:
                max_score = data["feasibility_score"]
                best_variant = v
                best_view = view
                
    # Generate justification
    justification = []
    if best_variant:
        vid = best_variant["variant_id"]
        if vid == "B":
            justification.append("Controlled environment offers highest predictability.")
        elif vid == "C": 
            justification.append("Volume technology solves lighting challenges effectively.")
        else:
            justification.append("Location shoot provides unbeatable realism for the cost.")
            
        justification.append(f"{best_view.replace('_', ' ').title()} avoids critical safety bottlenecks found in other angles.")
        justification.append("Overall highest score balancing budget and schedule.")

    return {
        "recommended_option": {
            "variant_id": best_variant["variant_id"] if best_variant else "B",
            "variant_name": best_variant["name"] if best_variant else "Studio",
            "camera_view": best_view if best_view else "eagle_view"
        },
        "justification": justification
    }
