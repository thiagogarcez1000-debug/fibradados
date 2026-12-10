"""Painel interativo de disponibilidade (card C11) – gera um único arquivo HTML, sem servidor e sem internet.

Uso: python analise/painel.py
Entrada: dados/tratado/ (saídas de verificar_coleta.py, eventos.py e cadastro_integrado.py)
Saída:   dados/tratado/painel_disponibilidade.html (fora do Git: tem nomes de unidades)

O painel mostra sempre, no topo, o período analisado, a população considerada, os pontos excluídos
e as limitações dos indicadores (orientação da Sprint 03). Não exibe IPs.
"""
import json
from datetime import datetime
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
TRAT = BASE / "dados" / "tratado"
TIPOS = {"unidade": "Unidade", "camera": "Câmera", "wifi": "Wi-Fi", "olt": "OLT", "switch": "Switch"}


def carregar():
    vc = pd.read_csv(TRAT / "verificacao_coleta.csv", index_col=0)["valor"]
    ind = pd.read_csv(TRAT / "indicadores_ponto.csv")
    cad = pd.read_csv(TRAT / "cadastro_pontos.csv", usecols=["chave", "nome", "lat", "lon"])
    ind = ind.merge(cad, on="chave", how="left")
    ev = pd.read_csv(TRAT / "eventos.csv", parse_dates=["inicio", "fim"])
    ev = ev.merge(cad[["chave", "nome"]], on="chave", how="left")
    gm = pd.read_csv(TRAT / "grupos_massa.csv") if (TRAT / "grupos_massa.csv").stat().st_size > 2 else pd.DataFrame()
    return vc, ind, ev, gm


def montar(vc, ind, ev, gm):
    persist = ind.sem_resposta_persistente == True  # noqa: E712
    ativos = ind[~persist]
    compl = ev[ev.completo == True] if len(ev) else ev  # noqa: E712
    pontos = [{"n": (r.nome if isinstance(r.nome, str) and r.nome.strip() else "(sem nome no cadastro)"),
               "t": TIPOS.get(r.tipo, str(r.tipo)), "o": r.olt if isinstance(r.olt, str) else "—",
               "d": None if pd.isna(r.disponibilidade_pct) else float(r.disponibilidade_pct),
               "q": int(r.quedas), "m": None if pd.isna(r.mttr_min) else float(r.mttr_min),
               "p": bool(r.sem_resposta_persistente),
               "y": None if pd.isna(r.lat) else round(float(r.lat), 5), "x": None if pd.isna(r.lon) else round(float(r.lon), 5)}
              for r in ind.itertuples()]
    eventos = [{"n": r.nome if isinstance(r.nome, str) else "", "t": TIPOS.get(r.tipo, str(r.tipo)),
                "o": r.olt if isinstance(r.olt, str) else "—",
                "i": r.inicio.strftime("%d/%m %H:%M"), "dia": r.inicio.strftime("%Y-%m-%d"), "h": int(r.inicio.hour), "f": "" if pd.isna(r.fim) else r.fim.strftime("%d/%m %H:%M"),
                "min": float(r.duracao_min), "c": bool(r.completo)} for r in ev.itertuples()]
    grupos = [{"olt": r.olt, "porta": f"{int(r.porta_gpon)}" if pd.notna(r.porta_gpon) else f"{int(r.portas)} portas",
               "inicio": pd.Timestamp(r.inicio).strftime("%d/%m %H:%M"), "pontos": int(r.pontos),
               "class": r.classificacao} for r in gm.itertuples()] if len(gm) else []
    return {
        "gerado": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "periodo": [pd.Timestamp(vc["primeiro_ciclo"]).strftime("%d/%m/%Y %H:%M"), pd.Timestamp(vc["ultimo_ciclo"]).strftime("%d/%m/%Y %H:%M")],
        "horas": float(vc["horas_cobertas"]),
        "cobertura": float(vc.get("cobertura_valida_pct", vc["cobertura_CS01_pct"])),
        "ausentes": int(float(vc.get("ciclos_ausentes", 0))), "invalidos": int(float(vc["ciclos_invalidos"])),
        "ciclos_validos": int(float(vc["ciclos_validos"])),
        "total": len(ind), "ativos": len(ativos), "persist": int(persist.sum()),
        "disp": round(float(ativos.disponibilidade_pct.mean()), 1),
        "quedas": len(ev), "completas": len(compl),
        "mttr": round(float(compl.duracao_min.mean()), 1) if len(compl) else None,
        "mediana": round(float(compl.duracao_min.median()), 1) if len(compl) else None,
        "pontos": pontos, "eventos": eventos, "grupos": grupos,
        "dias": [ev.inicio.min().strftime("%Y-%m-%d"), ev.inicio.max().strftime("%Y-%m-%d")] if len(ev) else ["", ""],
    }


