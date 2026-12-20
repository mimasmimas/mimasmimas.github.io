"""Leitura do hardware do PC (Windows, RAM, CPU, GPU) e do Java instalado."""
from __future__ import annotations

import ctypes
import json
import os
import platform
import re
import shutil
import subprocess
from pathlib import Path

CRIAR_SEM_JANELA = 0x08000000 if os.name == "nt" else 0


def _rodar(cmd: list[str], timeout: float = 25) -> tuple[bytes, bytes, int]:
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=timeout, creationflags=CRIAR_SEM_JANELA)
        return r.stdout or b"", r.stderr or b"", r.returncode
    except Exception:
        return b"", b"", -1


def _ram_fallback_gb() -> float:
    try:
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        st = MEMORYSTATUSEX()
        st.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st)):
            return round(st.ullTotalPhys / (1024 ** 3), 1)
    except Exception:
        pass
    return 0.0


def _hardware_wmi() -> dict:
    script = (
        "[Console]::OutputEncoding = [Text.Encoding]::UTF8; "
        "$os = Get-CimInstance Win32_OperatingSystem | Select-Object Caption, OSArchitecture, TotalVisibleMemorySize; "
        "$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1 Name, NumberOfCores, NumberOfLogicalProcessors; "
        "$gpu = @(Get-CimInstance Win32_VideoController | ForEach-Object { $_.Name }); "
        "[pscustomobject]@{ os = $os; cpu = $cpu; gpu = $gpu } | ConvertTo-Json -Depth 4 -Compress"
    )
    saida, _, _ = _rodar(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script], timeout=25)
    if not saida:
        return {}
    try:
        texto = saida.decode("utf-8", "replace").lstrip("\ufeff").strip()
        if not texto:
            return {}
        return json.loads(texto)
    except Exception:
        return {}


def _formatar_gb(valor: float) -> str:
    return f"{valor:.1f}".replace(".", ",") + " GB"


def _recomendacao_ram(ram_gb: float) -> dict:
    if ram_gb <= 0:
        return {
            "res": "16x",
            "res_permitidas": ["8x", "16x"],
            "texto": "Não foi possível ler a RAM — comece com texturas 16x e aloque 2 a 3 GB para o Minecraft.",
        }
    if ram_gb < 8:
        return {
            "res": "8x",
            "res_permitidas": ["8x"],
            "texto": f"{_formatar_gb(ram_gb)} de RAM — prefira texturas 8x e aloque 1 a 2 GB para o Minecraft.",
        }
    if ram_gb < 16:
        return {
            "res": "16x",
            "res_permitidas": ["8x", "16x"],
            "texto": f"{_formatar_gb(ram_gb)} de RAM — boa para texturas 16x; aloque 2 a 3 GB para o Minecraft. 32x funciona, mas pesa mais.",
        }
    return {
        "res": "32x",
        "res_permitidas": ["8x", "16x", "32x"],
        "texto": f"{_formatar_gb(ram_gb)} de RAM — RAM ótima: pode usar texturas 16x e 32x e alocar 3 a 4 GB para o Minecraft.",
    }


def _candidatos_java(mc_dir: str | Path | None) -> list[str]:
    achados: list[str] = []

    def adicionar(p: str | Path | None) -> None:
        if not p:
            return
        try:
            caminho = Path(p)
            if caminho.is_file() and caminho.name.lower() in ("java.exe", "javaw.exe"):
                chave = os.path.normcase(str(caminho))
                if chave not in [os.path.normcase(x) for x in achados]:
                    achados.append(str(caminho))
        except OSError:
            pass

    adicionar(shutil.which("java"))

    bases = [os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)")]
    for base in bases:
        if not base:
            continue
        pasta = Path(base) / "Java"
        if not pasta.is_dir():
            continue
        try:
            dirs = sorted(pasta.iterdir(), key=lambda d: (0 if re.match(r"^(jre|jdk)1\.8", d.name, re.I) else 1, d.name.lower()))
        except OSError:
            continue
        for d in dirs:
            if d.is_dir():
                adicionar(d / "bin" / "java.exe")

    if mc_dir:
        runtime = Path(mc_dir) / "runtime"
        if runtime.is_dir():
            try:
                for exe in sorted(runtime.glob("*/*/*/bin/java.exe")):
                    adicionar(exe)
                for exe in sorted(runtime.glob("*/bin/java.exe")):
                    adicionar(exe)
            except OSError:
                pass

    # Java 8 primeiro, depois os demais (máximo 6 candidatos).
    def prioridade(caminho: str) -> int:
        return 0 if "1.8" in caminho or "java-8" in caminho.lower() or "jre1.8" in caminho.lower() else 1

    return sorted(achados, key=prioridade)[:6]


