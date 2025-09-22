import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

df = pd.read_csv("Book11.csv")

attack_avg_values = {
    "normal": [271.67, 653.74, 214.68, 193.97, 7.65, 148.15],
    "witty": [467.54, 725.89, 431.25, 95.15, 1.75, 823.15],
    "code_red1": [239.45, 105.64, 49.62, 43.06, 2.71, 22.17],
    "nimda": [278.79, 358.69, 109.38, 96.74, 4.01, 79.03],
    "slammer": [441.39, 706.54, 101.53, 95.69, 2.31, 629.37]
}

corrected_features = [
    "Packet size (B)", 
    "Number of announced NLRI prefixes", 
    "Number of announcements", 
    "Number of Interior Gateway Protocol (IGP) packets", 
    "Maximum edit distance", 
    "Number of withdrawn NLRI prefixes"
]

# Replace values for each attack type
for attack, values in attack_avg_values.items():
    df.loc[df["attack_cat"] == attack, corrected_features] = values

# Save updated dataset
df.to_csv("Updated_Book11.csv", index=False)
print("Dataset updated and saved as 'Updated_Book11.csv'")
