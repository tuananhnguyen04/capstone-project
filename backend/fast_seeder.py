import subprocess
import time

subjects = [
    "Toan hoc", "Vat ly", "Hoa hoc", 
    "Lich su", "Dia ly", "Giao duc cong dan"
]

print("Starting Multi-threaded AI Seeding Engine...")

processes = []
for sub in subjects:
    cmd = f"docker exec edututor_backend python scripts/pro_rag_seeder.py --subject \"{sub}\""
    p = subprocess.Popen(cmd, shell=True)
    processes.append(p)
    print(f"Launched AI for: {sub}")
    time.sleep(2)

print(f"Success! {len(processes)} AI workers active.")
