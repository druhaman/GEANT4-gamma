#!/usr/bin/env python3
"""Two monoenergetic NaI energy-deposit spectra; no imposed detector smearing."""
import argparse
import html
import json
import math
from pathlib import Path
from datetime import datetime, timezone

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ENERGIES = (661, 1461)
MASS_KEV = 510.99895
GEOMETRIC_ACCEPTANCE = (1 - 11 / math.sqrt(11**2 + 20**2)) / 2


def load_events(folder, prefix, energy):
    files = sorted(folder.glob(f"{prefix}_{energy}_nt_events*.csv"))
    if not files:
        raise ValueError(f"Нет CSV для {energy} кэВ: {folder}/{prefix}_{energy}_nt_events*.csv")
    chunks = []
    expected_columns = ["Egamma_keV", "Edep_keV", "Eal_keV", "ux", "uy", "uz"]
    for file in files:
        with file.open(encoding="utf-8") as stream:
            columns = [line.split()[2] for line in stream if line.startswith("#column")]
        if columns != expected_columns:
            raise ValueError(f"Неверная структура CSV: {file}")
        array = np.loadtxt(file, comments="#", delimiter=",", ndmin=2)
        if array.size:
            chunks.append(array)
    if not chunks:
        raise ValueError(f"Пустые данные при {energy} кэВ")
    data = np.vstack(chunks)
    if not np.isfinite(data).all():
        raise ValueError(f"NaN/inf в данных при {energy} кэВ")
    if not np.allclose(data[:, 0], energy, atol=1e-4, rtol=0):
        raise ValueError(f"Неверная первичная энергия в наборе {energy}")
    if (data[:, 1:3] < 0).any() or (data[:, 1:3].sum(axis=1) > energy + .01).any():
        raise ValueError(f"Нарушен энергетический баланс NaI + Al при {energy} кэВ")
    if not np.allclose(np.linalg.norm(data[:, 3:6], axis=1), 1, atol=2e-6):
        raise ValueError("Направления первичных частиц не нормированы")
    mean_direction = data[:, 3:6].mean(axis=0)
    if len(data) >= 100 and (np.abs(mean_direction) > 6/math.sqrt(3*len(data))).any():
        raise ValueError("Направления не согласуются с изотропным источником: средний вектор > 6 sigma")
    return data, [file.name for file in files]


def efficiency(count, total):
    probability = count/total
    return f"{100*probability:.3f} ± {100*math.sqrt(probability*(1-probability)/total):.3f}"


