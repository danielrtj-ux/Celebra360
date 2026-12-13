"""Validate and render the checked-in competitive requirement registry."""
import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'docs/PARIDADE.json'
TARGET = ROOT / 'docs/MATRIZ-PARIDADE.md'
LABELS = {'API': 'API testada (alpha)', 'L': 'Parcial/local', 'P': 'Planejado'}

def render(data):
    items = data['requirements']
    counts = Counter(r['status'] for r in items)
    lines = ['# Matriz de paridade funcional — Celebra360', '',
             'Escopo consolidado do levantamento anterior de 20 plataformas e do Plano Master. Não é uma auditoria atual de recursos/planos dos concorrentes. Nenhuma paridade integral ou superioridade está certificada.', '',
             f"**{len(items)} requisitos rastreados**: {counts['API']} com teste de API relacionado, {counts['L']} parciais/locais e {counts['P']} planejados. Um teste pode sustentar mais de um requisito; não confundir itens com número de testes.", '',
             'API testada significa comportamento delimitado no servidor de demonstração, não funcionalidade comercial integral. Parcial/local significa trecho de código existente ou fluxo de interface ainda não homologado. Planejado significa não entregue. Toda a alpha está bloqueada para uso real e publicação.', '',
             'Referências: [benchmark](REFERENCIAS-COMPETITIVAS.md), [Plano Master](PLANO-MASTER.md), [segurança](SEGURANCA.md), [evidências](EVIDENCIAS.md). A coluna de aceite descreve a meta e/ou o limite comprovado, não certificação.', '']
    modules = data['modules']
    for m, label in modules.items():
        lines.extend([f'## {label} (`{m}`)', '', '| ID | Requisito | Estado | Evidência / aceite |', '|---|---|---|---|'])
        for r in items:
            if r['module'] == m:
                ev = f"`{r['evidence']}` — " if r['evidence'] != '-' else ''
                lines.append(f"| {r['id']} | {r['feature']} | {LABELS[r['status']]} | {ev}{r['acceptance']} |")
        lines.append('')
    return '\n'.join(lines).rstrip() + '\n'

def main():
    p = argparse.ArgumentParser();p.add_argument('--write', action='store_true'); args=p.parse_args()
    data=json.loads(SOURCE.read_text(encoding='utf-8')); reqs=data['requirements']; mods=data['modules']; ids=set(); features=set()
    tests='\n'.join(x.read_text(encoding='utf-8') for x in (ROOT/'tests').glob('test*.py'))
    for r in reqs:
        assert r['module'] in mods and (ROOT/f"docs/SPEC-{r['module']}.md").is_file(), r
        assert r['id'] not in ids and r['id'].startswith(r['module'].upper()+'-'),r
        assert (r['module'],r['feature']) not in features,r
        ids.add(r['id']);features.add((r['module'],r['feature']))
        assert r['status'] in LABELS and r['acceptance'].strip(),r
        if r['status']=='API':assert 'def '+r['evidence']+'(' in tests,r
        if r['status']=='L' and not r['evidence'].startswith('test_'):assert (ROOT/r['evidence']).is_file(),r
        if r['status']=='P':assert r['evidence']=='-',r
    assert {r['module'] for r in reqs}==set(mods)
    md=render(data)
    if args.write:TARGET.write_text(md,encoding='utf-8')
    else:assert TARGET.read_text(encoding='utf-8')==md,'Run python scripts/check_parity.py --write'
    print('PASS parity registry:',len(reqs),'requirements;',dict(Counter(r['status'] for r in reqs)))

if __name__=='__main__':main()
