let cpuChart = null;
let ramChart = null;
let comparativoChart = null;

// ======================= EMA =========================
function ema(values, alpha = 0.2) {
  if (!values.length) return [];
  const result = [values[0]];
  for (let i = 1; i < values.length; i++) {
    const novo = alpha * values[i] + (1 - alpha) * result[i - 1];
    result.push(novo);
  }
  return result;
}

// ======================= CARREGAR HOSTS =========================
async function carregarHosts() {
  const resp = await fetch("/api/hosts");
  const hosts = await resp.json();
  const select = document.getElementById("hostname-select");

  // limpa menos o "todos"
  while (select.options.length > 1) select.remove(1);

  hosts.forEach((h) => {
    const opt = document.createElement("option");
    opt.value = h;
    opt.textContent = h;
    select.appendChild(opt);
  });
}

// ======================= BUSCAR MEDIDAS E ATUALIZAR GRÁFICOS =====
async function atualizarGraficos() {
  const inicioInput = document.getElementById("inicio").value;
  const fimInput = document.getElementById("fim").value;
  const hostname = document.getElementById("hostname-select").value;

  if (!inicioInput || !fimInput) {
    alert("Informe data/hora de início e fim.");
    return;
  }

  const params = new URLSearchParams({
    inicio: inicioInput,
    fim: fimInput,
    hostname: hostname,
  });

  const resp = await fetch(`/api/medidas?${params.toString()}`);
  const dados = await resp.json();

  if (!Array.isArray(dados) || dados.length === 0) {
    alert("Nenhum dado nesse intervalo.");
    atualizarResumo([], []);
    desenharGraficos([], [], []);
    return;
  }

  const labels = dados.map((d) => d.timestamp);
  const cpu = dados.map((d) => d.cpu_percent);
  const ram = dados.map((d) => d.ram_percent);

  const cpuEma = ema(cpu);
  const ramEma = ema(ram);

  atualizarResumo(cpu, ram);
  desenharGraficos(labels, cpu, ram, cpuEma, ramEma);
}

// ======================= RESUMO LATERAL =========================
function atualizarResumo(cpu, ram) {
  const cpuMedia =
    cpu.length > 0 ? (cpu.reduce((a, b) => a + b, 0) / cpu.length).toFixed(1) : "-";
  const ramMedia =
    ram.length > 0 ? (ram.reduce((a, b) => a + b, 0) / ram.length).toFixed(1) : "-";

  document.getElementById("cpu-media").textContent =
    cpuMedia === "-" ? "-" : `${cpuMedia} %`;
  document.getElementById("ram-media").textContent =
    ramMedia === "-" ? "-" : `${ramMedia} %`;
  document.getElementById("qtd-registros").textContent = cpu.length.toString();
}

// ======================= DESENHAR GRÁFICOS =======================
function desenharGraficos(labels, cpu, ram, cpuEma = [], ramEma = []) {
  const cpuCtx = document.getElementById("cpuChart").getContext("2d");
  const ramCtx = document.getElementById("ramChart").getContext("2d");
  const compCtx = document.getElementById("comparativoChart").getContext("2d");

  if (cpuChart) cpuChart.destroy();
  if (ramChart) ramChart.destroy();
  if (comparativoChart) comparativoChart.destroy();

  cpuChart = new Chart(cpuCtx, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "CPU (%)",
          data: cpu,
          borderWidth: 2,
          fill: false,
        },
        {
          label: "CPU EMA",
          data: cpuEma,
          borderDash: [5, 5],
          borderWidth: 2,
          fill: false,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
    },
  });

  ramChart = new Chart(ramCtx, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "RAM (%)",
          data: ram,
          borderWidth: 2,
          fill: false,
        },
        {
          label: "RAM EMA",
          data: ramEma,
          borderDash: [5, 5],
          borderWidth: 2,
          fill: false,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
    },
  });

  comparativoChart = new Chart(compCtx, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "CPU (%)",
          data: cpu,
          borderWidth: 2,
          fill: false,
        },
        {
          label: "RAM (%)",
          data: ram,
          borderWidth: 2,
          fill: false,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
    },
  });
}

// ======================= CONTROLE DO MONITORAMENTO ==============
async function startMonitor() {
  const r = await fetch("/api/start_monitor", { method: "POST" });
  const data = await r.json();
  if (data.status === "already_running") {
    alert("Monitoramento já está em execução.");
  } else {
    alert("Monitoramento iniciado.");
  }
  atualizarStatus();
}

async function stopMonitor() {
  const r = await fetch("/api/stop_monitor", { method: "POST" });
  const data = await r.json();
  alert("Monitoramento parado.");
  atualizarStatus();
}

async function atualizarStatus() {
  const r = await fetch("/api/get_status");
  const data = await r.json();
  document.getElementById("status-monitoramento").textContent =
    data.monitorando ? "Status: monitorando..." : "Status: parado";
}

// ======================= INICIALIZAÇÃO ===========================
function initDatasPadrao() {
  const agora = new Date();
  const fim = new Date(agora);
  const inicio = new Date(agora.getTime() - 60 * 60 * 1000); // última 1 hora

  const toInput = (d) => {
    const pad = (n) => (n < 10 ? "0" + n : n);
    return (
      d.getFullYear() +
      "-" +
      pad(d.getMonth() + 1) +
      "-" +
      pad(d.getDate()) +
      "T" +
      pad(d.getHours()) +
      ":" +
      pad(d.getMinutes())
    );
  };

  document.getElementById("inicio").value = toInput(inicio);
  document.getElementById("fim").value = toInput(fim);
}

window.addEventListener("load", () => {
  carregarHosts();
  initDatasPadrao();
  atualizarStatus();

  document
    .getElementById("filtro-form")
    .addEventListener("submit", (e) => {
      e.preventDefault();
      atualizarGraficos();
    });
});

// Atualiza status a cada 3 segundos
setInterval(atualizarStatus, 3000);
