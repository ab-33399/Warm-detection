import pandas as pd

# Load the dataset
df = pd.read_csv("Updated_Book11.csv")

# Define new label mappings
attack_label_mapping = {
    "normal": 1,
    "code_red1": -1,
    "witty": -2,
    "slammer": -3,
    "nimda": -4
}

# Apply the mapping
df["Label"] = df["attack_cat"].map(attack_label_mapping)

# Save the corrected dataset
df.to_csv("Final_Updated_Book11.csv", index=False)
print("✅ Dataset updated successfully! Saved as 'Final_Updated_Book11.csv'.")
