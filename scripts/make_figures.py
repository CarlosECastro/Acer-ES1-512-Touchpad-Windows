"""Genera las figuras 1-3 del reporte. Solo diagramas; no contiene datos medidos."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.family"] = "DejaVu Sans"
INK, GRAY, RED, GREEN, BLUE, AMBER = "#222", "#8a8a8a", "#b3261e", "#1e7b3a", "#1f5fa8", "#b36b00"
LIGHT = {"red": "#fbe9e7", "green": "#e6f4ea", "blue": "#e8f0fb", "amber": "#fff4e0", "gray": "#f1f1f1"}

def box(ax, x, y, w, h, text, fc="gray", ec=INK, fs=9, bold=False, lw=1.2, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=LIGHT.get(fc, fc), ec=ec, lw=lw, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color=INK, linespacing=1.35)

def arrow(ax, x0, y0, x1, y1, color=INK, ls="-", lw=1.4):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=12,
                                 color=color, lw=lw, ls=ls))

# ---------------- Figura 1: pila de software/hardware ----------------
fig, ax = plt.subplots(figsize=(11, 6.6))
ax.set_xlim(0, 11); ax.set_ylim(0, 6.6); ax.axis("off")
cols = [(0.2, "Linux (Ubuntu) — observado", GREEN), (3.95, "Windows 11 IoT — antes", RED), (7.7, "Windows 11 IoT — después", BLUE)]
for x, title, c in cols:
    ax.text(x + 1.55, 6.3, title, ha="center", fontsize=10.5, fontweight="bold", color=c)
w, h = 3.1, 0.72
rows = [5.2, 4.2, 3.2, 2.2, 1.2]
# Linux
lin = ["Entrada: ELAN0501:00 04F3:300B\nTouchpad (input8)",
       "Dispositivo: i2c-ELAN0501:00\n(HID 0018:04F3:300B)",
       "Controlador: 80860F41:00\n(bus i2c-0)",
       "SoC Intel Celeron N2940\n(Bay Trail-M)",
       "Hardware: touchpad ELAN0501"]
# Windows antes / después
win_names = ["Entrada de usuario\n(puntero, gestos)", "HIDI2C.sys + HIDClass\n(drivers de Windows)",
             "Controlador I2C: ACPI\\80860F41\\1\n(requiere driver de función)", "Dispositivo ACPI\\ELAN0501\n(lo enumera ACPI)",
             "Hardware: touchpad ELAN0501"]
win_after_ctl = "Controlador I2C: ACPI\\80860F41\\1\n(con driver Intel Serial IO instalado)"
for i, (y, t) in enumerate(zip(rows, lin)):
    box(ax, 0.2, y, w, h, t, fc="green", ec=GREEN, fs=7.8)
    if i < 4: arrow(ax, 0.2 + w / 2, y, 0.2 + w / 2, rows[i + 1] + h, GREEN)
for k, (x0, state) in enumerate([(3.95, "before"), (7.7, "after")]):
    for i, (y, t) in enumerate(zip(rows, win_names)):
        if state == "before":
            bad = i in (0, 1, 3)       # cadena inactiva por encima del controlador I2C
            ctl = i == 2
            fc, ec, ls = ("red", RED, "-") if ctl else (("gray", GRAY, "--") if bad else ("gray", INK, "-"))
        else:
            fc, ec, ls = ("blue", BLUE, "-") if i != 4 else ("gray", INK, "-")
        if state == "after" and i == 2: t = win_after_ctl
        box(ax, x0, y, w, h, t, fc=fc, ec=ec, fs=7.8, ls=ls, bold=(i == 2))
        if i < 4: arrow(ax, x0 + w / 2, y, x0 + w / 2, rows[i + 1] + h,
                        color=(GRAY if state == "before" and i != 4 else INK),
                        ls=("--" if state == "before" and i != 4 else "-"))
ax.text(3.95 + w / 2, 0.55, "Service vacío: el bus I2C no funciona,\nACPI\\ELAN0501 nunca aparece (Fig. 7)",
        ha="center", fontsize=8.6, color=RED)
ax.text(7.7 + w / 2, 0.55, "Driver I2C instalado por INF → HIDI2C se enlaza\n(resultado reportado por el usuario)",
        ha="center", fontsize=8.6, color=BLUE)
ax.text(0.2 + w / 2, 0.55, "Funciona sin configuración\n(Fig. 6)", ha="center", fontsize=8.6, color=GREEN)
ax.text(5.5, 0.05, "Línea discontinua gris = capa inactiva porque falta el controlador I2C. Los GPIO (INT33FC) llevan la interrupción del touchpad.",
        ha="center", fontsize=7.8, color="#555")
fig.savefig("figures/fig1_pila_i2c_hid.png", dpi=200, bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------- Figura 2: hipótesis y resultado ----------------
fig, ax = plt.subplots(figsize=(11, 5.4))
ax.set_xlim(0, 11); ax.set_ylim(0, 5.4); ax.axis("off")
ax.text(5.5, 5.15, "Hipótesis evaluadas durante el diagnóstico", ha="center", fontsize=11.5, fontweight="bold")
hyp = [
 ("H1", "Faltan los drivers GPIO\n(3 'Dispositivo desconocido', INT33FC)", "Instalados desde Microsoft\nUpdate Catalog; touchpad sigue sin funcionar", "No suficiente", "amber", AMBER),
 ("H2", "Usar ruta heredada PS/2\n(Agregar hardware heredado)", "El asistente no ofrece la clase\n'Mouse'; no hay entrada PS/2 de mouse", "Descartada", "gray", GRAY),
 ("H3", "Cambiar a modo Basic en BIOS\n(Touchpad: Basic/Advanced)", "BIOS V1.06 no muestra esa opción\n(actualizar a V1.15: no probado)", "No disponible", "gray", GRAY),
 ("H4", "Falta el driver de función del\ncontrolador I2C ACPI\\80860F41", "Service vacío (Fig. 7); instalar el INF\nI2C a mano → touchpad funciona (reportado)", "Consistente", "green", GREEN),
]
ys = [3.9, 2.75, 1.6, 0.45]
for (tag, q, ev, res, fc, ec), y in zip(hyp, ys):
    box(ax, 0.2, y, 0.8, 0.8, tag, fc=fc, ec=ec, fs=11, bold=True)
    box(ax, 1.15, y, 3.6, 0.8, q, fc="gray", fs=8.8)
    arrow(ax, 4.75, y + 0.4, 5.05, y + 0.4)
    box(ax, 5.05, y, 4.0, 0.8, ev, fc="gray", fs=8.8)
    arrow(ax, 9.05, y + 0.4, 9.35, y + 0.4)
    box(ax, 9.35, y, 1.5, 0.8, res, fc=fc, ec=ec, fs=9, bold=True)
fig.savefig("figures/fig2_hipotesis.png", dpi=200, bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------- Figura 3: árbol de decisión para el lector ----------------
fig, ax = plt.subplots(figsize=(11, 6.2))
ax.set_xlim(0, 11); ax.set_ylim(0, 6.2); ax.axis("off")
ax.text(5.5, 5.95, "¿Te aplica este caso? Árbol de decisión", ha="center", fontsize=11.5, fontweight="bold")
box(ax, 3.2, 4.85, 4.6, 0.75, "1. En Linux: ¿aparece 'ELAN0501' con 'i2c-' en\n/proc/bus/input/devices?", fc="blue", ec=BLUE, fs=9)
box(ax, 0.15, 3.35, 3.2, 0.9, "No: otro touchpad o bus.\nEste reporte probablemente\nno aplica", fc="gray", fs=8.8)
box(ax, 3.9, 3.35, 3.2, 0.9, "2. En Windows (PowerShell admin):\n¿ACPI\\80860F41 con Service vacío?", fc="blue", ec=BLUE, fs=9)
box(ax, 7.65, 3.35, 3.2, 0.9, "No: otro controlador I2C.\nBuscar su driver (ID distinto)\nantes de usar este método", fc="gray", fs=8.8)
box(ax, 3.2, 1.75, 4.6, 0.9, "3. Instalar GPIO INT33FC (si hay 'Dispositivo\ndesconocido') y driver I2C de Intel Serial IO\npor INF, sin ejecutar Setup.exe", fc="green", ec=GREEN, fs=8.8)
box(ax, 3.2, 0.35, 4.6, 0.8, "4. Reiniciar y comprobar un dispositivo\nI2C HID en 'Dispositivos de interfaz humana'", fc="green", ec=GREEN, fs=8.8)
arrow(ax, 4.4, 4.85, 1.75, 4.25, GRAY); ax.text(2.9, 4.6, "no", fontsize=8.5, color="#555")
arrow(ax, 5.5, 4.85, 5.5, 4.25); ax.text(5.6, 4.5, "sí", fontsize=8.5, color="#555")
arrow(ax, 7.1, 3.8, 7.65, 3.8, GRAY); ax.text(7.25, 3.95, "no", fontsize=8.5, color="#555")
arrow(ax, 5.5, 3.35, 5.5, 2.65); ax.text(5.6, 2.95, "sí", fontsize=8.5, color="#555")
arrow(ax, 5.5, 1.75, 5.5, 1.15)
fig.savefig("figures/fig3_arbol_decision.png", dpi=200, bbox_inches="tight", facecolor="white")
plt.close(fig)
print("ok")