def table_png(headers, rows, destination):
    widths = [max(len(str(row[j])) for row in [headers]+rows)+3 for j in range(len(headers))]
    fig, ax = plt.subplots(figsize=(sum(widths)*.10, 1.65))
    ax.axis("off")
    table = ax.table(cellText=rows, colLabels=headers, cellLoc="center", loc="center",
                     colWidths=np.array(widths)/sum(widths))
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.8)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor("#b8c4d0")
        if row == 0:
            cell.set_facecolor("#e5edf5")
            cell.set_text_props(weight="bold")
    fig.savefig(destination, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("build-local/out"))
    parser.add_argument("--res", type=Path, default=Path("results"))
    parser.add_argument("--prefix", default="spectra")
    parser.add_argument("--expected", type=int)
    parser.add_argument("--bin-width", type=float, default=2.0, help="Histogram bin width in keV")
    args = parser.parse_args()
    if not math.isfinite(args.bin_width) or args.bin_width <= 0:
        parser.error("--bin-width должен быть конечным положительным числом")
    args.res.mkdir(parents=True, exist_ok=True)
    records, datasets = [], {}
    for energy in ENERGIES:
        data, names = load_events(args.data, args.prefix, energy)
        if args.expected is not None and len(data) != args.expected:
            raise ValueError(f"{energy} кэВ: ожидалось {args.expected} событий, прочитано {len(data)}")
        deposit = data[:, 1]
        detected = deposit > 0
        full = np.abs(deposit-energy) <= 1.0
        edge = energy*(1-1/(1+2*energy/MASS_KEV))
        records.append(dict(energy_keV=energy, events=len(data), detected=int(detected.sum()),
                            zero=int((~detected).sum()), full_energy_window=int(full.sum()),
                            efficiency=float(detected.mean()), photopeak_efficiency=float(full.mean()),
                            peak_to_total=float(full.sum()/detected.sum()) if detected.any() else 0.,
                            mean_deposit_keV=float(deposit.mean()),
                            compton_edge_keV=edge, backscatter_energy_keV=energy-edge,
                            mean_direction=data[:, 3:6].mean(axis=0).tolist(), files=names))
        datasets[energy] = deposit

    for conditional, filename in [(False, "spectra_all.png"), (True, "spectra_detected.png")]:
        fig, axes = plt.subplots(1, 2, figsize=(13, 4.7))
        for ax, record in zip(axes, records):
            energy = record["energy_keV"]
            data = datasets[energy]
            if conditional:
                data = data[data > 0]
            if len(data) == 0:
                raise ValueError(f"Нет зарегистрированных событий при {energy} кэВ")
            bins = np.arange(0, energy + 2*args.bin_width, args.bin_width)
            counts, edges = np.histogram(data, bins=bins)
            ax.stairs(counts/len(data), edges, label="Geant4, NaI", color="#245b9d")
            ax.axvline(energy, color="#b83434", ls="--", label=f"Полная энергия {energy} кэВ")
            ax.axvline(record["compton_edge_keV"], color="#26754a", ls=":",
                       label=f"Комптоновский край {record['compton_edge_keV']:.1f} кэВ")
            ax.set(xlabel="Энерговыделение в NaI, кэВ", ylabel="Доля событий в бине",
                   title=f"{energy} кэВ; N={len(data):,}", xlim=(0, energy+10), yscale="log")
            ax.grid(alpha=.25)
            ax.legend(fontsize=8, loc="lower left")
        fig.suptitle("Только события с Edep > 0" if conditional else "Все первичные гамма-кванты, включая Edep = 0")
        fig.tight_layout()
        fig.savefig(args.res/filename, dpi=160)
        plt.close(fig)

    headers = ["Eγ, кэВ", "N", "Edep > 0", "Edep = 0", "Пик ±1 кэВ", "ε, %", "ε пика, %"]
    rows = [[str(r["energy_keV"]),str(r["events"]),str(r["detected"]),str(r["zero"]),
             str(r["full_energy_window"]),efficiency(r["detected"],r["events"]),
             efficiency(r["full_energy_window"],r["events"])] for r in records]
    table_png(headers, rows, args.res/"summary_table.png")
    description = (
        "Точечный изотропный источник (4π), по одному γ-кванту на событие. "
        "Al: 3 × 3 см², толщина 1 мм; NaI: диаметр 4 см, длина 6 см. "
        "Расстояния 5 мм отсчитываются от поверхностей Al. "
        "Источник z = −5,5 мм, Al: −0,5…+0,5 мм; NaI: +5,5…+65,5 мм. "
        "Между источником и передней гранью NaI — 11 мм. Мир заполнен воздухом."
    )
    method = (
        f"Сигнал — сумма энерговыделения всех частиц события в NaI, в кэВ. "
        f"Ширина бина {args.bin_width:g} кэВ. События с нулевым сигналом сохраняются. "
        "ε = N(Edep > 0)/N; ε пика = N(|Edep − Eγ| ≤ 1 кэВ)/N. "
        "Ошибки — биномиальные оценки 1σ; знаменатель включает все изотропно испущенные кванты. "
        "Интервал пика — численный критерий, а не заданное разрешение прибора. "
        "NaI без оптического транспорта, фотодетектора, электроники и искусственного размытия. "
        "Используется G4EmLivermorePhysics с флуоресценцией и Оже-электронами; production cut 0,01 мм. "
        "Cs-137 и K-40 здесь обозначают энергии линий: распады и вероятности ветвления не моделируются."
    )
    interpretation = (
        "Пик полной энергии соответствует событиям, где почти вся энергия γ-кванта осталась в NaI; "
        "комптоновский континуум — частичному энерговыделению. "
        "Вертикальные линии края рассчитаны для одиночного комптоновского рассеяния на свободном "
        "покоящемся электроне; многократные взаимодействия могут давать события выше этого края. "
        "При 1461 кэВ возможно рождение пар; 950 и 439 кэВ — приблизительные позиции "
        "одинарного и двойного escape-пиков, но наличие выраженных пиков по одной теории не утверждается. "
        "Нулевой сигнал не означает только промах: возможны пролёт без взаимодействия и потери вне NaI. "
        "Узкая полноэнергетическая линия в идеальной модели не измеряет экспериментальное FWHM. "
        "Сравнение с вариантом без Al не проводилось, поэтому количественный эффект фильтра не определён."
    )
    landmarks = [f"{r['energy_keV']} кэВ: комптоновский край {r['compton_edge_keV']:.2f} кэВ; "
                 f"энергия фотона после обратного рассеяния {r['backscatter_energy_keV']:.2f} кэВ."
                 for r in records]
    geometry_note = (
        f"Геометрическая доля прямых направлений на переднюю грань без ослабления "
        f"Ω/(4π) = (1 − d/√(d² + R²))/2 ≈ {100*GEOMETRIC_ACCEPTANCE:.3f}% "
        "при d = 11 мм и R = 20 мм. Это проверка масштаба геометрического фактора, "
        "а не предсказание эффективности с учётом взаимодействий."
    )
    runtime = args.data/"run_info.txt"
    runtime_text = runtime.read_text(encoding="utf-8") if runtime.is_file() else "Нет run_info.txt"
    metadata = dict(created_utc=datetime.now(timezone.utc).isoformat(), data=str(args.data.resolve()),
                    prefix=args.prefix, bin_width_keV=args.bin_width, peak_half_width_keV=1.0,
                    geometric_acceptance=GEOMETRIC_ACCEPTANCE, runtime=runtime_text, spectra=records)
    (args.res/"summary.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    title = "Гамма-спектрометрия: NaI и алюминиевая пластинка"
    md = [f"# {title}", "", "## Модель", "", description, "", "## Метод", "", method,
          "", "## Результаты", "", "| " + " | ".join(headers) + " |",
          "|" + "---|"*len(headers)]
    md.extend("| " + " | ".join(row) + " |" for row in rows)
    md.extend(["", "![Все события](spectra_all.png)", "", "![Ненулевой сигнал](spectra_detected.png)",
               "", "## Интерпретация", "", interpretation, "", geometry_note, ""] + landmarks +
              ["", "## Окружение", "", "```text", runtime_text.rstrip(), "```", ""])
    (args.res/"RESULTS.md").write_text("\n".join(md),encoding="utf-8")
    def paragraph(text):
        return "<p>"+html.escape(text)+"</p>"
    table = "<table><thead><tr>"+"".join("<th>"+html.escape(h)+"</th>" for h in headers)+"</tr></thead><tbody>"
    table += "".join("<tr>"+"".join("<td>"+html.escape(c)+"</td>" for c in row)+"</tr>" for row in rows)
    table += "</tbody></table>"
    document = """<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Гамма-спектрометрия</title><style>
body{font:16px/1.55 Arial,sans-serif;color:#172536;max-width:1200px;margin:32px auto;padding:0 20px}h1{font-size:27px}h2{margin-top:28px}table{border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{border:1px solid #bdc9d5;padding:9px 12px;text-align:center;white-space:nowrap}th{background:#e5edf5}.table-wrap{overflow-x:auto}img{max-width:100%;height:auto}pre{white-space:pre-wrap;background:#f4f6f8;padding:14px}@media print{body{margin:0;font-size:11px}td,th{padding:5px}img,tr{break-inside:avoid}}
</style><body>"""
    document += "<h1>"+html.escape(title)+"</h1><h2>Модель</h2>"+paragraph(description)
    document += "<h2>Метод</h2>"+paragraph(method)+"<h2>Результаты</h2><div class='table-wrap'>"+table+"</div>"
    document += '<img src="spectra_all.png" alt="Все события"><img src="spectra_detected.png" alt="Ненулевой сигнал">'
    document += "<h2>Интерпретация</h2>"+paragraph(interpretation)+paragraph(geometry_note)
    document += "".join(paragraph(line) for line in landmarks)
    document += "<h2>Окружение</h2><pre>"+html.escape(runtime_text)+"</pre></body></html>"
    (args.res/"RESULTS.html").write_text(document,encoding="utf-8")
    print(f"Готово: {args.res/'RESULTS.html'}; таблица: {args.res/'summary_table.png'}")


if __name__ == "__main__":
    main()
