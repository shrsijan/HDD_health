import subprocess
import datetime
import csv
import os
import sys

def run_cmd(cmd):
    result = subprocess.run(
        cmd,
        shell=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )
    return result.stdout + result.stderr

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
    print("\n If prompted for volume label, enter the name for the drive\n")

    chkdsk_cmd = f"chkdsk {drive_letter} /r"
    chkdsk_output = run_cmd(chkdsk_cmd)

    with open(chkdsk_report, "w", encoding="utf-8") as f:
        f.write(chkdsk_output)

    print(f"report saved to: {chkdsk_report}")

    print("\n Collecting disk & system info")

    info_commands = {
        "Get-PhysicalDisk": 'powershell -command "Get-PhysicalDisk | Format-List *"',
        "WMIC Disk Status": "wmic diskdrive get model,status,size,serialnumber",
        "Volume Info": f'powershell -command "Get-Volume -DriveLetter {drive}"',
        "SMART Predict": 'powershell -command "Get-WmiObject -Namespace root\\wmi -Class MSStorageDriver_FailurePredictStatus"'
    }

    csv_rows = []

    for name, cmd in info_commands.items():
        output = run_cmd(cmd)
        csv_rows.append({
            "Section": name,
            "Output": output.strip()
        })

    with open(info_csv, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=["Section", "Output"])
        writer.writeheader()
        writer.writerows(csv_rows)
      
    print(f"Disk info CSV is: {info_csv}")
    print("\n Sakkiyo!")
  
if __name__ == "__main__":
    main()
