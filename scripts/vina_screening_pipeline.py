import subprocess
import csv
from pathlib import Path

protein = "input/protein/protein.pdbqt"
ligand = "input/ligands/ligand.pdbqt"

output = "output/docked.pdbqt"
logfile = "output/log.txt"

Path("output").mkdir(exist_ok=True)

command = [
    "vina",
    "--receptor", protein,
    "--ligand", ligand,
    "--out", output,
    "--log", logfile,
    "--center_x", "0",
    "--center_y", "0",
    "--center_z", "0",
    "--size_x", "20",
    "--size_y", "20",
    "--size_z", "20"
]

subprocess.run(command, check=True)

print("Docking completed.")


# -----------------------------
# Extract best docking score
# -----------------------------

best_score = None

with open(logfile, "r") as file:
    for line in file:

        line = line.strip()

        parts = line.split()

        if len(parts) >= 2:

            if parts[0] == "1":

                best_score = parts[1]
                break

if best_score:
    print(f"Best docking score: {best_score} kcal/mol")
else:
    print("Could not extract docking score.")
    
# -----------------------------
# Save Results to CSV
# -----------------------------

csv_file = output_folder / "results.csv"

with open(csv_file, "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow(["Ligand", "Score"])

    for ligand_name, score in results:

        writer.writerow([ligand_name, score])

print(f"\nResults saved to: {csv_file}")    