def detectar_java(mc_dir: str | Path | None = None) -> dict:
    candidatos = []
    for exe in _candidatos_java(mc_dir):
        saida = b""
        try:
            r = subprocess.run([exe, "-version"], capture_output=True, timeout=12, creationflags=CRIAR_SEM_JANELA)
            saida = (r.stdout or b"") + b"\n" + (r.stderr or b"")
        except Exception:
            continue
        linhas = [l.strip() for l in saida.decode("utf-8", "replace").splitlines() if l.strip()]
        texto = linhas[0] if linhas else ""
        eh8 = bool(re.search(r'"1\.8\.', texto)) or "1.8.0_" in texto
        candidatos.append({"caminho": exe, "texto": texto, "eh_java8": eh8})

    if not candidatos:
        return {"encontrado": False, "caminho": "", "texto": "", "eh_java8": False, "candidatos": []}

    escolhido = next((c for c in candidatos if c["eh_java8"]), candidatos[0])
    return {"encontrado": True, **escolhido, "candidatos": candidatos}


def coletar_hardware(mc_dir: str | Path | None = None) -> dict:
    wmi = _hardware_wmi()
    os_info = wmi.get("os") if isinstance(wmi.get("os"), dict) else {}
    cpu_info = wmi.get("cpu") if isinstance(wmi.get("cpu"), dict) else {}
    gpus_raw = wmi.get("gpu")
    if isinstance(gpus_raw, str):
        gpus = [gpus_raw]
    elif isinstance(gpus_raw, list):
        gpus = [str(g) for g in gpus_raw if g]
    else:
        gpus = []

    sistema = str(os_info.get("Caption") or platform.platform()).strip()
    arq = str(os_info.get("OSArchitecture") or "").strip()
    if arq:
        arq = arq.replace("64-bit", "64 bits").replace("32-bit", "32 bits")
        sistema = f"{sistema} ({arq})"

    ram_gb = 0.0
    try:
        if os_info.get("TotalVisibleMemorySize"):
            ram_gb = round(float(os_info["TotalVisibleMemorySize"]) / 1048576, 1)
    except Exception:
        ram_gb = 0.0
    if ram_gb <= 0:
        ram_gb = _ram_fallback_gb()

    cpu = str(cpu_info.get("Name") or platform.processor() or "Não foi possível ler").strip()
    cpu = re.sub(r"\s+", " ", cpu)
    nucleos = cpu_info.get("NumberOfCores")
    threads = cpu_info.get("NumberOfLogicalProcessors")

    gpu_texto = ", ".join(gpus) if gpus else "Não foi possível ler"

    java = detectar_java(mc_dir)
    recomendacao = _recomendacao_ram(ram_gb)
    if not java["encontrado"]:
        recomendacao["dica_java"] = "Java não encontrado — instale o Java 8 para o Forge 1.8.9 funcionar."
    elif not java["eh_java8"]:
        recomendacao["dica_java"] = "O Java encontrado não é o Java 8 — o Forge 1.8.9 pede Java 8."
    else:
        recomendacao["dica_java"] = "Java 8 encontrado — perfeito para o Forge 1.8.9."

    return {
        "sistema": sistema,
        "ram_gb": ram_gb,
        "ram_texto": _formatar_gb(ram_gb) if ram_gb > 0 else "Não foi possível ler",
        "cpu": cpu,
        "cpu_nucleos": nucleos,
        "cpu_threads": threads,
        "gpu": gpu_texto,
        "gpus": gpus,
        "java": java,
        "recomendacao": recomendacao,
    }
