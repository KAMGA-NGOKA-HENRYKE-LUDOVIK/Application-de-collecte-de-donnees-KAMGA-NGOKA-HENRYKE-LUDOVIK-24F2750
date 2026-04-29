/**
 * charts.js — VentesStat
 * Récupère les stats depuis /api/stats et affiche les graphiques.
 * Fix: les graphiques sont dessinés APRES que la section est visible.
 */

const COLORS = [
  "#4f8ef7", "#a78bfa", "#34d399", "#f59e0b",
  "#f87171", "#38bdf8", "#fb7185", "#a3e635"
];

// Stocke les données globalement pour pouvoir les réutiliser
let globalStats = null;
let chartsDrawn = { numerique: false, categoriel: false };

// ── Helpers graphiques ────────────────────────────────────────────────────────

function buildHistogram(values) {
  if (!values || values.length === 0) return { labels: [], data: [] };

  // Tranches fixes de 3000 FCFA : 0-3000, 3000-6000, ...
  const STEP = 3000;
  const maxVal = Math.max(...values);
  const numBins = Math.ceil(maxVal / STEP) + 1;

  const counts = Array(numBins).fill(0);
  values.forEach(v => {
    const idx = Math.min(Math.floor(v / STEP), numBins - 1);
    counts[idx]++;
  });

  // Supprimer les bins vides à la fin
  let lastNonZero = counts.length - 1;
  while (lastNonZero > 0 && counts[lastNonZero] === 0) lastNonZero--;
  const trimCounts = counts.slice(0, lastNonZero + 1);

  const labels = trimCounts.map((_, i) =>
    `${i * STEP} – ${(i + 1) * STEP}`
  );
  return { labels, data: trimCounts };
}

function makeBarChart(canvasId, label, freqs) {
  const ctx = document.getElementById(canvasId);
  if (!ctx || !freqs || freqs.length === 0) return;
  new Chart(ctx, {
    type: "bar",
    data: {
      labels: freqs.map(f => f.valeur),
      datasets: [{
        label,
        data: freqs.map(f => f.effectif),
        backgroundColor: COLORS.slice(0, freqs.length),
        borderRadius: 6,
        borderSkipped: false,
      }]
    },
    options: {
      indexAxis: "y",
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (c) => ` ${freqs[c.dataIndex].effectif} réponses (${freqs[c.dataIndex].frequence_relative}%)`
          }
        }
      },
      scales: {
        x: { ticks: { color: "#7b82a8" }, grid: { color: "#2e3250" } },
        y: { ticks: { color: "#e8eaf6" }, grid: { display: false } }
      }
    }
  });
}

function makeDoughnut(canvasId, label, freqs) {
  const ctx = document.getElementById(canvasId);
  if (!ctx || !freqs || freqs.length === 0) return;
  new Chart(ctx, {
    type: "doughnut",
    data: {
      labels: freqs.map(f => f.valeur),
      datasets: [{
        data: freqs.map(f => f.effectif),
        backgroundColor: COLORS.slice(0, freqs.length),
        borderColor: "#1a1d27",
        borderWidth: 3,
      }]
    },
    options: {
      plugins: {
        legend: { position: "bottom", labels: { color: "#7b82a8", padding: 12, font: { size: 12 } } },
        tooltip: {
          callbacks: {
            label: (c) => ` ${freqs[c.dataIndex].effectif} (${freqs[c.dataIndex].frequence_relative}%)`
          }
        }
      }
    }
  });
}

function makeHistogram(canvasId, values, label) {
  const ctx = document.getElementById(canvasId);
  if (!ctx || !values || values.length === 0) return;
  const { labels, data } = buildHistogram(values);  // tranches de 3000 FCFA
  new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label,
        data,
        backgroundColor: "rgba(79,142,247,0.6)",
        borderColor: "#4f8ef7",
        borderWidth: 2,
        borderRadius: 6,
      }]
    },
    options: {
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: "#7b82a8", font: { size: 11 } }, grid: { color: "#2e3250" } },
        y: { ticks: { color: "#7b82a8" }, grid: { color: "#2e3250" },
             title: { display: true, text: "Effectif", color: "#7b82a8" } }
      }
    }
  });
}

function renderNumericStats(containerId, statsArray) {
  const container = document.getElementById(containerId);
  if (!container) return;
  container.innerHTML = "";
  statsArray.forEach(stat => {
    if (!stat || stat.count === 0) return;
    const card = document.createElement("div");
    card.className = "stat-card";
    card.innerHTML = `
      <h3>${stat.label}</h3>
      <div class="stat-row"><span class="stat-key">Effectif (n)</span><span class="stat-val">${stat.count}</span></div>
      <div class="stat-row"><span class="stat-key">Moyenne</span><span class="stat-val">${stat.moyenne}</span></div>
      <div class="stat-row"><span class="stat-key">Médiane</span><span class="stat-val">${stat.mediane}</span></div>
      <div class="stat-row"><span class="stat-key">Mode</span><span class="stat-val">${stat.mode ?? "—"}</span></div>
      <div class="stat-row"><span class="stat-key">Min</span><span class="stat-val">${stat.min}</span></div>
      <div class="stat-row"><span class="stat-key">Max</span><span class="stat-val">${stat.max}</span></div>
      <div class="stat-row"><span class="stat-key">Étendue</span><span class="stat-val">${stat.etendue}</span></div>
      <div class="stat-row"><span class="stat-key">Écart-type</span><span class="stat-val">${stat.ecart_type}</span></div>
    `;
    container.appendChild(card);
  });
}

// ── Dessine selon le tab actif ────────────────────────────────────────────────

