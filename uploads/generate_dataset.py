import random

worm_signatures = [
    "GET /default.ida?XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",  # Code Red
    "04 01 01 01 01 01 01 01 eb 0f 90 90 90 90 90 90",  # Slammer
    "Witty: too hot for you",  # Witty
    "readme.exe\nAdmin.dll\nMore suspicious payload..."  # Nimda
]

def generate_large_dataset(file_name, num_lines=1000):
    normal_patterns = [
        "User logged in successfully.",
        "System update completed.",
        "Network connection established.",
        "Error: Invalid user credentials.",
        "Attempting to reconnect...",
        "Security scan completed. No threats found.",
        "Warning: High CPU temperature detected!"
    ]

    with open(file_name, "w") as f:
        for i in range(num_lines):
            if random.random() < 0.01:  # 1% chance of inserting worm
                f.write(random.choice(worm_signatures) + "\n")
            else:
                f.write(random.choice(normal_patterns) + "\n")

    print(f"✅ Large dataset '{file_name}' generated with {num_lines} lines!")

generate_large_dataset("large_dataset.txt")
