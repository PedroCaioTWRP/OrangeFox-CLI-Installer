#!/usr/bin/env python3
import os
import sys
import json
import time
import glob
import hashlib
import platform
import subprocess
from pathlib import Path
from datetime import datetime

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
    from rich.columns import Columns
except ImportError:
    print("Instalando Rich...")
    subprocess.run([sys.executable, "-m", "pip", "install", "rich"], check=True)
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
    from rich.columns import Columns

console = Console()
VERSION = "1.1.0"
CREATOR = "PedroCaioTWRP"

MENU = [
    "Informações completas do celular",
    "Propriedades Android (getprop)",
    "Informações do kernel",
    "Processador e arquitetura",
    "Memória RAM",
    "Armazenamento interno e SD",
    "Bateria",
    "Temperatura do dispositivo",
    "Tela e resolução",
    "Sensores Android",
    "Dispositivos USB conectados",
    "Diagnóstico USB/OTG",
    "Detecção de adaptador Wi-Fi USB",
    "Estado do Bluetooth",
    "Diagnóstico Bluetooth",
    "Versão do ADB",
    "Dispositivos ADB",
    "Versão do Fastboot",
    "Dispositivos Fastboot",
    "Estado da rede",
    "Informações do Wi-Fi",
    "Endereços IP",
    "DNS",
    "Pacotes instalados",
    "Processos em execução",
    "Serviços Android",
    "Estado do SELinux",
    "Segurança de inicialização",
    "Partições (somente leitura)",
    "Pontos de montagem",
    "Detecção de ambiente Recovery",
    "Últimos registros do Android",
    "Analisador de arquivo ZIP",
    "Analisador de imagem IMG",
    "Calcular SHA-256 de arquivo",
    "Metadados de arquivo",
    "Ambiente Python",
    "Dependências instaladas",
    "Diagnóstico geral",
    "Exportar relatório JSON",
]

def cmd(args, timeout=8):
    try:
        p = subprocess.run(
            args, capture_output=True, text=True,
            timeout=timeout
        )
        return (p.stdout or p.stderr).strip()
    except FileNotFoundError:
        return "Comando não instalado."
    except subprocess.TimeoutExpired:
        return "Tempo limite excedido."
    except Exception as e:
        return f"Erro: {e}"

def prop(name):
    return cmd(["getprop", name]) or "Indisponível"

def usb_devices():
    result = []
    for path in glob.glob("/sys/bus/usb/devices/*"):
        name = os.path.basename(path)
        vendor = Path(path, "idVendor")
        product = Path(path, "idProduct")
        if vendor.exists() or product.exists():
            def read(p):
                try:
                    return p.read_text().strip()
                except Exception:
                    return "?"
            result.append(
                f"{name}: VID={read(vendor)} PID={read(product)}"
            )
    return result

def usb_status():
    devices = usb_devices()
    termux = cmd(["termux-usb", "-l"], timeout=4)
    if devices:
        return f"USB: {len(devices)} dispositivo(s) detectado(s)"
    if "não instalado" not in termux.lower() and termux not in ("", "[]"):
        return "USB: dispositivo listado pelo Termux"
    return "USB/OTG: nenhum dispositivo detectado"

def wifi_usb_status():
    found = []
    for path in glob.glob("/sys/bus/usb/devices/*"):
        driver = Path(path, "driver")
        try:
            if driver.is_symlink():
                name = os.path.basename(os.readlink(driver)).lower()
                if any(x in name for x in ("wifi", "wlan", "80211", "ath", "rtl", "mtk")):
                    found.append(name)
        except Exception:
            pass
    return "Adaptador Wi-Fi USB: " + (", ".join(found) if found else "não identificado")

def bluetooth_status():
    state = cmd(["settings", "get", "global", "bluetooth_on"], timeout=4)
    if state == "1":
        return "Bluetooth: ATIVADO"
    if state == "0":
        return "Bluetooth: DESATIVADO"
    return "Bluetooth: estado não confirmado"

def adb_status():
    result = cmd(["adb", "devices"], timeout=5)
    if "não instalado" in result:
        return "ADB: não instalado"
    lines = [x for x in result.splitlines()[1:] if x.strip()]
    return f"ADB: {len(lines)} dispositivo(s) listado(s)"

def fastboot_status():
    result = cmd(["fastboot", "devices"], timeout=5)
    if "não instalado" in result:
        return "Fastboot: não instalado"
    lines = [x for x in result.splitlines() if x.strip()]
    return f"Fastboot: {len(lines)} dispositivo(s) listado(s)"