function drawTab(tab, data) {
  if (tab === "numerique" && !chartsDrawn.numerique) {
    renderNumericStats("stats-numeriques", [
      data.age, data.montant_achat, data.frequence_achat, data.satisfaction
    ]);
    makeHistogram("chart-montants", data.montant_achat?.valeurs,
                  "Distribution des montants d'achat (FCFA)");
    chartsDrawn.numerique = true;
  }
  if (tab === "categoriel" && !chartsDrawn.categoriel) {
    makeDoughnut("chart-genre",     "Genre",         data.genre?.frequences);
    makeBarChart("chart-canal",     "Canal d'achat", data.canal_achat?.frequences);
    makeBarChart("chart-categorie", "Catégorie",     data.categorie_produit?.frequences);
    makeBarChart("chart-ville",     "Ville",         data.ville?.frequences);
    chartsDrawn.categoriel = true;
  }
}

// ── Fonction showTab (appelée par dashboard.html) ─────────────────────────────

function showTab(tab, el) {
  document.querySelectorAll(".tab-section").forEach(s => s.classList.remove("active"));
  document.querySelectorAll(".bn-item").forEach(b => b.classList.remove("active"));

  const section = document.getElementById("section-" + tab);
  if (section) section.classList.add("active");
  if (el) el.classList.add("active");

  if (globalStats) drawTab(tab, globalStats);

  // Recharger le tableau à chaque visite de l'onglet
  if (tab === "tableau") {
    fetch("/api/responses")
      .then(res => res.json())
      .then(rows => { renderTable(rows); })
      .catch(() => {});
  }
}

// ── Rendu tableau des données brutes ─────────────────────────────────────────

function renderTable(responses) {
  const tbody  = document.getElementById("table-body");
  const count  = document.getElementById("table-count");
  const search = document.getElementById("table-search");
  if (!tbody || !responses) return;

  count.textContent = responses.length;

  function draw(data) {
    if (data.length === 0) {
      tbody.innerHTML = '<tr><td colspan="10" style="text-align:center;color:#7b82a8;padding:20px;">Aucune donnée trouvée.</td></tr>';
      return;
    }
    tbody.innerHTML = data.map((r, i) => `
      <tr>
        <td class="td" style="color:#7b82a8;">${i + 1}</td>
        <td class="td" style="color:#7b82a8;font-size:11px;">${r.timestamp || "—"}</td>
        <td class="td">${r.age || "—"}</td>
        <td class="td">
          <span style="background:${r.genre==='Femme'?'rgba(167,139,250,0.15)':'rgba(79,142,247,0.15)'};
                       color:${r.genre==='Femme'?'#a78bfa':'#4f8ef7'};
                       padding:2px 8px;border-radius:20px;font-size:11px;font-weight:700;">
            ${r.genre || "—"}
          </span>
        </td>
        <td class="td">${r.ville || "—"}</td>
        <td class="td">
          <span style="background:rgba(52,211,153,0.1);color:#34d399;padding:2px 8px;border-radius:20px;font-size:11px;font-weight:700;">
            ${r.categorie_produit || "—"}
          </span>
        </td>
        <td class="td" style="color:#f59e0b;font-weight:700;">${r.montant_achat || "—"} FCFA</td>
        <td class="td">${r.frequence_achat || "—"}x/mois</td>
        <td class="td">${r.canal_achat || "—"}</td>
        <td class="td">${"★".repeat(parseInt(r.satisfaction)||0)}${"☆".repeat(5-(parseInt(r.satisfaction)||0))}</td>
      </tr>
    `).join("");
  }

  // Affichage initial
  draw(responses);

  // Recherche en temps réel
  if (search) {
    search.addEventListener("input", () => {
      const q = search.value.toLowerCase();
      const filtered = responses.filter(r =>
        Object.values(r).some(v => String(v).toLowerCase().includes(q))
      );
      draw(filtered);
    });
  }
}

// ── Point d'entrée dashboard ──────────────────────────────────────────────────

if (document.getElementById("kpi-total")) {
  fetch("/api/stats")
    .then(res => res.json())
    .then(data => {
      if (data.error) {
        document.getElementById("no-data").style.display = "block";
        document.getElementById("total-badge").textContent = "Aucune donnée";
        return;
      }

      globalStats = data;

      // KPI
      document.getElementById("total-badge").textContent =
        `${data.total_reponses} réponse(s) collectée(s)`;
      document.getElementById("kpi-total").textContent = data.total_reponses;
      document.getElementById("kpi-age").textContent = data.age?.moyenne ?? "—";
      document.getElementById("kpi-montant").textContent =
        data.montant_achat?.moyenne
          ? Number(data.montant_achat.moyenne).toLocaleString("fr-FR") + " F"
          : "—";
      document.getElementById("kpi-satisfaction").textContent =
        data.satisfaction?.moyenne ?? "—";

      // Charger aussi les données brutes pour le tableau
      fetch("/api/responses")
        .then(res => res.json())
        .then(rows => { renderTable(rows); })
        .catch(() => {});

      // Lire le tab depuis l'URL et l'afficher
      const params = new URLSearchParams(window.location.search);
      const tab = params.get("tab") || "numerique";

      // Afficher la section et marquer le bouton actif
      document.querySelectorAll(".tab-section").forEach(s => s.classList.remove("active"));
      document.querySelectorAll(".bn-item").forEach(b => b.classList.remove("active"));
      const section = document.getElementById("section-" + tab);
      if (section) section.classList.add("active");
      document.querySelectorAll(".bn-item").forEach(b => {
        if (b.getAttribute("href") && b.getAttribute("href").includes("tab=" + tab))
          b.classList.add("active");
      });

      // Dessiner maintenant que tout est visible
      drawTab(tab, data);
    })
    .catch(err => {
      console.error("Erreur:", err);
      const nd = document.getElementById("no-data");
      if (nd) nd.style.display = "block";
    });
}
