import React, { useEffect, useMemo, useState } from "react";
import {
  Activity,
  BatteryCharging,
  Car,
  Coins,
  Gauge,
  Plus,
  SlidersHorizontal,
  Trash2,
  Zap,
} from "lucide-react";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const EMPTY_VEHICLE = {
  id: "EV-1",
  arrival: 18,
  departure: 7,
  required_kwh: 20,
};

function hourLabel(hour) {
  return `${String(hour).padStart(2, "0")}:00`;
}

function formatCurrency(amount, currency) {
  const formattedAmount = new Intl.NumberFormat("en-PK", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(amount);
  return `${currency} ${formattedAmount}`;
}

function MetricCard({ icon: Icon, label, value, accent }) {
  return (
    <div className="metric-card">
      <div className={`metric-icon ${accent}`}>
        <Icon size={20} />
      </div>
      <div>
        <span>{label}</span>
        <strong>{value}</strong>
      </div>
    </div>
  );
}

function LoadChart({ hourlyLoad }) {
  const maxLoad = Math.max(...hourlyLoad, 1);
  return (
    <div className="chart" aria-label="24-hour load chart">
      <div className="chart-grid">
        {[1, 0.75, 0.5, 0.25, 0].map((level) => (
          <span key={level} style={{ bottom: `${level * 100}%` }} />
        ))}
      </div>
      <div className="bars">
        {hourlyLoad.map((load, hour) => (
          <div
            className="bar-column"
            key={hour}
            title={`${hourLabel(hour)}: ${load.toFixed(1)} kW`}
          >
            <div
              className={load >= maxLoad * 0.85 ? "bar high" : "bar"}
              style={{ height: `${Math.max((load / maxLoad) * 100, 2)}%` }}
            />
            {hour % 3 === 0 && <small>{hour}</small>}
          </div>
        ))}
      </div>
    </div>
  );
}

export default function App() {
  const [scenarios, setScenarios] = useState([]);
  const [selectedScenario, setSelectedScenario] = useState("");
  const [tariff, setTariff] = useState(null);
  const [currency, setCurrency] = useState("PKR");
  const [vehicles, setVehicles] = useState([EMPTY_VEHICLE]);
  const [transformerLimit, setTransformerLimit] = useState(15);
  const [iterations, setIterations] = useState(120);
  const [colonySize, setColonySize] = useState(30);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [apiStatus, setApiStatus] = useState("connecting");

  useEffect(() => {
    fetch(`${API_URL}/api/scenarios`)
      .then((response) => {
        if (!response.ok) throw new Error("Could not load scenarios");
        return response.json();
      })
      .then((data) => {
        setScenarios(data.scenarios || []);
        setTariff(data.tariff_24h || data.default_tariff_24h || null);
        setCurrency(data.currency || "PKR");
        setApiStatus("connected");
      })
      .catch((reason) => {
        setApiStatus("unavailable");
        setError(`Could not connect to the API: ${reason.message}`);
      });
  }, []);

  const peakLoad = useMemo(
    () => (result ? Math.max(...result.hourly_load_kw, 0) : 0),
    [result],
  );
  const displayedTariff = result?.tariff_24h || tariff || [];
  const tariffMinimum = displayedTariff.length
    ? Math.min(...displayedTariff)
    : 0;
  const tariffMaximum = displayedTariff.length
    ? Math.max(...displayedTariff)
    : 0;

  function updateVehicle(index, field, value) {
    setVehicles((current) =>
      current.map((vehicle, vehicleIndex) =>
        vehicleIndex === index
          ? { ...vehicle, [field]: field === "id" ? value : Number(value) }
          : vehicle,
      ),
    );
  }

  function loadScenario(scenario) {
    setSelectedScenario(scenario.name);
    setVehicles(scenario.vehicles.map((vehicle) => ({ ...vehicle })));
    setTransformerLimit(scenario.transformer_limit_kw);
    setTariff(scenario.tariff_24h);
  }

  function addVehicle() {
    setVehicles((current) => {
      let nextId = 1;
      while (current.some((vehicle) => vehicle.id === `EV-${nextId}`)) {
        nextId += 1;
      }

      return [
        ...current,
        {
          ...EMPTY_VEHICLE,
          id: `EV-${nextId}`,
          arrival: 18,
          departure: 7,
        },
      ];
    });
  }

  async function optimize() {
    setLoading(true);
    setError("");
    try {
      const response = await fetch(`${API_URL}/api/optimize-charging`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          transformer_limit_kw: transformerLimit,
          colony_size: colonySize,
          iterations,
          limit: 25,
          ...(tariff ? { tariff } : {}),
          vehicles,
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(
          Array.isArray(data.detail)
            ? data.detail[0]?.msg
            : data.detail || "Optimization failed",
        );
      }
      setResult(data);
      setTariff(data.tariff_24h);
      setCurrency(data.currency || "PKR");
      setApiStatus("connected");
    } catch (reason) {
      setError(reason.message);
      if (reason instanceof TypeError) setApiStatus("unavailable");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <header>
        <div className="brand">
          <div className="brand-mark">
            <Zap size={22} />
          </div>
          <div>
            <h1>GridPulse</h1>
            <p>Islamabad microgrid | PKR tariff demo</p>
          </div>
        </div>
        <div className={`status ${apiStatus}`} role="status">
          <span />
          {apiStatus === "connected"
            ? "API connected"
            : apiStatus === "connecting"
              ? "Checking API..."
              : "API unavailable"}
        </div>
      </header>

      <div className="layout">
        <aside>
          <section className="panel">
            <div className="panel-heading">
              <div>
                <SlidersHorizontal size={17} />
                <h2>Fleet setup</h2>
              </div>
              <button
                className="icon-button"
                onClick={addVehicle}
                title="Add vehicle"
              >
                <Plus size={18} />
              </button>
            </div>

            <label className="field">
              <span>Preset scenario</span>
              <select
                value={selectedScenario}
                onChange={(event) => {
                  const scenario = scenarios.find(
                    (item) => item.name === event.target.value,
                  );
                  if (scenario) loadScenario(scenario);
                }}
              >
                <option value="" disabled>
                  Select a preset
                </option>
                {scenarios.map((scenario) => (
                  <option key={scenario.name}>{scenario.name}</option>
                ))}
              </select>
            </label>

            <div className="vehicle-list">
              {vehicles.map((vehicle, index) => (
                <div className="vehicle-card" key={`${vehicle.id}-${index}`}>
                  <div className="vehicle-title">
                    <div>
                      <Car size={16} />
                      <strong>{vehicle.id}</strong>
                    </div>
                    {vehicles.length > 1 && (
                      <button
                        onClick={() =>
                          setVehicles((current) =>
                            current.filter((_, i) => i !== index),
                          )
                        }
                        title="Remove vehicle"
                      >
                        <Trash2 size={15} />
                      </button>
                    )}
                  </div>
                  <label>
                    <span>ID</span>
                    <input
                      value={vehicle.id}
                      onChange={(event) =>
                        updateVehicle(index, "id", event.target.value)
                      }
                    />
                  </label>
                  <div className="field-grid">
                    <label>
                      <span>Arrival</span>
                      <input
                        type="number"
                        min="0"
                        max="23"
                        value={vehicle.arrival}
                        onChange={(event) =>
                          updateVehicle(index, "arrival", event.target.value)
                        }
                      />
                    </label>
                    <label>
                      <span>Departure</span>
                      <input
                        type="number"
                        min="0"
                        max="23"
                        value={vehicle.departure}
                        onChange={(event) =>
                          updateVehicle(index, "departure", event.target.value)
                        }
                      />
                    </label>
                  </div>
                  <label>
                    <span>Required energy (kWh)</span>
                    <input
                      type="number"
                      min="1"
                      max="120"
                      step="1"
                      value={vehicle.required_kwh}
                      onChange={(event) =>
                        updateVehicle(index, "required_kwh", event.target.value)
                      }
                    />
                  </label>
                </div>
              ))}
            </div>

            <div className="settings">
              <label>
                <span>
                  Transformer limit: <strong>{transformerLimit} kW</strong>
                </span>
                <input
                  type="range"
                  min="5"
                  max="40"
                  value={transformerLimit}
                  onChange={(event) =>
                    setTransformerLimit(Number(event.target.value))
                  }
                />
              </label>
              <div className="field-grid">
                <label>
                  <span>Colony size</span>
                  <input
                    type="number"
                    min="6"
                    max="200"
                    value={colonySize}
                    onChange={(event) =>
                      setColonySize(Number(event.target.value))
                    }
                  />
                </label>
                <label>
                  <span>Iterations</span>
                  <input
                    type="number"
                    min="10"
                    max="1000"
                    value={iterations}
                    onChange={(event) =>
                      setIterations(Number(event.target.value))
                    }
                  />
                </label>
              </div>
            </div>

            {error && <div className="error">{error}</div>}
            <button
              className="run-button"
              onClick={optimize}
              disabled={loading || vehicles.length === 0}
            >
              <BatteryCharging size={18} />
              {loading ? "Optimizing..." : "Optimize charging"}
            </button>
          </section>
        </aside>

        <section className="dashboard">
          {!result ? (
            <div className="empty-state">
              <div>
                <Activity size={30} />
              </div>
              <h2>Ready to optimize</h2>
              <p>
                Configure the fleet or select a preset, then run the scheduler.
              </p>
            </div>
          ) : (
            <>
              <div className="metrics">
                <MetricCard
                  icon={Coins}
                  label="Optimized cost"
                  value={formatCurrency(result.total_cost, currency)}
                  accent="green"
                />
                <MetricCard
                  icon={Gauge}
                  label="Peak load"
                  value={`${peakLoad.toFixed(1)} kW`}
                  accent="blue"
                />
                <MetricCard
                  icon={Zap}
                  label="Unmet energy"
                  value={`${result.unmet_energy_kwh.toFixed(2)} kWh`}
                  accent="amber"
                />
                <MetricCard
                  icon={BatteryCharging}
                  label="Greedy cost"
                  value={formatCurrency(
                    result.greedy_baseline.total_cost,
                    currency,
                  )}
                  accent="purple"
                />
              </div>

              <section className="panel chart-panel">
                <div className="panel-heading">
                  <div>
                    <Activity size={17} />
                    <h2>24-hour load profile</h2>
                  </div>
                  <span className="legend">
                    <i /> Optimized load
                  </span>
                </div>
                <p className="tariff-note">
                  Illustrative PKR prices converted at PKR 280 per USD; not an
                  official IESCO tariff.
                </p>
                <LoadChart hourlyLoad={result.hourly_load_kw} />
                <div className="tariff-strip">
                  {displayedTariff.map((price, hour) => (
                    <span
                      key={hour}
                      title={`${hourLabel(hour)}: ${currency} ${price.toFixed(2)}/kWh`}
                      style={{
                        opacity:
                          tariffMaximum > tariffMinimum
                            ? 0.35 +
                              (0.65 * (price - tariffMinimum)) /
                                (tariffMaximum - tariffMinimum)
                            : 0.7,
                      }}
                    />
                  ))}
                </div>
              </section>

              <section className="panel schedule-panel">
                <div className="panel-heading">
                  <div>
                    <Car size={17} />
                    <h2>Charging schedule</h2>
                  </div>
                </div>
                <div className="schedule-table">
                  {result.schedule_matrix.map((row, index) => (
                    <div
                      className="schedule-row"
                      key={vehicles[index]?.id || index}
                    >
                      <strong>
                        {vehicles[index]?.id || `EV-${index + 1}`}
                      </strong>
                      <div>
                        {row.map((charge, hour) => (
                          <span
                            key={hour}
                            className={charge > 0 ? "charging" : ""}
                            title={`${hourLabel(hour)}: ${charge} kW`}
                          >
                            {hour % 3 === 0 ? hour : ""}
                          </span>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </section>
            </>
          )}
        </section>
      </div>
    </main>
  );
}
