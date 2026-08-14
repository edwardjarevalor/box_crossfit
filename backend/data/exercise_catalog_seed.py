# Catálogo base de ejercicios/WOD types provisto para la siembra inicial del box.
# Cada categoría agrupa "patrones de movimiento" (subsecciones del catálogo origen)
# con su lista de ejercicios.

DEFAULT_PROGRESSION_LEVEL = "General"

CATALOG = [
    {
        "name": "Monoestructurales",
        "description": "Ejercicios monoestructurales: carrera, máquinas, saltos, burpees y acarreos.",
        "patterns": {
            "Carrera y desplazamientos": [
                "Run", "Jog", "Sprint", "Backpedal Run", "Lateral Run", "Shuttle Run",
                "Bear Crawl", "Crab Walk", "Duck Walk", "Broad Jump", "Lateral Jump",
                "Vertical Jump", "High Knees", "Butt Kicks", "Carioca", "Speed Skaters",
                "Mountain Climber", "Agility Ladder", "Obstacle Course Run", "Hill Sprint",
                "Weighted Run", "Sandbag Run", "Shuttle Drag",
            ],
            "Máquinas": [
                "Row", "SkiErg", "BikeErg", "Assault Bike", "Echo Bike", "Treadmill Run",
                "Curved Treadmill Run", "Concept2 Bike", "Concept2 Ski", "Rower Sprints",
                "Bike Sprints",
            ],
            "Saltos": [
                "Single Under", "Double Under", "Triple Under", "Penguin Clap",
                "Speed Step", "Lateral Line Hops", "Over-the-Line Hops",
            ],
            "Burpees": [
                "Burpee", "Burpee Box Jump", "Burpee Box Jump Over", "Burpee Over Bar",
                "Lateral Burpee Over Bar", "Burpee Pull-Up", "Burpee Chest-to-Bar",
                "Burpee Muscle-Up", "Burpee to Target", "Burpee Broad Jump",
                "Burpee Over Dumbbell", "Burpee Over Sandbag",
            ],
            "Cargas y arrastres": [
                "Sled Push", "Sled Pull", "Sled Drag", "Sled Sprint", "Sled Rope Pull",
                "Farmer Carry", "Sandbag Carry", "Yoke Carry", "Wheelbarrow Carry",
                "Plate Carry", "Dumbbell Carry", "Kettlebell Carry",
            ],
        },
    },
    {
        "name": "Weightlifting",
        "description": "Levantamiento de pesas: barra, kettlebell, dumbbells, medball y strongman.",
        "patterns": {
            "Barbell - Fuerza": [
                "Back Squat", "Front Squat", "Overhead Squat", "Zercher Squat", "Deadlift",
                "Sumo Deadlift", "Romanian Deadlift", "Snatch Grip Deadlift",
                "Clean Grip Deadlift", "Strict Press", "Push Press", "Push Jerk",
                "Split Jerk", "Bench Press", "Floor Press", "Hip Thrust", "Good Morning",
                "Anderson Squat", "Pin Squat", "Pin Press", "Rack Pull",
            ],
            "Barbell - Olímpicos": [
                "Power Clean", "Squat Clean", "Hang Power Clean", "Hang Squat Clean",
                "Clean & Jerk", "Power Jerk", "Squat Jerk", "Power Snatch", "Squat Snatch",
                "Hang Power Snatch", "Hang Squat Snatch", "Tall Clean", "Tall Snatch",
                "Muscle Clean", "Muscle Snatch", "Snatch Balance",
            ],
            "Barbell - Compuestos": [
                "Thruster", "Cluster", "Bear Complex", "Man Maker", "Clean Complexes",
                "Snatch Complexes", "Jerk Complexes",
            ],
            "Kettlebell": [
                "Russian Swing", "American Swing", "KB Clean", "KB Snatch", "KB Deadlift",
                "Goblet Squat", "KB Lunges", "KB Thruster", "KB Jerk", "KB Push Press",
                "Turkish Get-Up", "KB Farmer Carry", "KB Windmill",
            ],
            "Dumbbells": [
                "DB Snatch", "DB Clean", "DB Clean & Jerk", "DB Thruster", "DB Deadlift",
                "DB Lunges", "Devil Press", "Renegade Row", "DB Bench Press",
                "DB Push Press", "DB Farmer Carry", "DB Step-Up", "DB Box Step-Over",
            ],
            "Medball": [
                "Wall Ball", "Medball Clean", "Medball Throw", "Medball Slam",
                "Medball Squat", "Medball Burpee",
            ],
            "Strongman / Objetos": [
                "Sandbag Clean", "Sandbag Over Shoulder", "Sandbag Squat",
                "Sandbag Deadlift", "Tire Flip", "Log Lift", "Axle Bar Deadlift",
                "Axle Bar Clean", "Axle Bar Clean & Jerk", "Atlas Stone Lift",
                "Stone Over Shoulder", "Stone Carry", "Husafell Carry", "Conan's Wheel",
                "Ingal's Finger", "Keg Carry", "Keg Clean & Press", "Keg Over Shoulder",
                "Sandbag Toss", "Sandbag Throw for Height",
            ],
        },
    },
    {
        "name": "Gymnastics",
        "description": "Ejercicios gimnásticos: básicos, jalones, core, handstand, dips y avanzados.",
        "patterns": {
            "Básicos": [
                "Air Squat", "Sit-Up", "Push-Up", "Hand Release Push-Up", "Hollow Hold",
                "Arch Hold", "Plank", "Superman", "Glute Bridge", "Hip Extension (GHD)",
                "Back Extension",
            ],
            "Pulling": [
                "Strict Pull-Up", "Kipping Pull-Up", "Butterfly Pull-Up", "Chest-to-Bar",
                "Bar Muscle-Up", "Ring Muscle-Up", "Rope Climb", "Legless Rope Climb",
                "Rope Pulls", "Rope Sit-to-Stand",
            ],
            "Core / Midline": [
                "Toes-to-Bar", "Knees-to-Elbows", "Hanging Knee Raise", "GHD Sit-Up",
                "V-Up", "L-Sit", "L-Hang", "Hollow Rocks", "Arch Rocks", "Dragon Flag",
                "Candlestick Roll",
            ],
            "Handstand": [
                "Handstand Hold", "Handstand Push-Up", "Handstand Walk", "Wall Walk",
                "Handstand Shoulder Taps", "Freestanding Handstand",
                "Handstand Pirouettes", "Handstand Ramp Walk",
            ],
            "Dips": [
                "Ring Dips", "Bar Dips", "Strict Dips", "Kipping Dips",
            ],
            "Saltos y desplazamientos": [
                "Box Jump", "Box Step-Up", "Step-Down Controlado", "Pistol Squat",
                "Lateral Step-Over", "Box Jump Overs", "Weighted Step-Up",
            ],
            "Avanzados": [
                "Skin the Cat", "Back Lever", "Front Lever", "Planche Progressions",
                "Human Flag Progressions", "Iron Cross Progressions", "Press to Handstand",
                "Kip to Support", "Inverted Hang", "Inverted Muscle-Up", "German Hang",
                "Ring Support Hold", "Ring Turnout Hold", "Pegboard Climb",
                "Pegboard Traverse", "Pegboard Legless", "Ninja Course Elements",
                "Monkey Bars",
            ],
        },
    },
    {
        "name": "Strength",
        "description": "Bloques de fortalecimiento y progresiones de fuerza avanzada.",
        "patterns": {
            "Strength": [
                "Weighted Pull-Up", "Weighted Dip", "Strict HSPU", "Strict C2B",
                "Strict MU", "Rope Climb sin piernas", "L-Sit Hold prolongado",
                "Hollow Rocks avanzados", "Farmer Carry pesado", "Yoke Carry pesado",
                "Sandbag Carry pesado",
            ],
        },
    },
    {
        "name": "Skills",
        "description": "Habilidades técnicas y trabajo de destreza.",
        "patterns": {
            "Skills": [
                "Kipping Ring Dip", "Kipping HSPU", "Kip Swing", "Toes-to-Bar técnico",
                "Muscle-Up técnico", "Rope Climb técnico", "Handstand Walk técnico",
                "Pegboard técnico", "Bar Path Drills", "Footwork de Split Jerk",
            ],
        },
    },
    {
        "name": "Warm-Up",
        "description": "Ejercicios de calentamiento previo al entrenamiento.",
        "patterns": {
            "Warm-Up": [
                "Jog suave", "Skipping", "Jumping Jacks", "Air Squat lento",
                "Lunges caminando", "Toy Soldiers", "Knee Hugs", "Quad Walk", "Inchworm",
                "Scapular Pull-Ups", "Scapular Push-Ups", "Hollow - Arch", "Cat-Cow",
                "Wrist Circles", "Shoulder Circles",
            ],
        },
    },
    {
        "name": "Mobility",
        "description": "Movilidad articular y trabajo de rango de movimiento.",
        "patterns": {
            "Mobility": [
                "Hip Openers", "Ankle Mobility", "Wrist Mobility", "Psoas Stretch",
                "Hamstring Stretch", "Glute Stretch", "Thoracic Mobility",
                "Band Pull-Aparts", "Band Face Pulls", "Cuban Rotations",
                "Shoulder Dislocates", "Lat Stretch", "Calf Stretch",
            ],
        },
    },
    {
        "name": "Cooldown",
        "description": "Enfriamiento y recuperación posterior al entrenamiento.",
        "patterns": {
            "Cooldown": [
                "Caminata suave", "Row suave", "Bike suave",
                "Respiración diafragmática", "Estiramiento de cuádriceps",
                "Estiramiento de isquiotibiales", "Estiramiento de glúteos",
                "Estiramiento de psoas", "Estiramiento de dorsales",
                "Estiramiento de hombros", "Estiramiento de tríceps",
                "Estiramiento de muñecas", "Estiramiento de flexores de cadera",
            ],
        },
    },
]

WOD_TYPES = [
    "For Time", "AMRAP", "EMOM", "Chipper", "Ladder", "Tabata", "Interval Training",
    "Complex", "RFT", "Buy-In / Cash-Out", "Time Cap", "Max Effort", "Max Load",
    "Max Reps", "Partner WOD", "Team WOD", "Pyramid", "Benchmark Format", "HERO WODS",
]