HTML = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FibraDados – Disponibilidade da rede óptica</title>
<style>
:root{--fg:#1d2733;--mut:#5b6775;--bd:#d9dee5;--bg:#f6f8fa;--az:#1f5fa8;--vm:#b3261e;--am:#b26a00;--vd:#2e7d32}
*{box-sizing:border-box}body{margin:0;font:14px/1.45 system-ui,Segoe UI,Arial,sans-serif;color:var(--fg);background:var(--bg)}
header{background:#fff;border-bottom:1px solid var(--bd);padding:14px 20px}h1{margin:0;font-size:19px}h2{font-size:15px;margin:0 0 8px}
.sub{color:var(--mut);font-size:13px}main{padding:16px 20px;max-width:1280px;margin:auto}
.grid{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}
.card{background:#fff;border:1px solid var(--bd);border-radius:8px;padding:12px 14px}
.k{font-size:24px;font-weight:600}.l{color:var(--mut);font-size:12px}
.aviso{background:#fff8e6;border:1px solid #f0d48a;border-radius:8px;padding:10px 14px;margin:12px 0;font-size:13px}
.aviso ul{margin:4px 0 0 18px;padding:0}
.duas{display:grid;gap:12px;grid-template-columns:1fr 1fr;margin-top:12px}@media(max-width:820px){.duas{grid-template-columns:1fr}}
.filtros{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 8px}select,input{font:inherit;padding:5px 8px;border:1px solid var(--bd);border-radius:6px;background:#fff}
table{width:100%;border-collapse:collapse;background:#fff;font-size:13px}th,td{padding:6px 8px;border-bottom:1px solid #eef1f4;text-align:left}
th{background:#f0f3f6;cursor:pointer;position:sticky;top:0}td.n{text-align:right;font-variant-numeric:tabular-nums}
.tab{max-height:420px;overflow:auto;border:1px solid var(--bd);border-radius:8px}
.tag{font-size:11px;padding:1px 6px;border-radius:10px;background:#eef1f4;color:var(--mut)}
.bar{fill:var(--az)}.bar.r{fill:var(--vm)}svg text{font-size:10px;fill:var(--mut)}
</style></head><body>
<header><h1>FibraDados – Disponibilidade da rede óptica municipal (GPON)</h1>
<div class="sub">Gerência de TI – Prefeitura de Anápolis · gerado em <span id="ger"></span> · dados internos, sem IPs</div></header>
<main>
<div class="grid">
 <div class="card"><div class="l">Período analisado</div><div class="k" style="font-size:16px" id="per"></div><div class="l" id="perh"></div></div>
 <div class="card"><div class="l">Pontos cadastrados</div><div class="k" id="tot"></div><div class="l">população do cadastro integrado</div></div>
 <div class="card"><div class="l">Considerados nos indicadores</div><div class="k" id="atv"></div><div class="l" id="atvp"></div></div>
 <div class="card"><div class="l">Excluídos (sem resposta em todo o período)</div><div class="k" style="color:var(--am)" id="exc"></div><div class="l" id="excp"></div></div>
 <div class="card"><div class="l">Disponibilidade média dos considerados</div><div class="k" id="disp"></div><div class="l">não vale para os excluídos</div></div>
 <div class="card"><div class="l">Quedas confirmadas</div><div class="k" id="qd"></div><div class="l" id="qdc"></div></div>
 <div class="card"><div class="l">MTTR (média) · mediana</div><div class="k" id="mttr"></div><div class="l">só quedas com início e fim observados</div></div>
</div>
<div class="aviso"><b>Limitações – leia antes de usar os números</b><ul>
 <li>A disponibilidade é calculada só sobre os pontos que responderam ao menos uma vez no período; os excluídos não foram tratados como “100% fora”, nem como “disponíveis”: precisam de verificação da equipe.</li>
 <li>“Sem resposta” no ping não prova queda física: um ponto pode bloquear ping (câmeras e alguns equipamentos). As causas indicadas nos grupos de quedas simultâneas são <b>hipóteses</b> até a conferência da equipe técnica.</li>
 <li>Período, cobertura da coleta e regras de cálculo: ver relatório do projeto (CS01) e docs/regras_eventos.md.</li></ul></div>
<div class="filtros"><b>Período das quedas:</b> de <input type="date" id="d1"> a <input type="date" id="d2">
 <span class="sub">(filtra quedas, gráfico por hora, mapa e tabela; a disponibilidade é sempre a do período inteiro)</span></div>
<div class="duas">
 <div class="card"><h2>Quedas por hora do dia (início)</h2><svg id="hora" viewBox="0 0 480 150" width="100%"></svg></div>
 <div class="card"><h2>Disponibilidade média por OLT (considerados)</h2><svg id="olt" viewBox="0 0 480 150" width="100%"></svg></div>
</div>
<div class="card" style="margin-top:12px"><h2>Mapa dos pontos (posição do cadastro, sem mapa de fundo)</h2>
 <div class="sub">Tamanho e cor = quedas no período filtrado (cinza: sem queda; laranja: 1–2; vermelho: 3 ou mais). Pontos excluídos e sem coordenada não aparecem; pontos dos distritos aparecem na borda do quadro.</div>
 <svg id="mapa" viewBox="0 0 900 520" width="100%" style="background:#fbfcfd;border:1px solid var(--bd);border-radius:6px;margin-top:6px"></svg></div>
<div class="card" style="margin-top:12px"><h2>Quedas simultâneas (3 ou mais pontos em até 10 min)</h2><div id="grp"></div></div>
<div class="filtros">
 <select id="ft"><option value="">Todos os tipos</option></select>
 <select id="fo"><option value="">Todas as OLTs</option></select>
 <select id="fp"><option value="atv">Só considerados</option><option value="exc">Só excluídos</option><option value="">Todos</option></select>
 <input id="fb" placeholder="Buscar unidade…" size="24"><button id="exp">Exportar CSV</button><span class="sub" id="cont"></span></div>
<div class="tab"><table><thead><tr><th data-k="n">Ponto</th><th data-k="t">Tipo</th><th data-k="o">OLT</th>
<th data-k="d">Disponib. %</th><th data-k="q">Quedas no período</th><th data-k="m">MTTR min</th></tr></thead><tbody id="tb"></tbody></table></div>
<h2 style="margin-top:16px">Quedas do ponto selecionado</h2><div class="tab" style="max-height:260px"><table><thead><tr><th>Ponto</th><th>Início</th><th>Retorno</th><th>Duração (min)</th></tr></thead><tbody id="te"><tr><td colspan="4" class="sub">Clique num ponto da tabela acima.</td></tr></tbody></table></div>
</main>
<script>
const D=__DADOS__;
const $=id=>document.getElementById(id), f1=x=>x==null?"—":x.toLocaleString("pt-BR",{maximumFractionDigits:1});
$("ger").textContent=D.gerado;$("per").textContent=D.periodo[0]+" a "+D.periodo[1];
$("perh").textContent=f1(D.horas)+" h · "+D.ciclos_validos+" ciclos válidos · cobertura "+f1(D.cobertura)+"% · "+D.ausentes+" ciclo(s) ausente(s), "+D.invalidos+" inválido(s)";
$("tot").textContent=D.total;$("atv").textContent=D.ativos;$("atvp").textContent=f1(100*D.ativos/D.total)+"% dos cadastrados";
$("exc").textContent=D.persist;$("excp").textContent=f1(100*D.persist/D.total)+"% dos cadastrados";
$("disp").textContent=f1(D.disp)+"%";$("qd").textContent=D.quedas;$("qdc").textContent=D.completas+" com início e fim observados";
$("mttr").textContent=f1(D.mttr)+" · "+f1(D.mediana)+" min";
function barras(svg,vals,rot,fmt,ymax,ruim){const W=480,H=150,b=20,n=vals.length,w=(W-30)/n;let s="";
 vals.forEach((v,i)=>{const h=ymax?(H-b-14)*v/ymax:0,x=26+i*w;s+=`<rect class="bar${ruim&&ruim(v)?" r":""}" x="${x+1}" y="${H-b-h}" width="${w-2}" height="${h}"><title>${rot[i]}: ${fmt(v)}</title></rect>`;
 if(n<=8||i%2==0)s+=`<text x="${x+w/2}" y="${H-6}" text-anchor="middle">${rot[i]}</text>`;if(n<=8)s+=`<text x="${x+w/2}" y="${H-b-h-3}" text-anchor="middle">${fmt(v)}</text>`});
 svg.innerHTML=s}
$("d1").value=$("d1").min=$("d2").min=D.dias[0];$("d2").value=$("d1").max=$("d2").max=D.dias[1];
const evP=()=>D.eventos.filter(e=>e.dia>=$("d1").value&&e.dia<=$("d2").value);
function qPorPonto(){const m={};evP().forEach(e=>m[e.n]=(m[e.n]||0)+1);return m}
function hora(){const h=Array(24).fill(0);evP().forEach(e=>h[e.h]++);barras($("hora"),h,h.map((_,i)=>i+"h"),v=>v,Math.max(...h,1))}
function mapa(){const P=D.pontos.filter(p=>!p.p&&p.x!=null&&p.y!=null),q=qPorPonto();if(!P.length){$("mapa").innerHTML="";return}
 const qt=(a,f)=>{a=[...a].sort((m,n)=>m-n);return a[Math.floor(f*(a.length-1))]},xs=P.map(p=>p.x),ys=P.map(p=>p.y);
 const x0=qt(xs,.03),x1=qt(xs,.97),y0=qt(ys,.03),y1=qt(ys,.97),cl=(v,a,b)=>Math.max(a,Math.min(b,v));
 const k=Math.min(860/(x1-x0||1),480/(y1-y0||1)),ox=(860-(x1-x0)*k)/2,oy=(480-(y1-y0)*k)/2,X=x=>20+ox+(cl(x,x0,x1)-x0)*k,Y=y=>500-oy-(cl(y,y0,y1)-y0)*k;
 $("mapa").innerHTML=P.sort((a,b)=>(q[a.n]||0)-(q[b.n]||0)).map(p=>{const n=q[p.n]||0,c=n>=3?"#b3261e":n>=1?"#e08a00":"#9aa5b1",r=n>=3?7:n>=1?5:3;
  return `<circle cx="${X(p.x).toFixed(1)}" cy="${Y(p.y).toFixed(1)}" r="${r}" fill="${c}" fill-opacity=".8"><title>${p.n} (${p.t}, ${p.o}) – ${n} queda(s) no período · disp. ${f1(p.d)}%</title></circle>`}).join("")}
const porO={};D.pontos.filter(p=>!p.p&&p.o!="—").forEach(p=>{(porO[p.o]=porO[p.o]||[]).push(p.d)});
const ol=Object.keys(porO).sort(),om=ol.map(o=>porO[o].reduce((a,b)=>a+b,0)/porO[o].length);
barras($("olt"),om,ol,v=>f1(v)+"%",100,v=>v<95);
$("grp").innerHTML=D.grupos.length?"<table><tr><th>OLT</th><th>Porta</th><th>Início</th><th>Pontos</th><th>Classificação</th></tr>"+D.grupos.map(g=>`<tr><td>${g.olt}</td><td>${g.porta}</td><td>${g.inicio}</td><td class="n">${g.pontos}</td><td>${g.class}</td></tr>`).join("")+"</table>":"<span class='sub'>Nenhum grupo no período.</span>";
[...new Set(D.pontos.map(p=>p.t))].sort().forEach(t=>$("ft").add(new Option(t,t)));
[...new Set(D.pontos.map(p=>p.o))].sort().forEach(o=>$("fo").add(new Option(o,o)));
let ord={k:"q",s:-1};
function tabela(){const t=$("ft").value,o=$("fo").value,p=$("fp").value,b=$("fb").value.toLowerCase();
 const q=qPorPonto();D.pontos.forEach(x=>x.q=x.p?0:(q[x.n]||0));
 let L=D.pontos.filter(x=>(!t||x.t==t)&&(!o||x.o==o)&&(!p||(p=="exc")==x.p)&&(!b||x.n.toLowerCase().includes(b)));
 L.sort((a,c)=>{const A=a[ord.k],C=c[ord.k];return (A==null)-(C==null)||(A<C?-1:A>C?1:0)*ord.s});
 $("cont").textContent=L.length+" ponto(s)";
 $("tb").innerHTML=L.map(x=>`<tr data-n="${x.n.replace(/"/g,"&quot;")}"><td>${x.n}${x.p?' <span class="tag">sem resposta</span>':""}</td><td>${x.t}</td><td>${x.o}</td><td class="n">${x.p?"—":f1(x.d)}</td><td class="n">${x.q}</td><td class="n">${f1(x.m)}</td></tr>`).join("")}
["ft","fo","fp"].forEach(i=>$(i).onchange=tabela);$("fb").oninput=tabela;
document.querySelectorAll("th[data-k]").forEach(th=>th.onclick=()=>{const k=th.dataset.k;ord={k,s:ord.k==k?-ord.s:(k=="n"||k=="t"||k=="o"?1:-1)};tabela()});
function atualizar(){hora();mapa();tabela()}$("d1").onchange=$("d2").onchange=atualizar;
$("exp").onclick=()=>{const rows=[...document.querySelectorAll("#tb tr")].map(tr=>[...tr.children].map(td=>'"'+td.textContent.replace(" sem resposta","").replace(/"/g,'""')+'"').join(";"));
 const csv="\ufeffPonto;Tipo;OLT;Disponibilidade %;Quedas no período;MTTR min\n"+rows.join("\n");
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([csv],{type:"text/csv"}));a.download="fibradados_pontos_"+$("d1").value+"_"+$("d2").value+".csv";a.click()};
$("tb").onclick=e=>{const tr=e.target.closest("tr");if(!tr)return;const n=tr.dataset.n,E=evP().filter(x=>x.n==n);
 $("te").innerHTML=E.length?E.map(x=>`<tr><td>${x.n}</td><td>${x.i}</td><td>${x.f||"<i>em aberto no fim do período</i>"}</td><td class="n">${f1(x.min)}</td></tr>`).join(""):`<tr><td colspan="4" class="sub">${n}: nenhuma queda confirmada no período.</td></tr>`};
atualizar();
</script></body></html>"""


def main():
    dados = montar(*carregar())
    saida = TRAT / "painel_disponibilidade.html"
    saida.write_text(HTML.replace("__DADOS__", json.dumps(dados, ensure_ascii=False)), encoding="utf-8")
    print(f"painel: {saida} | {dados['total']} pontos, {dados['ativos']} considerados, {dados['persist']} excluídos, "
          f"{dados['quedas']} quedas, período {dados['periodo'][0]} a {dados['periodo'][1]}")


if __name__ == "__main__":
    main()
