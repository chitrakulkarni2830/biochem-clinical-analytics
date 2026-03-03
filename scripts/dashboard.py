"""
Bio-Digital Diagnostics Dashboard
Tkinter-based GUI for the Biochemical Analysis Pipeline.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import subprocess
import sys
import os
import json
import pandas as pd
from PIL import Image, ImageTk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.backends.backend_tkagg as tkagg
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "../data")
OUTCOMES_DIR = os.path.join(BASE_DIR, "../outcomes")
PLOTS_DIR = os.path.join(OUTCOMES_DIR, "plots")
REPORT_PATH = os.path.join(OUTCOMES_DIR, "clinical_risk_report.csv")
META_PATH = os.path.join(DATA_DIR, "biomarker_metadata.json")

# ── Colour Palette ─────────────────────────────────────────────────────────────
BG_DARK   = "#0f1117"
BG_PANEL  = "#1a1d27"
BG_CARD   = "#242736"
ACCENT    = "#00d4aa"
ACCENT2   = "#7b68ee"
RED_RISK  = "#ff6b6b"
YELLOW    = "#ffd93d"
TEXT_MAIN = "#e8eaf0"
TEXT_MUTED= "#8a8fa8"
FONT_HEAD = ("Inter", 18, "bold")
FONT_SUB  = ("Inter", 11, "bold")
FONT_BODY = ("Inter", 10)
FONT_MONO = ("Courier", 9)

# ── Risk colour helper ─────────────────────────────────────────────────────────
def risk_colour(level: str) -> str:
    l = level.lower()
    if "low" in l or "stable" in l:  return "#00d4aa"
    if "elevated" in l:               return YELLOW
    return RED_RISK


class BioDigitalDashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bio-Digital Diagnostics | Biochemical Analysis Dashboard")
        self.geometry("1280x820")
        self.configure(bg=BG_DARK)
        self.resizable(True, True)
        self._build_header()
        self._build_tabs()
        self._load_all()

    # ── Header ─────────────────────────────────────────────────────────────────
    def _build_header(self):
        hdr = tk.Frame(self, bg=BG_PANEL, pady=12)
        hdr.pack(fill="x")

        tk.Label(hdr, text="🔬", font=("Arial", 22), bg=BG_PANEL,
                 fg=ACCENT).pack(side="left", padx=(18, 6))
        tk.Label(hdr, text="Bio-Digital Diagnostics", font=FONT_HEAD,
                 bg=BG_PANEL, fg=TEXT_MAIN).pack(side="left")
        tk.Label(hdr, text="  |  Mapping Molecular Signatures to Clinical Outcomes",
                 font=("Inter", 11), bg=BG_PANEL, fg=TEXT_MUTED).pack(side="left")

        self._status_var = tk.StringVar(value="Ready")
        tk.Label(hdr, textvariable=self._status_var, font=FONT_BODY,
                 bg=BG_PANEL, fg=ACCENT).pack(side="right", padx=18)

        run_btn = tk.Button(hdr, text="▶  Run Full Pipeline", font=FONT_SUB,
                             bg=ACCENT, fg=BG_DARK, activebackground="#00b89a",
                             relief="flat", padx=14, pady=5, cursor="hand2",
                             command=self._run_pipeline)
        run_btn.pack(side="right", padx=(0, 10))

    # ── Tabs ───────────────────────────────────────────────────────────────────
    def _build_tabs(self):
        style = ttk.Style(self)
        style.theme_use("default")
        style.configure("Custom.TNotebook",
                        background=BG_DARK, borderwidth=0, tabmargins=0)
        style.configure("Custom.TNotebook.Tab",
                        background=BG_PANEL, foreground=TEXT_MUTED,
                        font=("Inter", 10, "bold"), padding=[18, 8],
                        borderwidth=0)
        style.map("Custom.TNotebook.Tab",
                  background=[("selected", BG_CARD)],
                  foreground=[("selected", ACCENT)])

        self._nb = ttk.Notebook(self, style="Custom.TNotebook")
        self._nb.pack(fill="both", expand=True, padx=0, pady=0)

        self._tab_report   = tk.Frame(self._nb, bg=BG_DARK)
        self._tab_plots    = tk.Frame(self._nb, bg=BG_DARK)
        self._tab_meta     = tk.Frame(self._nb, bg=BG_DARK)
        self._tab_pipeline = tk.Frame(self._nb, bg=BG_DARK)

        self._nb.add(self._tab_report,   text="  📋 Patient Risk Report  ")
        self._nb.add(self._tab_plots,    text="  📊 Analytical Plots  ")
        self._nb.add(self._tab_meta,     text="  🧪 Molecular Metadata  ")
        self._nb.add(self._tab_pipeline, text="  ⚙️  Pipeline Console  ")

        self._build_tab_report()
        self._build_tab_plots()
        self._build_tab_meta()
        self._build_tab_pipeline()

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 1 – Patient Risk Report
    # ══════════════════════════════════════════════════════════════════════════
    def _build_tab_report(self):
        parent = self._tab_report

        # ── Top stat cards row ─────────────────────────────────────────────
        self._cards_frame = tk.Frame(parent, bg=BG_DARK)
        self._cards_frame.pack(fill="x", padx=18, pady=(16, 4))

        self._stat_total  = self._stat_card(self._cards_frame, "Total Patients", "—", ACCENT)
        self._stat_high   = self._stat_card(self._cards_frame, "High Risk",      "—", RED_RISK)
        self._stat_elev   = self._stat_card(self._cards_frame, "Elevated",        "—", YELLOW)
        self._stat_stable = self._stat_card(self._cards_frame, "Stable / Low",   "—", "#00d4aa")
        self._stat_avg    = self._stat_card(self._cards_frame, "Avg Risk Score", "—", ACCENT2)

        # ── Search bar ────────────────────────────────────────────────────────
        search_row = tk.Frame(parent, bg=BG_DARK)
        search_row.pack(fill="x", padx=18, pady=(4, 6))
        tk.Label(search_row, text="Search Patient ID:", font=FONT_BODY,
                 bg=BG_DARK, fg=TEXT_MUTED).pack(side="left")
        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", lambda *a: self._filter_table())
        search_entry = tk.Entry(search_row, textvariable=self._search_var,
                                 font=FONT_BODY, bg=BG_CARD, fg=TEXT_MAIN,
                                 insertbackground=ACCENT, relief="flat",
                                 width=20)
        search_entry.pack(side="left", padx=8, ipady=4)

        # Sort-by dropdown
        tk.Label(search_row, text="Sort by:", font=FONT_BODY,
                 bg=BG_DARK, fg=TEXT_MUTED).pack(side="left", padx=(18, 4))
        self._sort_var = tk.StringVar(value="risk_score ↓")
        sort_cb = ttk.Combobox(search_row, textvariable=self._sort_var, width=20,
                                 values=["risk_score ↓", "risk_score ↑",
                                         "patient_id ↑", "serum_creatinine ↓"],
                                 state="readonly")
        sort_cb.pack(side="left")
        sort_cb.bind("<<ComboboxSelected>>", lambda e: self._filter_table())

        # ── Treeview Table ────────────────────────────────────────────────────
        cols = ("patient_id", "risk_score", "risk_level",
                "icd_code", "serum_creatinine", "hemoglobin")
        col_labels = {
            "patient_id": "Patient ID",
            "risk_score": "Risk Score",
            "risk_level": "Risk Level",
            "icd_code":   "ICD-10",
            "serum_creatinine": "Creatinine (mg/dL)",
            "hemoglobin": "Hemoglobin (g/dL)"
        }

        frame_tree = tk.Frame(parent, bg=BG_PANEL)
        frame_tree.pack(fill="both", expand=True, padx=18, pady=(0, 16))

        style = ttk.Style()
        style.configure("Bio.Treeview",
                        background=BG_CARD, foreground=TEXT_MAIN,
                        fieldbackground=BG_CARD, rowheight=28,
                        font=FONT_BODY, borderwidth=0)
        style.configure("Bio.Treeview.Heading",
                        background=BG_PANEL, foreground=ACCENT,
                        font=("Inter", 10, "bold"), relief="flat")
        style.map("Bio.Treeview",
                  background=[("selected", ACCENT2)],
                  foreground=[("selected", TEXT_MAIN)])

        self._tree = ttk.Treeview(frame_tree, columns=cols,
                                   show="headings", style="Bio.Treeview")
        for c in cols:
            self._tree.heading(c, text=col_labels[c],
                               command=lambda col=c: self._sort_by(col))
            self._tree.column(c, width=140 if c == "risk_level" else 110,
                              anchor="center")

        sb_v = ttk.Scrollbar(frame_tree, orient="vertical",
                              command=self._tree.yview)
        self._tree.configure(yscrollcommand=sb_v.set)
        self._tree.pack(side="left", fill="both", expand=True)
        sb_v.pack(side="right", fill="y")

        self._tree.tag_configure("high",   foreground=RED_RISK)
        self._tree.tag_configure("elev",   foreground=YELLOW)
        self._tree.tag_configure("stable", foreground=ACCENT)
        self._tree.tag_configure("alt",    background="#1e2133")

        self._report_df = None

    def _stat_card(self, parent, label, value, colour):
        card = tk.Frame(parent, bg=BG_CARD, padx=22, pady=12)
        card.pack(side="left", expand=True, fill="x", padx=6)
        val_var = tk.StringVar(value=value)
        tk.Label(card, text=label, font=("Inter", 9), bg=BG_CARD,
                 fg=TEXT_MUTED).pack(anchor="w")
        tk.Label(card, textvariable=val_var, font=("Inter", 22, "bold"),
                 bg=BG_CARD, fg=colour).pack(anchor="w")
        return val_var

    def _load_report(self):
        if not os.path.exists(REPORT_PATH):
            return
        self._report_df = pd.read_csv(REPORT_PATH)
        self._filter_table()
        self._update_stat_cards()

    def _update_stat_cards(self):
        df = self._report_df
        if df is None: return
        self._stat_total.set(str(len(df)))
        high   = df[df["risk_level"].str.contains("High", case=False)]
        elev   = df[df["risk_level"].str.contains("Elevated", case=False)]
        stable = df[df["risk_level"].str.contains("Stable", case=False)]
        self._stat_high.set(str(len(high)))
        self._stat_elev.set(str(len(elev)))
        self._stat_stable.set(str(len(stable)))
        self._stat_avg.set(f"{df['risk_score'].mean():.1f}")

    def _filter_table(self):
        if self._report_df is None: return
        df = self._report_df.copy()
        q = self._search_var.get().strip().lower()
        if q:
            df = df[df["patient_id"].astype(str).str.lower().str.contains(q)]

        sort_choice = self._sort_var.get()
        if "risk_score ↓" in sort_choice:
            df = df.sort_values("risk_score", ascending=False)
        elif "risk_score ↑" in sort_choice:
            df = df.sort_values("risk_score", ascending=True)
        elif "patient_id" in sort_choice:
            df = df.sort_values("patient_id", ascending=True)
        elif "creatinine" in sort_choice:
            df = df.sort_values("serum_creatinine", ascending=False)

        for item in self._tree.get_children():
            self._tree.delete(item)

        for i, (_, row) in enumerate(df.iterrows()):
            level = str(row["risk_level"])
            tag = "high" if "High" in level else ("elev" if "Elevated" in level else "stable")
            if i % 2 == 1 and tag == "stable":
                tag = "alt"
            self._tree.insert("", "end", values=(
                row["patient_id"],
                f"{row['risk_score']:.2f}",
                row["risk_level"],
                row["icd_code"],
                f"{row['serum_creatinine']:.2f}",
                f"{row['hemoglobin']:.2f}"
            ), tags=(tag,))

    def _sort_by(self, col):
        mapping = {
            "risk_score": "risk_score ↓",
            "patient_id": "patient_id ↑",
            "serum_creatinine": "serum_creatinine ↓"
        }
        if col in mapping:
            self._sort_var.set(mapping[col])
            self._filter_table()

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 2 – Analytical Plots
    # ══════════════════════════════════════════════════════════════════════════
    def _build_tab_plots(self):
        parent = self._tab_plots

        ctrl = tk.Frame(parent, bg=BG_DARK)
        ctrl.pack(fill="x", padx=18, pady=(12, 4))
        tk.Label(ctrl, text="Select Plot:", font=FONT_BODY,
                 bg=BG_DARK, fg=TEXT_MUTED).pack(side="left")
        self._plot_var = tk.StringVar(value="Risk Score Distribution")
        plot_cb = ttk.Combobox(ctrl, textvariable=self._plot_var, width=35,
                                values=["Risk Score Distribution",
                                        "Creatinine vs Risk Score",
                                        "ICD-10 Diagnosis Analysis"],
                               state="readonly")
        plot_cb.pack(side="left", padx=8)
        plot_cb.bind("<<ComboboxSelected>>", lambda e: self._show_plot())

        regen_btn = tk.Button(ctrl, text="🔄 Regenerate Plots",
                               font=FONT_BODY, bg=BG_CARD, fg=ACCENT,
                               relief="flat", padx=10, cursor="hand2",
                               command=self._regen_plots)
        regen_btn.pack(side="left", padx=8)

        self._plot_frame = tk.Frame(parent, bg=BG_DARK)
        self._plot_frame.pack(fill="both", expand=True, padx=18, pady=(4, 16))

        self._current_canvas = None
        self._plot_files = {
            "Risk Score Distribution": os.path.join(PLOTS_DIR, "risk_distribution.png"),
            "Creatinine vs Risk Score": os.path.join(PLOTS_DIR, "creatinine_correlation.png"),
            "ICD-10 Diagnosis Analysis": os.path.join(PLOTS_DIR, "diagnosis_risk_analysis.png"),
        }

    def _show_plot(self):
        for w in self._plot_frame.winfo_children():
            w.destroy()

        choice = self._plot_var.get()
        path = self._plot_files.get(choice, "")
        if not path or not os.path.exists(path):
            tk.Label(self._plot_frame,
                     text="Plot not found. Run the pipeline first.",
                     font=FONT_BODY, bg=BG_DARK, fg=RED_RISK).pack(expand=True)
            return

        # Render the saved PNG inside tkinter using matplotlib
        fig, ax = plt.subplots(figsize=(10, 6),
                                facecolor=BG_DARK)
        ax.set_facecolor(BG_DARK)
        img = plt.imread(path)
        ax.imshow(img)
        ax.axis("off")
        fig.tight_layout(pad=0)

        canvas = FigureCanvasTkAgg(fig, master=self._plot_frame)
        canvas.draw()
        canvas.get_tk_widget().configure(bg=BG_DARK)
        canvas.get_tk_widget().pack(fill="both", expand=True)
        self._current_canvas = canvas
        plt.close(fig)

    def _regen_plots(self):
        self._run_script("visualize_results.py",
                          callback=lambda: self.after(100, self._show_plot))

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 3 – Molecular Metadata
    # ══════════════════════════════════════════════════════════════════════════
    def _build_tab_meta(self):
        parent = self._tab_meta

        tk.Label(parent, text="PubChem Biomarker Metadata",
                 font=FONT_HEAD, bg=BG_DARK, fg=ACCENT).pack(anchor="w",
                 padx=18, pady=(16, 2))
        tk.Label(parent,
                 text="Fetched from PubChem PUG REST API · Glucose · Creatinine · Cholesterol",
                 font=FONT_BODY, bg=BG_DARK, fg=TEXT_MUTED).pack(anchor="w",
                 padx=18, pady=(0, 12))

        self._meta_frame = tk.Frame(parent, bg=BG_DARK)
        self._meta_frame.pack(fill="both", expand=True, padx=18, pady=(0, 16))

    def _load_meta(self):
        if not os.path.exists(META_PATH):
            tk.Label(self._meta_frame,
                     text="metadata not found — run fetch_real_data.py first",
                     font=FONT_BODY, bg=BG_DARK, fg=RED_RISK).pack()
            return

        with open(META_PATH, "r") as f:
            meta = json.load(f)

        for i, compound in enumerate(meta):
            card = tk.Frame(self._meta_frame, bg=BG_CARD, padx=20, pady=14)
            card.grid(row=0, column=i, padx=10, pady=6, sticky="nsew")
            self._meta_frame.columnconfigure(i, weight=1)

            name = compound.get("name", compound.get("iupacname", "Unknown")).title()
            cid  = compound.get("cid", "—")
            mw   = compound.get("molecularweight", "—")
            formula = compound.get("molecularformula", "—")
            smiles   = compound.get("isomericsmiles", compound.get("canonicalsmiles", "—"))

            tk.Label(card, text=f"🧬 {name}", font=("Inter", 13, "bold"),
                     bg=BG_CARD, fg=ACCENT).pack(anchor="w")
            self._meta_row(card, "PubChem CID", str(cid))
            self._meta_row(card, "Molecular Weight", f"{mw} g/mol" if mw != "—" else "—")
            self._meta_row(card, "Molecular Formula", formula)

            tk.Label(card, text="SMILES:", font=("Inter", 9, "bold"),
                     bg=BG_CARD, fg=TEXT_MUTED).pack(anchor="w", pady=(8, 2))
            smiles_box = tk.Text(card, font=FONT_MONO, bg=BG_DARK, fg=ACCENT2,
                                  height=3, wrap="word", relief="flat",
                                  state="normal", width=28)
            smiles_box.insert("1.0", smiles)
            smiles_box.configure(state="disabled")
            smiles_box.pack(fill="x")

    def _meta_row(self, parent, label, value):
        row = tk.Frame(parent, bg=BG_CARD)
        row.pack(fill="x", pady=2)
        tk.Label(row, text=label + ":", font=("Inter", 9),
                 bg=BG_CARD, fg=TEXT_MUTED, width=18, anchor="w").pack(side="left")
        tk.Label(row, text=value, font=("Inter", 9, "bold"),
                 bg=BG_CARD, fg=TEXT_MAIN).pack(side="left")

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 4 – Pipeline Console
    # ══════════════════════════════════════════════════════════════════════════
    def _build_tab_pipeline(self):
        parent = self._tab_pipeline

        tk.Label(parent, text="Pipeline Control Centre",
                 font=FONT_HEAD, bg=BG_DARK, fg=ACCENT).pack(anchor="w",
                 padx=18, pady=(16, 4))

        btn_row = tk.Frame(parent, bg=BG_DARK)
        btn_row.pack(fill="x", padx=18, pady=8)
        steps = [
            ("1. Fetch Real Data",    "fetch_real_data.py"),
            ("2. Load CKD Dataset",   "ckd_data_loader.py"),
            ("3. Validate System",    "validate_system.py"),
            ("4. Generate Report",    "generate_report.py"),
            ("5. Visualize Results",  "visualize_results.py"),
        ]
        for label, script in steps:
            btn = tk.Button(btn_row, text=label, font=FONT_BODY,
                             bg=BG_CARD, fg=ACCENT, relief="flat",
                             padx=12, pady=6, cursor="hand2",
                             command=lambda s=script: self._run_script(s))
            btn.pack(side="left", padx=6)

        # Console output
        self._console = tk.Text(parent, font=FONT_MONO, bg="#090b10",
                                 fg="#c5f0d0", insertbackground=ACCENT,
                                 relief="flat", state="disabled",
                                 wrap="word")
        self._console.pack(fill="both", expand=True, padx=18, pady=(4, 16))
        self._console.tag_configure("ok",   foreground="#00d4aa")
        self._console.tag_configure("err",  foreground=RED_RISK)
        self._console.tag_configure("head", foreground=ACCENT2,
                                     font=("Courier", 9, "bold"))

        self._log("Bio-Digital Diagnostics dashboard started.\n", "head")
        self._log("Use the buttons above to run individual steps, or click\n", "ok")
        self._log("▶ Run Full Pipeline in the header to run all steps.\n", "ok")

    def _log(self, msg: str, tag: str = ""):
        self._console.configure(state="normal")
        self._console.insert("end", msg, tag)
        self._console.see("end")
        self._console.configure(state="disabled")

    # ══════════════════════════════════════════════════════════════════════════
    # Pipeline Execution helpers
    # ══════════════════════════════════════════════════════════════════════════
    def _run_script(self, script_name: str, callback=None):
        """Run a single pipeline script in a background thread."""
        script_path = os.path.join(BASE_DIR, script_name)
        self._log(f"\n▶ Running {script_name} …\n", "head")
        self._status_var.set(f"Running {script_name}…")

        def worker():
            try:
                result = subprocess.run(
                    [sys.executable, script_path],
                    capture_output=True, text=True,
                    cwd=BASE_DIR
                )
                out = result.stdout.strip()
                err = result.stderr.strip()
                if out:
                    self.after(0, lambda: self._log(out + "\n", "ok"))
                if err:
                    self.after(0, lambda: self._log(err + "\n", "err"))
                if result.returncode == 0:
                    self.after(0, lambda: self._log(f"✓ {script_name} completed.\n", "ok"))
                    self.after(0, lambda: self._status_var.set("Ready"))
                    self.after(0, self._refresh_data)
                    if callback:
                        self.after(200, callback)
                else:
                    self.after(0, lambda: self._log(f"✗ {script_name} failed.\n", "err"))
                    self.after(0, lambda: self._status_var.set("Error — check console"))
            except Exception as exc:
                self.after(0, lambda: self._log(f"Exception: {exc}\n", "err"))
                self.after(0, lambda: self._status_var.set("Error"))

        threading.Thread(target=worker, daemon=True).start()

    def _run_pipeline(self):
        """Run all scripts sequentially in a background thread."""
        scripts = [
            "fetch_real_data.py",
            "ckd_data_loader.py",
            "validate_system.py",
            "generate_report.py",
            "visualize_results.py",
        ]
        self._log("\n══ Running Full Pipeline ══\n", "head")
        self._status_var.set("Running pipeline…")

        def worker():
            for script in scripts:
                script_path = os.path.join(BASE_DIR, script)
                self.after(0, lambda s=script: self._log(f"▶ {s}\n", "head"))
                result = subprocess.run(
                    [sys.executable, script_path],
                    capture_output=True, text=True,
                    cwd=BASE_DIR
                )
                out = result.stdout.strip()
                err = result.stderr.strip()
                if out:
                    self.after(0, lambda o=out: self._log(o + "\n", "ok"))
                if err:
                    self.after(0, lambda e=err: self._log(e + "\n", "err"))
                if result.returncode != 0:
                    self.after(0, lambda s=script: self._log(
                        f"✗ Pipeline stopped at {s}.\n", "err"))
                    self.after(0, lambda: self._status_var.set("Pipeline failed"))
                    return
            self.after(0, lambda: self._log("✓ Full pipeline complete.\n", "ok"))
            self.after(0, lambda: self._status_var.set("Ready"))
            self.after(0, self._refresh_data)

        threading.Thread(target=worker, daemon=True).start()
        self._nb.select(self._tab_pipeline)

    # ══════════════════════════════════════════════════════════════════════════
    # Data refresh
    # ══════════════════════════════════════════════════════════════════════════
    def _refresh_data(self):
        self._load_report()
        self._show_plot()

    def _load_all(self):
        self._load_report()
        self._load_meta()
        self._show_plot()


if __name__ == "__main__":
    app = BioDigitalDashboard()
    app.mainloop()
