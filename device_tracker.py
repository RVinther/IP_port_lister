import json
import shutil
from pathlib import Path
import ipaddress

BASE_DIR = Path.home() / ".json_øvelse"
BASE_DIR.mkdir(parents=True, exist_ok=True)
JSON_FIL = BASE_DIR / "json_øvelse.json"

def init_filer():
    for fil in [JSON_FIL]:
        if not fil.exists():
            fil.touch()

def hent_json():
    try:
        with open(JSON_FIL, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []
    
def backup_json():
    if JSON_FIL.exists():
        backup = JSON_FIL.with_suffix(".backup.json")
        shutil.copy(JSON_FIL, backup)

def gem_json(devices):
    backup_json()
    with open(JSON_FIL, "w", encoding="utf-8") as file:
        json.dump(devices, file, indent=4, ensure_ascii=False)

def add_device(devices):
    while True:
        try:
            ip = input("Indtast IP ('done' for at afslutte) > ").strip().lower()

            if ip == "done":
                gem_json(devices)
                return "Afslutter..."
            
            elif not ip:
                raise ValueError("Du har ikke indtastet noget!")
            elif ip in [d['ip'] for d in devices]:
                raise ValueError(f"IP: {ip} findes allerede i listen!")
            ipaddress.ip_address(ip)
        except ValueError as e:
            print(f"Fejl: {e}")
            continue
        
        devices.append({
            "ip": ip,
            "ports": []
        })
        print(f"IP {ip} tilføjet til listen!")

def rm_device(devices):
    slet_device = input("Indtast den IP, du vil slette > ")
    ny_liste = [i for i in devices if i['ip'] != slet_device]

    if len(ny_liste) == len(devices):
        return f"IP {slet_device} findes ikke i listen!", devices
    
    gem_json(ny_liste)
    
    return f"IP {slet_device} og dertilhørende porte slettet!", ny_liste

def add_port(devices):
    try:
        ip = input("Indtast den IP, du vil tilføje porte til > ").strip()
        if not ip:
            raise ValueError("Du har ikke indtastet nogen IP!")
        ipaddress.ip_address(ip)
    except ValueError as e:
        return f"Fejl: {e}"
    
    eksisterende = None
    for d in devices:
        if d['ip'] == ip:
            eksisterende = d
            break
    
    if eksisterende is None:
        return f"Fejl: IP {ip} findes ikke i listen!"
    
    while True:
        port = input("Indtast port ('done' for at afslutte) > ").strip().lower()

        if port == "done":
            gem_json(devices)
            return "Afslutter..."
           
        try:
            intport = int(port)
        except ValueError:
            print("Ugyldigt input. Skriv et tal eller 'done'")
            continue

        if not 1 <= intport <= 65535:
            print("Port uden for det gyldige interval (1-65535)")
            continue
                
        if intport in eksisterende['ports']:
            print(f"Port {intport} findes allerede på {ip}!")
            continue

        eksisterende['ports'].append(intport)
        print(f"Port {intport} tilføjet!")
    
def rm_port(devices):
    try:
        ip = input("Indtast den IP, du vil slette en port fra > ").strip()
        if not ip:
            raise ValueError("Du har ikke indtastet nogen IP!")
        ipaddress.ip_address(ip)
    except ValueError as e:
        return f"Fejl: {e}", devices
    
    eksisterende = None
    for d in devices:
        if d['ip'] == ip:
            eksisterende = d
            break
        
    if eksisterende is None:
        return f"Fejl: IP {ip} findes ikke i listen!", devices

    try:
        port = int(input("Indtast den port, du vil slette > "))
        if not 1 <= port <= 65535:
            raise ValueError("Port uden for det gyldige interval (1-65535)")
        elif not port:
            raise ValueError("Du har ikke indtastet noget!")
        elif not int(port):
            raise ValueError("Input skal være et tal!")
    except ValueError as e:
        return f"Fejl: {e}", devices
    
    if port in eksisterende['ports']:
        eksisterende['ports'] = [p for p in eksisterende['ports'] if p != port]
        gem_json(devices)
        return f"Port {port} slettet fra {ip}!", devices

def list_devices(devices):
    if not devices:
        return ["Listen er tom!"]

    sorterede = sorted(devices, key=lambda x: x["ip"])
    return [
        f"IP: {d['ip']} | Port: {d['ports']}"
        for d in sorterede
    ]

def main():
    init_filer()
    devices = hent_json()


    print("Starter program...")

    while True:
        print("=== MENU ===")
        print("1. Se devices")
        print("2. Tilføj devices")
        print("3. Tilføj porte")
        print("4. Slet device")
        print("5. Slet port")
        print("6. Afslut")

        valg = input("Vælg > ").strip()

        if valg == "1":
            resultat = list_devices(devices)
            for p in resultat:
                print(f"{p}")
        
        elif valg == "2":
            resultat = add_device(devices)
            print(resultat)

        elif valg == "3":
            resultat = add_port(devices)
            print(resultat)

        elif valg == "4":
            besked, devices = rm_device(devices)
            print(besked)

        elif valg == "5":
            besked, devices = rm_port(devices)
            print(besked)
        
        elif valg == "6":
            print("Afslutter programm...")
            break

        else:
            print("Ugyldigt input. Prøv igen!")

if __name__ == "__main__":
    main()
