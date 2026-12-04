"""
Gera os diagramas de classes (Graphviz) a partir de diagrama-classes.dot:
  - diagrama-classes.png            (completo)
  - classes-visao-geral.png         (só nomes, todos os pacotes)
  - classes-factory-observer.png    (detalhe: factory + service + observer)
  - classes-adapter.png             (detalhe: channel + SDKs externos)
  - classes-dominio.png             (detalhe: domain + exception)
"""
import re, subprocess

src = open("diagrama-classes.dot", encoding="utf-8").read()
NODES = {m.group(1): m.group(2) for m in re.finditer(r"(\w+) \[label=<\s*(<table.*?</table>)>\];", src, re.S)}

def compact(name):
    t = NODES[name]
    bg = re.search(r'bgcolor="(#\w+)"', t).group(1)
    head = re.search(r"<tr><td>(.*?)</td></tr>", t, re.S).group(1)
    return (f'<table border="1" cellborder="0" cellspacing="0" cellpadding="4" bgcolor="{bg}">'
            f'<tr><td>{head}</td></tr></table>')

PKG = {
 "service": ["NotificationService"],
 "factory": ["NotificationSender", "EmailNotificationSender", "SmsNotificationSender", "PushNotificationSender"],
 "observer": ["DeliveryListener", "ConsoleAuditListener", "MetricsListener"],
 "channel": ["NotificationChannel", "EmailChannel", "SmsChannel", "PushChannel",
             "SmtpClient", "SmsGatewayClient", "PushProviderClient"],
 "domain / exception": ["Notification", "Recipient", "DeliveryResult", "ChannelType", "DeliveryStatus", "DeliveryException"],
}
S = ["EmailNotificationSender", "SmsNotificationSender", "PushNotificationSender"]
C = [("EmailChannel", "SmtpClient"), ("SmsChannel", "SmsGatewayClient"), ("PushChannel", "PushProviderClient")]
EDGES = (
  [(s, "NotificationSender", 'arrowhead=onormal, style=solid') for s in S] +
  [(c, "NotificationChannel", 'arrowhead=onormal, style=dashed') for c, _ in C] +
  [(l, "DeliveryListener", 'arrowhead=onormal, style=dashed') for l in ("ConsoleAuditListener", "MetricsListener")] +
  [(c, k, 'arrowhead=vee, arrowtail=diamond, dir=both, taillabel="1", headlabel="1", labelfontsize=8') for c, k in C] +
  [("NotificationService", "NotificationSender", 'arrowhead=vee, arrowtail=odiamond, dir=both, taillabel="1", headlabel="0..*", labelfontsize=8'),
   ("NotificationService", "DeliveryListener", 'arrowhead=vee, arrowtail=odiamond, dir=both, taillabel="1", headlabel="0..*", labelfontsize=8'),
   ("Notification", "Recipient", 'arrowhead=vee, headlabel="1", taillabel="*", labelfontsize=8'),
   ("Notification", "ChannelType", 'arrowhead=vee'),
   ("DeliveryResult", "DeliveryStatus", 'arrowhead=vee'),
   ("DeliveryResult", "ChannelType", 'arrowhead=vee'),
   ("NotificationSender", "NotificationChannel", 'arrowhead=vee, style=dashed, label="«create»"'),
   ("NotificationSender", "DeliveryResult", 'arrowhead=vee, style=dashed'),
   ("NotificationService", "DeliveryResult", 'arrowhead=vee, style=dashed'),
   ("NotificationChannel", "DeliveryException", 'arrowhead=vee, style=dashed, label="«throws»"'),
   ("DeliveryListener", "DeliveryResult", 'arrowhead=vee, style=dashed')]
)

def render(fname, detailed, compacts, rankdir="LR", clusters=False, dpi=150):
    out = [f'digraph G {{ graph [rankdir={rankdir}, fontname="DejaVu Sans", nodesep=0.4, ranksep=0.8, pad=0.25, bgcolor="white"];',
           'node [shape=plain, fontname="DejaVu Sans", fontsize=10]; edge [fontname="DejaVu Sans", fontsize=9, color="#333333"];']
    names = set(detailed) | set(compacts)
    def emit(n):
        body = NODES[n] if n in detailed else compact(n)
        return f'{n} [label=<{body}>];'
    if clusters:
        for i, (pkg, members) in enumerate(PKG.items()):
            out.append(f'subgraph cluster_{i} {{ label="{pkg}"; style=dashed; color="#888888"; fontsize=11;')
            out += [emit(m) for m in members if m in names]
            out.append('}')
    else:
        out += [emit(n) for n in names]
    for a, b, attrs in EDGES:
        if a in names and b in names:
            out.append(f'{a} -> {b} [{attrs}];')
    out.append('}')
    dot = "\n".join(out)
    open(fname.replace(".png", ".dot"), "w", encoding="utf-8").write(dot)
    subprocess.run(["dot", "-Tpng", f"-Gdpi={dpi}", "-o", fname], input=dot.encode(), check=True)

allnames = [n for m in PKG.values() for n in m]
render("classes-visao-geral.png", [], allnames, rankdir="LR", clusters=True)
render("classes-factory-observer.png",
       ["NotificationService", "NotificationSender", *S, "DeliveryListener", "ConsoleAuditListener", "MetricsListener"],
       ["NotificationChannel", "DeliveryResult"], rankdir="LR")
render("classes-adapter.png",
       ["NotificationChannel", "EmailChannel", "SmsChannel", "PushChannel", "SmtpClient", "SmsGatewayClient", "PushProviderClient"],
       ["DeliveryException"], rankdir="LR")
render("classes-dominio.png",
       ["Notification", "Recipient", "DeliveryResult", "ChannelType", "DeliveryStatus", "DeliveryException"], [], rankdir="LR")
print("ok")
