def generate_variants(scene_data: dict) -> list:
    """
    Generates the standard 3 execution variants based on scene data.
    """
    env = scene_data["environment"]
    
    return [
        {
            "variant_id": "A",
            "name": "Location Shoot",
            "location_type": f"Real World {env.capitalize()}",
            "control_level": "low",
            "environmental_dependency": "high",
            "description": "Shooting on actual location. Highest realism but sensitive to weather and light."
        },
        {
            "variant_id": "B",
            "name": "Studio Build",
            "location_type": "Sound Stage Set",
            "control_level": "high",
            "environmental_dependency": "low",
            "description": "Constructed set on a sound stage. Perfect control over lighting and rigging."
        },
        {
            "variant_id": "C",
            "name": "Virtual Production",
            "location_type": "LED Volume / Hybrid",
            "control_level": "medium",
            "environmental_dependency": "medium",
            "description": "Actors on rough set against LED wall background. Real-time lighting integration."
        }
    ]
