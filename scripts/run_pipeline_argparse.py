import subprocess
import csv
import argparse
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# -----------------------------
# Command-Line Arguments
# -----------------------------

parser = argparse.ArgumentParser(
    description="Automated AutoDock Vina Screening Pipeline"
)

parser.add_argument(
    "--protein",
    required=True,
    help="Path to receptor PDBQT file"
)

parser.add_argument(
    "--ligands",
    required=True,
    help="Folder containing ligand PDBQT files"
)

args = parser.parse_args()

protein = args.protein
ligand_folder = Path(args.ligands)

# -----------------------------
# Output Folder
# -----------------------------

output_folder = Path("output")

output_folder.mkdir(exist_ok=True)

# -----------------------------
# Store Final Results
# -----------------------------

results = []

# -----------------------------
# Loop Through All Ligands
# -----------------------------

for ligand in ligand_folder.glob("*.pdbqt"):

    ligand_name = ligand.stem

    output_pose = output_folder / f"{ligand_name}_docked.pdbqt"
    logfile = output_folder / f"{ligand_name}_log.txt"

    print(f"\nDocking: {ligand_name}")

    # -----------------------------
    # Vina Command
    # -----------------------------

    command = [
        "vina",
        "--receptor", protein,
        "--ligand", str(ligand),
        "--out", str(output_pose),
        "--log", str(logfile),

        # Docking box center
        "--center_x", "22.014",
        "--center_y", "0.253",
        "--center_z", "52.794",

        # Docking box size
        "--size_x", "20",
        "--size_y", "20",
        "--size_z", "20"
    ]

    # Run docking
    subprocess.run(command, check=True)

    # -----------------------------
    # Extract Best Docking Score
    # -----------------------------

    best_score = None

    with open(logfile, "r") as file:

        for line in file:

            line = line.strip()

            parts = line.split()

            if len(parts) >= 2:

                if parts[0] == "1":

                    best_score = float(parts[1])
                    break

    # -----------------------------
    # Store Results
    # -----------------------------

    if best_score is not None:

        results.append((ligand_name, best_score))

        print(f"Best score: {best_score} kcal/mol")

    else:

        print("Could not extract score.")

# -----------------------------
# Final Ranking
# -----------------------------

print("\n=== Final Ranking ===")

# Sort by best score
results.sort(key=lambda x: x[1])

for ligand_name, score in results:

    print(f"{ligand_name}: {score} kcal/mol")

# -----------------------------
# Save Results to CSV
# -----------------------------

csv_file = output_folder / "results.csv"

with open(csv_file, "w", newline="") as file:

    writer = csv.writer(file)

    # Header
    writer.writerow(["Ligand", "Score"])

    # Data rows
    for ligand_name, score in results:

        writer.writerow([ligand_name, score])

print(f"\nResults saved to: {csv_file}")

# -----------------------------
# Create Docking Score Plot
# -----------------------------

df = pd.read_csv(csv_file)

plt.figure(figsize=(8, 5))

plt.bar(df["Ligand"], df["Score"])

plt.xlabel("Ligand")
plt.ylabel("Docking Score (kcal/mol)")
plt.title("Docking Scores")

plt.xticks(rotation=45)

plt.tight_layout()

plot_file = output_folder / "docking_scores.png"

plt.savefig(plot_file)

print(f"Docking plot saved to: {plot_file}")
