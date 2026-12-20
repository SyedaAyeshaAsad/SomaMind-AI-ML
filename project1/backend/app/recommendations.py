
def get_recommendations(category):

    recommendations = {
        "headache": {
            "move": [
                "Take a short break from your screen.",
                "Gently relax your shoulders and neck.",
                "Take a short, comfortable walk."
            ],
            "reset": [
                "Rest your eyes for a few minutes.",
                "Sit in a quiet and comfortable place.",
                "Try slow and relaxed breathing."
            ],
            "nourish": [
                "Drink a glass of water.",
                "Take a break from bright screens.",
                "Maintain a regular meal routine."
            ]
        },

        "neck_stiffness": {
            "move": [
                "Gently move your neck within a comfortable range.",
                "Adjust your sitting position.",
                "Take a short walking break."
            ],
            "reset": [
                "Relax your shoulders and jaw.",
                "Take a few slow breaths.",
                "Give yourself a short break from desk work."
            ],
            "nourish": [
                "Drink enough water throughout the day.",
                "Keep your workspace comfortable.",
                "Take regular breaks from screen time."
            ]
        },

        "shoulder_tension": {
            "move": [
                "Gently roll your shoulders.",
                "Stand up and take a short walk.",
                "Relax your arms between tasks."
            ],
            "reset": [
                "Try a short breathing exercise.",
                "Relax your shoulders while sitting.",
                "Take a few minutes away from your desk."
            ],
            "nourish": [
                "Drink a glass of water.",
                "Take a regular break from computer work.",
                "Maintain a comfortable sitting position."
            ]
        },

        "back_discomfort": {
            "move": [
                "Stand up and walk gently for a few minutes.",
                "Change your sitting position.",
                "Try gentle movement within your comfort level."
            ],
            "reset": [
                "Take a short break from sitting.",
                "Relax and avoid staying in one position too long.",
                "Practice slow breathing."
            ],
            "nourish": [
                "Drink enough water.",
                "Maintain regular meal times.",
                "Take regular movement breaks during desk work."
            ]
        },

        "low_energy": {
            "move": [
                "Take a short walk.",
                "Stand up and stretch gently.",
                "Get some fresh air if possible."
            ],
            "reset": [
                "Take a short break from your tasks.",
                "Try a few minutes of mindful breathing.",
                "Give yourself time to rest."
            ],
            "nourish": [
                "Drink a glass of water.",
                "Have a balanced meal or snack.",
                "Maintain a regular sleep routine."
            ]
        },

        "general_fatigue": {
            "move": [
                "Take a gentle walk if you feel comfortable.",
                "Stand up and change your position.",
                "Spend a few minutes away from your desk."
            ],
            "reset": [
                "Take a short rest.",
                "Practice slow and relaxed breathing.",
                "Reduce screen time during your break."
            ],
            "nourish": [
                "Drink enough water.",
                "Choose a balanced meal.",
                "Maintain a consistent sleep routine."
            ]
        }
    }

    return recommendations.get(category, {
        "move": ["Take a comfortable break."],
        "reset": ["Take a few slow breaths."],
        "nourish": ["Remember to drink water."]
    })
