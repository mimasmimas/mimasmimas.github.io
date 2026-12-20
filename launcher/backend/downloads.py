"""Gerenciador de downloads em segundo plano (mods .jar e texturas .zip)."""
from __future__ import annotations

import copy
import os
import re
import threading
import time
from pathlib import Path

import requests

USER_AGENT = "NOVA-Launcher/1.0 (+https://mimasmimas.github.io/)"
TAMANHO_MINIMO = 1000


class CanceladoError(Exception):
    pass


def sanitizar_nome(nome: str, padrao: str = "arquivo") -> str:
    nome = Path(str(nome or "")).name
    nome = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", nome).strip().rstrip(". ")
    if not nome or nome in (".", ".."):
        nome = padrao
    return nome


class GerenciadorDownloads:
    def __init__(self, timeout: tuple[float, float] = (15, 90)):
        self.timeout = timeout
        self._lock = threading.Lock()
        self._cancelar = threading.Event()
        self._thread: threading.Thread | None = None
        self._estado = self._estado_inicial()

    @staticmethod
    def _estado_inicial() -> dict:
        return {
            "ativo": False,
            "finalizado": False,
            "cancelado": False,
            "total": 0,
            "concluidos": 0,
            "ok": 0,
            "pulados": 0,
            "falhas": 0,
            "bytes_baixados": 0,
            "bytes_atual": 0,
            "bytes_total_atual": 0,
            "atual": "",
            "iniciado_em": None,
            "terminado_em": None,
            "mensagem": "",
            "itens": [],
        }

    def ocupado(self) -> bool:
        with self._lock:
            return bool(self._estado["ativo"])

    def progresso(self) -> dict:
        with self._lock:
            return copy.deepcopy(self._estado)

    def cancelar(self) -> dict:
        if self.ocupado():
            self._cancelar.set()
            return {"ok": True}
        return {"ok": False, "erro": "Nenhum download em andamento."}

    def iniciar(self, itens: list[dict], pasta_mods: str, pasta_rp: str) -> dict:
        if not itens:
            return {"ok": False, "erro": "Nenhum item para baixar."}
        with self._lock:
            if self._estado["ativo"]:
                return {"ok": False, "erro": "Já existe um download em andamento."}
            self._cancelar.clear()
            self._estado = self._estado_inicial()
            self._estado.update(
                {
                    "ativo": True,
                    "total": len(itens),
                    "iniciado_em": time.time(),
                    "mensagem": "Iniciando download...",
                    "itens": [
                        {
                            "id": i["id"],
                            "nome": i["nome"],
                            "arquivo": i["arquivo"],
                            "pasta": i["pasta"],
                            "status": "pendente",
                            "erro": "",
                        }
                        for i in itens
                    ],
                }
            )
        self._thread = threading.Thread(target=self._executar, args=(itens, pasta_mods, pasta_rp), daemon=True)
        self._thread.start()
        return {"ok": True, "total": len(itens)}

    def _executar(self, itens: list[dict], pasta_mods: str, pasta_rp: str) -> None:
        cancelado = False
        try:
            for idx, item in enumerate(itens):
                if self._cancelar.is_set():
                    cancelado = True
                    break
                eh_rp = item.get("pasta") == "resourcepacks"
                destino_dir = Path(pasta_rp if eh_rp else pasta_mods)
                padrao = f"{item['id']}.{'zip' if eh_rp else 'jar'}"
                arquivo = sanitizar_nome(item.get("arquivo") or padrao, padrao)
                caminho = destino_dir / arquivo

                with self._lock:
                    self._estado["atual"] = item["nome"]
                    self._estado["bytes_atual"] = 0
                    self._estado["bytes_total_atual"] = 0
                    self._estado["mensagem"] = f"Baixando {item['nome']}..."
                    self._estado["itens"][idx]["status"] = "baixando"

                try:
                    destino_dir.mkdir(parents=True, exist_ok=True)
                    if caminho.exists() and caminho.stat().st_size > 0:
                        with self._lock:
                            self._estado["itens"][idx]["status"] = "ja_existe"
                            self._estado["pulados"] += 1
                            self._estado["concluidos"] += 1
                        continue

                    tmp = destino_dir / (arquivo + ".part")
                    self._baixar(item["url"], tmp)
                    if self._cancelar.is_set():
                        raise CanceladoError()
                    tamanho = tmp.stat().st_size
                    if tamanho < TAMANHO_MINIMO:
                        raise RuntimeError(f"arquivo muito pequeno ({tamanho} bytes)")
                    os.replace(tmp, caminho)
                    with self._lock:
                        self._estado["itens"][idx]["status"] = "ok"
                        self._estado["ok"] += 1
                        self._estado["concluidos"] += 1
                except CanceladoError:
                    self._limpar(caminho.with_name(arquivo + ".part"))
                    with self._lock:
                        self._estado["itens"][idx]["status"] = "cancelado"
                    cancelado = True
                    break
                except Exception as e:
                    self._limpar(caminho.with_name(arquivo + ".part"))
                    with self._lock:
                        self._estado["itens"][idx]["status"] = "falhou"
                        self._estado["itens"][idx]["erro"] = str(e)[:240]
                        self._estado["falhas"] += 1
                        self._estado["concluidos"] += 1
        finally:
            with self._lock:
                if cancelado:
                    for it in self._estado["itens"]:
                        if it["status"] in ("pendente", "baixando"):
                            it["status"] = "cancelado"
                self._estado["ativo"] = False
                self._estado["finalizado"] = True
                self._estado["cancelado"] = cancelado
                self._estado["atual"] = ""
                self._estado["terminado_em"] = time.time()
                if cancelado:
                    self._estado["mensagem"] = "Download cancelado."
                else:
                    self._estado["mensagem"] = (
                        f"Concluído: {self._estado['ok']} baixados, "
                        f"{self._estado['pulados']} já existiam, {self._estado['falhas']} falhas."
                    )

    @staticmethod
    def _limpar(caminho: Path) -> None:
        try:
            if caminho.exists():
                caminho.unlink()
        except OSError:
            pass

    def _baixar(self, url: str, destino: Path) -> None:
        if not str(url).startswith(("http://", "https://")):
            raise RuntimeError("URL inválida")
        with requests.get(
            url, stream=True, timeout=self.timeout, allow_redirects=True, headers={"User-Agent": USER_AGENT}
        ) as r:
            r.raise_for_status()
            total = int(r.headers.get("Content-Length") or 0)
            with self._lock:
                self._estado["bytes_atual"] = 0
                self._estado["bytes_total_atual"] = total
            with open(destino, "wb") as f:
                for chunk in r.iter_content(chunk_size=64 * 1024):
                    if self._cancelar.is_set():
                        raise CanceladoError()
                    if not chunk:
                        continue
                    f.write(chunk)
                    with self._lock:
                        self._estado["bytes_atual"] += len(chunk)
                        self._estado["bytes_baixados"] += len(chunk)
