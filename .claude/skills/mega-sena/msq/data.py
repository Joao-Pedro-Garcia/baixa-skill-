"""Leitura, validação, download e cache dos resultados históricos."""
import csv, datetime as dt, hashlib, json, os, time, urllib.request
from dataclasses import dataclass
import numpy as np

CAMPOS = ["concurso", "data", "d1", "d2", "d3", "d4", "d5", "d6"]
API = "https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena/"


class DadosInvalidos(ValueError):
    pass


@dataclass
class Historico:
    concursos: np.ndarray  # (n,) int
    datas: np.ndarray      # (n,) datetime64[D]
    dezenas: np.ndarray    # (n, 6) int16 ordenadas
    fonte_hash: str
    avisos: list

    def ate(self, t):
        """Somente os sorteios anteriores ao índice t (sem informação futura)."""
        h = Historico(self.concursos[:t], self.datas[:t], self.dezenas[:t], f"{self.fonte_hash}:{t}", [])
        h.dezenas.setflags(write=False)
        return h

    def __len__(self):
        return len(self.concursos)


def validar_linhas(linhas, hoje=None):
    """Valida linhas (concurso, data, 6 dezenas). Erros param; avisos só informam."""
    hoje = hoje or dt.date.today()
    erros, avisos, vistos, ant = [], [], {}, None
    conc, datas, dez = [], [], []
    for i, l in enumerate(linhas, start=2):
        try:
            c = int(l["concurso"])
            d = dt.date.fromisoformat(str(l["data"]).strip())
            ns = [int(l[f"d{j}"]) for j in range(1, 7)]
        except (KeyError, ValueError, TypeError) as e:
            erros.append(f"linha {i}: campo ausente ou inválido ({e})"); continue
        if c <= 0: erros.append(f"linha {i}: concurso {c} inválido")
        if c in vistos: erros.append(f"linha {i}: concurso {c} repetido (linha {vistos[c]})")
        vistos[c] = i
        if any(n < 1 or n > 60 for n in ns): erros.append(f"linha {i}: dezena fora de 1..60 {ns}")
        if len(set(ns)) != 6: erros.append(f"linha {i}: dezenas repetidas {ns}")
        if d > hoje: erros.append(f"linha {i}: data {d} no futuro")
        if ant and c < ant[0]: erros.append(f"linha {i}: concurso {c} fora de ordem")
        if ant and c > ant[0] and d < ant[1]: erros.append(f"linha {i}: data {d} anterior à do concurso {ant[0]}")
        ant = (c, d)
        conc.append(c); datas.append(d); dez.append(sorted(ns))
    if erros:
        raise DadosInvalidos("\n".join(erros[:50]) + (f"\n... e mais {len(erros)-50}" if len(erros) > 50 else ""))
    if not conc:
        raise DadosInvalidos("arquivo sem sorteios")
    faltando = sorted(set(range(conc[0], conc[-1] + 1)) - set(conc))
    if faltando:
        avisos.append(f"{len(faltando)} concursos ausentes na sequência (ex.: {faltando[:5]})")
    tup = [tuple(x) for x in dez]
    if len(set(tup)) != len(tup):
        avisos.append("há sorteios com as mesmas 6 dezenas (confira se não é linha duplicada)")
    return conc, datas, dez, avisos


def carregar(caminho):
    with open(caminho, newline="", encoding="utf-8") as f:
        bruto = f.read()
    linhas = list(csv.DictReader(bruto.splitlines()))
    if not linhas or set(CAMPOS) - set(linhas[0].keys()):
        raise DadosInvalidos(f"cabeçalho esperado: {','.join(CAMPOS)}")
    conc, datas, dez, avisos = validar_linhas(linhas)
    h = Historico(np.array(conc), np.array(datas, dtype="datetime64[D]"),
                  np.array(dez, dtype=np.int16), hashlib.sha256(bruto.encode()).hexdigest()[:16], avisos)
    h.dezenas.setflags(write=False)
    return h


def salvar(caminho, registros):
    os.makedirs(os.path.dirname(os.path.abspath(caminho)), exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(CAMPOS)
        for c, d, ns in sorted(registros):
            w.writerow([c, d, *sorted(ns)])


def _get(url, tentativas=4):
    for k in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception:
            if k == tentativas - 1: raise
            time.sleep(2 ** k)


def baixar(caminho, pausa=0.15, log=print):
    """Baixa da API oficial da Caixa só os concursos que faltam no CSV."""
    existentes = {}
    if os.path.exists(caminho):
        h = carregar(caminho)
        existentes = {int(c): (int(c), str(d), [int(x) for x in ns]) for c, d, ns in zip(h.concursos, h.datas, h.dezenas)}
    ultimo = _get(API)["numero"]
    novos = 0
    for n in range(1, ultimo + 1):
        if n in existentes: continue
        j = _get(f"{API}{n}")
        d = dt.datetime.strptime(j["dataApuracao"], "%d/%m/%Y").date().isoformat()
        existentes[n] = (n, d, [int(x) for x in j["listaDezenas"]])
        novos += 1
        if novos % 200 == 0:
            salvar(caminho, existentes.values()); log(f"  {n}/{ultimo} concursos")
        time.sleep(pausa)
    salvar(caminho, existentes.values())
    return ultimo, novos
