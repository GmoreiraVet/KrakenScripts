import os
import subprocess

# 🔧 EDIT THESE PATHS
INPUT_FOLDER = "/home/viroicbas2023/Documents/Gmoreira/Rat_HEV_Sispa/PL8XTX_fastq"
FILTERED_FOLDER = "/home/viroicbas2023/Documents/Gmoreira/Rat_HEV_Sispa/FilteredReads"
KRAKEN_FOLDER = "/home/viroicbas2023/Documents/Gmoreira/Rat_HEV_Sispa/ResultadosStandard"
KRAKEN_DB = "/home/viroicbas2023/Documents/Gmoreira/krakenDB/k2_standard_16gb_20241228"  # <-- edit this

# NanoFilt parameters
HEADCROP = 12
MIN_Q = 10

# Kraken2 confidence levels
CONFIDENCES = [0]

def run_nanofilt(input_folder, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    fastq_files = [f for f in os.listdir(input_folder) if f.lower().endswith((".fastq", ".fq"))]
    if not fastq_files:
        print("No FASTQ files found in the input folder.")
        return []

    filtered_files = []
    for fastq_file in fastq_files:
        input_path = os.path.join(input_folder, fastq_file)
        output_path = os.path.join(output_folder, fastq_file)

        print(f"\nRunning NanoFilt on: {fastq_file}")

        cmd = [
            "NanoFilt",
            f"--headcrop={HEADCROP}",
            f"-q {MIN_Q}"
        ]

        try:
            with open(input_path, "r") as infile, open(output_path, "w") as outfile:
                subprocess.run(cmd, stdin=infile, stdout=outfile, check=True)
            print(f"✔ Saved filtered file: {output_path}")
            filtered_files.append(output_path)
        except subprocess.CalledProcessError as e:
            print(f"❌ Error while processing {fastq_file}: {e}")

    return filtered_files

def run_kraken(filtered_files, output_folder, kraken_db, confidences):
    os.makedirs(output_folder, exist_ok=True)

    for fastq_path in filtered_files:
        sample_name = os.path.basename(fastq_path).replace(".fastq", "").replace(".fq", "")
        
        for conf in confidences:
            conf_folder = os.path.join(output_folder, f"{sample_name}_conf{conf}")
            os.makedirs(conf_folder, exist_ok=True)

            report_path = os.path.join(conf_folder, f"{sample_name}_report.txt")
            classified_path = os.path.join(conf_folder, f"{sample_name}_classified.fq")
            output_path = os.path.join(conf_folder, f"{sample_name}_kraken_output.txt")  # <-- save Kraken2 default output

            cmd = [
                "kraken2",
                "--db", kraken_db,
                "--confidence", str(conf),
                "--report", report_path,
                "--output", output_path,             # now saved instead of /dev/null
                "--classified-out", classified_path,
                fastq_path
            ]

            print(f"\nRunning Kraken2 on {sample_name} with confidence={conf}")
            try:
                subprocess.run(cmd, check=True)
                print(f"✔ Kraken2 results saved in {conf_folder}")
            except subprocess.CalledProcessError as e:
                print(f"❌ Error while running Kraken2 on {sample_name} with confidence={conf}: {e}")


if __name__ == "__main__":
    # Step 1: Filter reads
    filtered_files = run_nanofilt(INPUT_FOLDER, FILTERED_FOLDER)
    if filtered_files:
        # Step 2: Run Kraken2
        run_kraken(filtered_files, KRAKEN_FOLDER, KRAKEN_DB, CONFIDENCES)
