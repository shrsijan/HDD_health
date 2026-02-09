import subprocess
import datetime
import csv
import os
import sys

def run_cmd_live(cmd, outfile=None):
    process = subprocess.Popen(
        cmd,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    collected_output = []

    for line in process.stdout:
        print(line, end="")            # live terminal output
        collected_output.append(line)
        if outfile:
            outfile.write(line)
            outfile.flush()

    process.wait()
    return "".join(collected_output)

def main():
    drive = input("Enter drive letter (example: E): ").strip().upper()

    if len(drive) != 1 or not drive.isalpha():
        print("Invalid drive letter.")
        sys.exit(1)

    drive_letter = f"{drive}:"
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    base_dir = os.path.join(os.getcwd(), f"disk_report_{drive}_{timestamp}")
    os.makedirs(base_dir, exist_ok=True)

    chkdsk_report = os.path.join(base_dir, "chkdsk_report.txt")
    info_csv = os.path.join(base_dir, "disk_info.csv")

    print("Running CHKDSK")
    print("If prompted, enter the volume label")

    chkdsk_cmd = f"chkdsk {drive_letter} /r"

    with open(chkdsk_report, "w", encoding="utf-8") as f:
        chkdsk_output = run_cmd_live(chkdsk_cmd, outfile=f)

    print(f"\nCHKDSK report saved to: {chkdsk_report}")

    print("Collecting disk & system info")

    info_commands = {
        "Get-PhysicalDisk": 'powershell -command "Get-PhysicalDisk | Format-List *"',
        "WMIC Disk Status": "wmic diskdrive get model,status,size,serialnumber",
        "Volume Info": f'powershell -command "Get-Volume -DriveLetter {drive}"',
        "SMART Predict": (
            'powershell -command '
            '"Get-WmiObject -Namespace root\\wmi '
            '-Class MSStorageDriver_FailurePredictStatus | '
            'Select InstanceName, PredictFailure"'
        )
    }

    csv_rows = []

    for name, cmd in info_commands.items():
        print(f"\n{name}")
        output = run_cmd_live(cmd)
        csv_rows.append({
            "Section": name,
            "Output": output.strip()
        })

    with open(info_csv, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=["Section", "Output"])
        writer.writeheader()
        writer.writerows(csv_rows)

    print(f"\nDisk info CSV saved to: {info_csv}")
    print("\nSakkiyo!")

if __name__ == "__main__":
    main()
