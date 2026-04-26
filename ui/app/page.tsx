"use client";

import { useState } from "react";

const API = process.env.NEXT_PUBLIC_API ?? "http://localhost:8000";

type Site = {
  site_id: string;
  country: string;
  region: string;
  lat: number;
  lon: number;
  grid_mix_renewable_pct: number;
  climate_cooling_factor: number;
  water_availability: number;
  latency_ms_to_users: number;
  land_cost: number;
  total_cost_usd: number;
};

type OptResult = {
  ranked_sites: Site[];
  greedy_baseline: Site[];
  cost_breakdown: { total_cost_usd: number; weighted_renewable_pct: number; n: number };
  greedy_cost_breakdown: { total_cost_usd: number; weighted_renewable_pct: number; n: number };
  dual_values: Record<string, number | null>;
  constraints: Record<string, number>;
};

export default function Home() {
  const [renewableMin, setRenewableMin] = useState(60);
  const [latencyMax, setLatencyMax] = useState(80);
  const [waterMin, setWaterMin] = useState(0.4);
  const [n, setN] = useState(10);
  const [res, setRes] = useState<OptResult | null>(null);
  const [loading, setLoading] = useState(false);

  async function run() {
    setLoading(true);
    const r = await fetch(`${API}/optimize_siting`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        constraints: {
          renewable_pct_min: renewableMin,
          latency_max_ms: latencyMax,
          water_min: waterMin,
        },
        n,
      }),
    });
    setRes(await r.json());
    setLoading(false);
  }

  return (
    <main className="min-h-screen p-8 max-w-5xl mx-auto">
      <h1 className="text-3xl font-bold">AI Data-Center Siting Optimizer</h1>
      <p className="opacity-70 mb-6">
        Constraint-driven MILP across 10,000 candidate sites, with a greedy baseline for reference.
      </p>

      <div className="grid grid-cols-4 gap-4">
        <Field label={`Min renewable mix (%): ${renewableMin}`}>
          <input type="range" min={0} max={100} value={renewableMin}
                 onChange={(e) => setRenewableMin(+e.target.value)} className="w-full" />
        </Field>
        <Field label={`Max latency (ms): ${latencyMax}`}>
          <input type="range" min={20} max={250} value={latencyMax}
                 onChange={(e) => setLatencyMax(+e.target.value)} className="w-full" />
        </Field>
        <Field label={`Min water availability: ${waterMin.toFixed(2)}`}>
          <input type="range" min={0} max={100} value={waterMin * 100}
                 onChange={(e) => setWaterMin(+e.target.value / 100)} className="w-full" />
        </Field>
        <Field label={`How many sites: ${n}`}>
          <input type="range" min={1} max={30} value={n}
                 onChange={(e) => setN(+e.target.value)} className="w-full" />
        </Field>
      </div>

      <button onClick={run} disabled={loading}
        className="mt-6 rounded-xl px-4 py-2 bg-black text-white disabled:opacity-50">
        {loading ? "Solving..." : "Optimize"}
      </button>

      {res && (
        <>
          <div className="mt-8 grid grid-cols-3 gap-4">
            <Stat label="Total cost (MILP)" value={"$" + (res.cost_breakdown.total_cost_usd / 1e6).toFixed(2) + "M"} />
            <Stat label="Weighted renewable %" value={res.cost_breakdown.weighted_renewable_pct.toFixed(1)} />
            <Stat label="Greedy cost" value={"$" + (res.greedy_cost_breakdown.total_cost_usd / 1e6).toFixed(2) + "M"} />
          </div>

          <div className="mt-6 rounded-2xl border p-4">
            <div className="text-xs uppercase opacity-60 mb-2">Dual values (LP relaxation)</div>
            <pre className="text-sm">{JSON.stringify(res.dual_values, null, 2)}</pre>
          </div>

          <div className="mt-6">
            <h2 className="font-semibold mb-2">Top selected sites</h2>
            <div className="rounded-2xl border overflow-hidden">
              <table className="w-full text-sm">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="text-left p-2">Site</th>
                    <th className="text-left p-2">Country</th>
                    <th className="text-right p-2">Renewable %</th>
                    <th className="text-right p-2">Latency (ms)</th>
                    <th className="text-right p-2">Water</th>
                    <th className="text-right p-2">Cost (USD)</th>
                  </tr>
                </thead>
                <tbody>
                  {res.ranked_sites.map((s) => (
                    <tr key={s.site_id} className="border-t">
                      <td className="p-2">{s.site_id}</td>
                      <td className="p-2">{s.country}</td>
                      <td className="p-2 text-right">{s.grid_mix_renewable_pct.toFixed(1)}</td>
                      <td className="p-2 text-right">{s.latency_ms_to_users.toFixed(0)}</td>
                      <td className="p-2 text-right">{s.water_availability.toFixed(2)}</td>
                      <td className="p-2 text-right">{s.total_cost_usd.toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </main>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border p-4">
      <div className="text-xs uppercase tracking-wide opacity-60">{label}</div>
      <div className="text-2xl font-semibold mt-1">{value}</div>
    </div>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="block">
      <div className="text-xs uppercase tracking-wide opacity-60 mb-1">{label}</div>
      {children}
    </label>
  );
}