def header():
    console.print(
        "[bold dark_orange]   ___  ____      _   _  _____ _____ _____  __[/]"
    )
    console.print(
        "[bold dark_orange]  / _ \\|  _ \\    | \\ | |/ ____|  __ \\_   _|/ _|[/]"
    )
    console.print(
        "[bold dark_orange] | | | | |_) |   |  \\| | |    | |__) || | | |_ [/]"
    )
    console.print(
        "[bold dark_orange] | |_| |  _ <    | . ` | |    |  ___/ | | |  _|[/]"
    )
    console.print(
        "[bold dark_orange]  \\___/|_| \\_\\   |_|\\_|\\_____|_|    |_| |_|[/]"
    )
    console.print(f"[bold white] ORANGEFOX CLI MOBILE  v{VERSION}[/]")
    console.print(f"[dim]Criador: {CREATOR}[/]")
    console.print("[dim] Android diagnostic panel • Read-only mode[/]\n")

def connection_panel():
    table = Table(title="MONITOR DE CONEXÕES", expand=True)
    table.add_column("Conexão", style="cyan")
    table.add_column("Estado", style="bold")
    table.add_row("USB / OTG", usb_status())
    table.add_row("Wi-Fi USB", wifi_usb_status())
    table.add_row("Bluetooth", bluetooth_status())
    table.add_row("ADB", adb_status())
    table.add_row("Fastboot", fastboot_status())
    console.print(table)

def device_panel():
    table = Table(title="INFORMAÇÕES DO CELULAR", expand=True)
    table.add_column("Propriedade", style="cyan")
    table.add_column("Valor")
    table.add_row("Modelo", prop(" ro.product.model".strip()))
    table.add_row("Fabricante", prop("ro.product.manufacturer"))
    table.add_row("Android", prop("ro.build.version.release"))
    table.add_row("One UI / Build", prop("ro.build.display.id"))
    table.add_row("Kernel", platform.release())
    table.add_row("Arquitetura", platform.machine())
    console.print(table)

def show_menu():
    header()
    connection_panel()
    device_panel()
    table = Table(title="TODAS AS FERRAMENTAS", expand=True)
    table.add_column("Nº", style="bold yellow", width=5)
    table.add_column("Função", style="white")
    for i, item in enumerate(MENU, 1):
        table.add_row(f"{i:02}", item)
    console.print(table)
    console.print("[bold cyan]R[/] Atualizar painel    [bold red]0[/] Sair")

def show(title, data):
    console.print(Panel(str(data) or "Sem dados disponíveis", title=title, border_style="dark_orange"))

def ask_path():
    return input("\nCaminho do arquivo: ").strip().strip('"')

