"""Gera o diagrama de sequência (fluxo de envio de uma notificação por e-mail) com matplotlib."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch

plt.rcParams["font.family"] = "DejaVu Sans"

parts = [
    ("cliente\n(Main)", 0.0),
    (":NotificationService", 3.0),
    (":EmailNotification\nSender", 6.4),
    (":EmailChannel", 9.8),
    (":SmtpClient", 12.9),
    (":DeliveryListener", 16.0),
]
X = {i: p[1] for i, p in enumerate(parts)}
STEP = 0.62
LBL = dict(boxstyle="square,pad=0.15", fc="white", ec="none")

fig, ax = plt.subplots(figsize=(16, 10.5))
ax.axis("off")
y = [-0.8]


def nxt(n=1.0):
    y[0] -= STEP * n
    return y[0]


def msg(a, b, text, ret=False, num=None, dashed=None):
    yy = nxt()
    xa, xb = X[a], X[b]
    d = 1 if xb > xa else -1
    dash = ret if dashed is None else dashed
    ax.annotate("", xy=(xb - 0.07 * d, yy), xytext=(xa + 0.07 * d, yy),
                arrowprops=dict(arrowstyle="->", lw=1.3, ls="--" if dash else "-", color="#222222"), zorder=4)
    label = f"{num}: {text}" if num else text
    ax.text((xa + xb) / 2, yy + 0.1, label, ha="center", va="bottom", fontsize=8.6,
            style="italic" if ret else "normal", bbox=LBL, zorder=6)
    return yy


def selfmsg(a, text, num=None):
    yy = nxt()
    x = X[a]
    ax.plot([x + 0.07, x + 0.9, x + 0.9], [yy + 0.2, yy + 0.2, yy - 0.2], color="#222222", lw=1.3, zorder=4)
    ax.annotate("", xy=(x + 0.07, yy - 0.2), xytext=(x + 0.9, yy - 0.2),
                arrowprops=dict(arrowstyle="->", lw=1.3, color="#222222"), zorder=4)
    label = f"{num}: {text}" if num else text
    ax.text(x + 1.0, yy, label, ha="left", va="center", fontsize=8.6, bbox=LBL, zorder=6)
    nxt(0.45)


def activation(a, y0, y1):
    ax.add_patch(Rectangle((X[a] - 0.07, y1), 0.14, y0 - y1, fc="#FFF3C4", ec="#333333", lw=0.9, zorder=3))


def tag(x, ytop, text, w):
    ax.add_patch(Rectangle((x, ytop - 0.5), w, 0.5, fc="#EEEEEE", ec="#444444", lw=1.2, zorder=5))
    ax.text(x + w / 2, ytop - 0.25, text, fontsize=8.6, fontweight="bold", ha="center", va="center", zorder=6)


y_dispatch = msg(0, 1, "dispatch(notification)", num=1)
selfmsg(1, "senders.get(channelType)", num=2)
y_send = msg(1, 2, "send(notification)", num=3)
selfmsg(2, "createChannel()  «Factory Method»", num=4)
msg(2, 3, "«create»  new EmailChannel(new SmtpClient())", dashed=True, num=5)
y_deliver = msg(2, 3, "deliver(notification)", num=6)
y_mail = msg(3, 4, "sendMail(to, subject, body)", num=7)
y_code = msg(4, 3, "código SMTP (250 ou 550)", ret=True)

# ---- fragmento alt ----
nxt(0.6)
alt_top = y[0]
tag(-1.0, alt_top, "alt", 0.9)
ax.text(0.1, alt_top - 0.25, "[código = 250]", fontsize=8.6, fontweight="bold", va="center", zorder=6, bbox=LBL)
nxt(0.9)
msg(3, 2, "retorno normal", ret=True)
nxt(0.5)
y_mid = y[0]
ax.plot([-1.0, 17.6], [y_mid, y_mid], color="#444444", lw=1.1, ls=(0, (6, 3)), zorder=2)
ax.text(0.1, y_mid - 0.35, "[código ≠ 250]", fontsize=8.6, fontweight="bold", va="center", zorder=6, bbox=LBL)
nxt(0.5)
y_fail = msg(3, 2, "lança DeliveryException(\"... código 550\")", ret=True)
y_alt_end = nxt(0.7)
ax.add_patch(Rectangle((-1.0, y_alt_end), 18.6, alt_top - y_alt_end, fc="none", ec="#444444", lw=1.2, zorder=2))

nxt(0.2)
selfmsg(2, "DeliveryResult.success(...)  ou  .failure(...)", num=8)
y_ret = msg(2, 1, "DeliveryResult", ret=True, num=9)

# ---- fragmento loop ----
nxt(0.6)
loop_top = y[0]
tag(X[1] + 0.3, loop_top, "loop", 0.9)
ax.text(X[1] + 1.35, loop_top - 0.25, "[para cada ouvinte inscrito]", fontsize=8.6, fontweight="bold",
        va="center", zorder=6, bbox=LBL)
nxt(0.9)
msg(1, 5, "onDelivery(result)", num=10)
loop_bot = nxt(0.7)
ax.add_patch(Rectangle((X[1] + 0.3, loop_bot), X[5] + 1.5 - (X[1] + 0.3), loop_top - loop_bot,
                       fc="none", ec="#444444", lw=1.2, zorder=2))

y_end = msg(1, 0, "DeliveryResult", ret=True, num=11)
y_floor = nxt(0.8)

activation(1, y_dispatch, y_end)
activation(2, y_send, y_ret)
activation(3, y_deliver, y_fail - 0.2)
activation(4, y_mail, y_code)

for i, (name, x) in enumerate(parts):
    ax.add_patch(FancyBboxPatch((x - 1.25, 0.1), 2.5, 0.85, boxstyle="round,pad=0.02",
                                fc="#E3F2FD", ec="#1565C0", lw=1.4, zorder=5))
    ax.text(x, 0.52, name, ha="center", va="center", fontsize=9.2, fontweight="bold", zorder=6)
    ax.plot([x, x], [0.1, y_floor], ls="--", color="#777777", lw=1, zorder=1)

ax.text(8.0, 1.25, "Diagrama de Sequência: envio de uma notificação por e-mail",
        ha="center", va="bottom", fontsize=13, fontweight="bold")
ax.set_xlim(-1.6, 18.0)
ax.set_ylim(y_floor - 0.3, 2.0)
plt.savefig("diagrama-sequencia.png", dpi=170, bbox_inches="tight", facecolor="white")