def run_option(n):
    title = MENU[n-1]
    outputs = {
        1: lambda: "\n".join([
            f"Modelo: {prop('ro.product.model')}",
            f"Fabricante: {prop('ro.product.manufacturer')}",
            f"Android: {prop('ro.build.version.release')}",
            f"Build: {prop('ro.build.display.id')}",
            f"Kernel: {platform.release()}",
            f"Arquitetura: {platform.machine()}",
        ]),
        2: lambda: cmd(["getprop"], 12),
        3: lambda: cmd(["uname", "-a"]),
        4: lambda: cmd(["cat", "/proc/cpuinfo"], 8),
        5: lambda: cmd(["cat", "/proc/meminfo"]),
        6: lambda: cmd(["df", "-h"]),
        7: lambda: cmd(["dumpsys", "battery"]),
        8: lambda: cmd(["dumpsys", "thermalservice"]),
        9: lambda: cmd(["wm", "size"]) + "\n" + cmd(["wm", "density"]),
        10: lambda: cmd(["dumpsys", "sensorservice"], 12),
        11: lambda: "\n".join(usb_devices()) or "Nenhum dispositivo USB identificado.",
        12: lambda: cmd(["termux-usb", "-l"], 5),
        13: lambda: wifi_usb_status(),
        14: lambda: bluetooth_status(),
        15: lambda: cmd(["dumpsys", "bluetooth_manager"], 10),
        16: lambda: cmd(["adb", "version"]),
        17: lambda: cmd(["adb", "devices", "-l"]),
        18: lambda: cmd(["fastboot", "--version"]),
        19: lambda: cmd(["fastboot", "devices", "-l"]),
        20: lambda: cmd(["dumpsys", "connectivity"], 10),
        21: lambda: cmd(["dumpsys", "wifi"], 10),
        22: lambda: cmd(["ip", "addr"]),
        23: lambda: cmd(["getprop", "net.dns1"]) + "\n" + cmd(["getprop", "net.dns2"]),
        24: lambda: cmd(["pm", "list", "packages"], 15),
        25: lambda: cmd(["ps", "-A"], 10),
        26: lambda: cmd(["service", "list"], 10),
        27: lambda: cmd(["getenforce"]),
        28: lambda: "\n".join([
            f"Verified Boot: {prop('ro.boot.verifiedbootstate')}",
            f"Flash Locked: {prop('ro.boot.flash.locked')}",
            f"Bootloader: {prop('ro.boot.bootloader')}",
        ]),
        29: lambda: cmd(["cat", "/proc/partitions"]),
        30: lambda: cmd(["mount"]),
        31: lambda: "\n".join([
            f"Recovery property: {prop(' ro.bootmode'.strip())}",
            f"Boot mode: {prop('ro.bootmode')}",
            f"Recovery service: {cmd(['getprop', 'init.svc.recovery'])}",
        ]),
        32: lambda: cmd(["logcat", "-d", "-t", "100"], 12),
        37: lambda: "\n".join([
            f"Python: {sys.version}",
            f"Executable: {sys.executable}",
            f"Platform: {platform.platform()}",
        ]),
        38: lambda: cmd([sys.executable, "-m", "pip", "list"], 15),
        39: lambda: "\n".join([
            usb_status(), wifi_usb_status(), bluetooth_status(),
            adb_status(), fastboot_status(),
            f"SELinux: {cmd(['getenforce'])}",
            f"Android: {prop('ro.build.version.release')}",
            f"Armazenamento:\n{cmd(['df', '-h', '/data'])}",
        ]),
    }

    if n == 33:
        path = ask_path()
        try:
            import zipfile
            with zipfile.ZipFile(path) as z:
                data = "\n".join(z.namelist()[:200])
                data += f"\n\nTotal de arquivos: {len(z.namelist())}"
                data += f"\nZIP íntegro: {z.testzip() is None}"
        except Exception as e:
            data = f"Não foi possível analisar: {e}"
    elif n == 34:
        path = ask_path()
        try:
            with open(path, "rb") as f:
                data = f"Arquivo: {path}\nTamanho: {os.path.getsize(path)} bytes\nCabeçalho: {f.read(64).hex(' ')}"
        except Exception as e:
            data = f"Erro: {e}"
    elif n == 35:
        path = ask_path()
        try:
            h = hashlib.sha256()
            with open(path, "rb") as f:
                for block in iter(lambda: f.read(1024 * 1024), b""):
                    h.update(block)
            data = f"SHA-256: {h.hexdigest()}"
        except Exception as e:
            data = f"Erro: {e}"
    elif n == 36:
        path = ask_path()
        try:
            p = Path(path)
            data = f"Caminho: {p.resolve()}\nExiste: {p.exists()}\nArquivo: {p.is_file()}\nPasta: {p.is_dir()}\nTamanho: {p.stat().st_size} bytes\nModificado: {datetime.fromtimestamp(p.stat().st_mtime)}"
        except Exception as e:
            data = f"Erro: {e}"
    elif n == 40:
        report = {
            "version": VERSION,
            "date": datetime.now().isoformat(),
            "device": {
                "model": prop("ro.product.model"),
                "android": prop("ro.build.version.release"),
                "build": prop("ro.build.display.id"),
                "kernel": platform.release(),
            },
            "connections": {
                "usb": usb_status(),
                "wifi_usb": wifi_usb_status(),
                "bluetooth": bluetooth_status(),
                "adb": adb_status(),
                "fastboot": fastboot_status(),
            },
            "selinux": cmd(["getenforce"]),
            "storage": cmd(["df", "-h", "/data"]),
        }
        path = Path("orangefox-report.json")
        path.write_text(json.dumps(report, indent=2, ensure_ascii=False))
        data = f"Relatório salvo em: {path.resolve()}"
    else:
        data = outputs.get(n, lambda: "Função indisponível.")()

    show(title, data)
    input("\nPressione ENTER para voltar ao menu...")

def main():
    while True:
        console.clear()
        show_menu()
        choice = input("\nOrangeFox > ").strip().lower()
        if choice in ("0", "sair", "exit", "q"):
            console.print("[yellow]OrangeFox CLI encerrado.[/]")
            break
        if choice in ("r", "refresh", ""):
            continue
        try:
            n = int(choice)
            if 1 <= n <= len(MENU):
                console.clear()
                run_option(n)
            else:
                console.print("[red]Opção inválida.[/]")
                time.sleep(1)
        except ValueError:
            console.print("[red]Digite o número da opção ou R.[/]")
            time.sleep(1)
        except KeyboardInterrupt:
            break

if __name__ == "__main__":
    main()
