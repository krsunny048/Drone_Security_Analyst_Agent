import React, { useState as use, useEffect, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  RadioTower,
  FolderOpen,
  ScanSearch,
  Boxes,
  ShieldAlert,
  MessageSquareText,
  FlaskConical,
  Settings,
  Scan,
  Plus,
  Bell,
  Maximize,
  Play,
  Pause,
  RotateCcw,
  ChevronRight,
  Activity,
  Drone,
  Clock,
  Layers,
  Target,
  BatteryCharging,
  ArrowRight,
  MapPin,
  X,
  Menu,
} from "lucide-react";
import "@fontsource-variable/inter/index.css";
import "./style.css";
import { MapView } from "./Map";
type Obj = {
  kind: string;
  trackId: string;
  action: string;
  attributes: string;
  confidence?: number;
  box?: number[];
};
export type Frame = {
  tick: number;
  capturedAt: string;
  description: string;
  location: string;
  altitudeM: number;
  battery: number;
  speed: number;
  heading: number;
  connection: string;
  gps: string;
  objects: Obj[];
  events: string[];
  image?: string;
  sourceFrame?: number;
  seconds?: number;
  simulated: boolean;
};
type Alert = {
  id: number;
  trackId: string;
  rule: string;
  category: string;
  reason: string;
  status: string;
  severity: string;
  startTick: number;
  triggerTick: number;
  endTick: number | null;
  recommendation: string;
};
type Data = Record<string, any>;
type Mission = Data & {
  id: string;
  frames: Frame[];
  alerts: Alert[];
  status: string;
  scenarioId: string;
};
const pages = [
  "Mission Control",
  "Missions",
  "Frame Explorer",
  "Object Intelligence",
  "Incident Center",
  "AI Analyst",
  "Experimentation Lab",
  "System Settings",
];
const icons = [
  RadioTower,
  FolderOpen,
  ScanSearch,
  Boxes,
  ShieldAlert,
  MessageSquareText,
  FlaskConical,
  Settings,
];
const questions = [
  "Summarize the mission",
  "Which objects were observed?",
  "Did any vehicle return?",
  "What happened at the gate after midnight?",
  "What should I review first?",
  "What happened before this incident?",
];
const severities = ["Critical", "High", "Medium", "Low", "Informational"];
const fmt = (f?: Frame) =>
  f?.seconds != null
    ? new Date(f.seconds * 1000).toISOString().slice(11, 23)
    : f?.capturedAt.slice(11, 19) || "—";
const num = (t: number) => String(t + 1).padStart(2, "0");
const short = (id: string) => id.slice(0, 6).toUpperCase();
async function api(path: string, body?: any, method = body ? "POST" : "GET") {
  const form = body instanceof FormData;
  const res = await fetch("/api/v1" + path, {
    method,
    headers: form ? {} : { "Content-Type": "application/json" },
    body: form ? body : JSON.stringify(body),
  });
  const d = await res.json();
  if (!res.ok)
    throw Error(
      typeof d.detail === "string"
        ? d.detail
        : d.detail?.[0]?.msg || "Request failed",
    );
  return d;
}
function View({ f }: { f: Frame }) {
  if (!f.image) return <MapView f={f} />;
  return (
    <div className="video">
      <img
        alt={"Analyzed frame " + num(f.tick)}
        src={
          f.image.startsWith("/api/")
            ? f.image
            : "data:image/jpeg;base64," + f.image
        }
      />
      {f.objects.map((o) => {
        const [x, y, w, h] = o.box!;
        return (
          <small
            key={o.trackId}
            title={
              o.trackId +
              " · " +
              o.kind +
              " · " +
              Math.round(o.confidence! * 100) +
              "%"
            }
            style={{
              left: x * 100 + "%",
              top: y * 100 + "%",
              width: (w - x) * 100 + "%",
              height: (h - y) * 100 + "%",
            }}
          >
            <span
              style={{
                position: "absolute",
                left: x > 0.74 ? "auto" : 0,
                right: x > 0.74 ? 0 : "auto",
                top: y < 0.08 ? 0 : -15,
              }}
            >
              {o.trackId} {o.kind} {Math.round(o.confidence! * 100)}%
            </span>
          </small>
        );
      })}
    </div>
  );
}
function Chart({ values }: { values: number[] }) {
  const max = Math.max(1, ...values);
  return (
    <svg viewBox="0 0 160 28" preserveAspectRatio="none">
      <polyline
        points={values
          .map(
            (v, i) =>
              (i * 160) / Math.max(1, values.length - 1) +
              "," +
              (27 - (v / max) * 25),
          )
          .join(" ")}
        stroke="#38c7a5"
        strokeWidth="2"
        fill="none"
      />
    </svg>
  );
}
function Table({ rows }: { rows: Data[] }) {
  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>
            {Object.keys(rows[0] || {}).map((k) => (
              <th key={k}>{k}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {Object.entries(r).map(([k, v]) => (
                <td key={k}>
                  {typeof v === "boolean" ? String(v) : (v ?? "—")}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {!rows.length && <p>No records in this selection.</p>}
    </div>
  );
}
function App() {
  const [page, go] = use(0),
    [mobile, menu] = use(false),
    [run, set] = use<Mission>(),
    [missions, list] = use<Data[]>([]),
    [scenarios, names] = use<Data[]>([]),
    [settings, config] = use<Data>({}),
    [policy, rules] = use<Data>({});
  const [scenario, choose] = use("night"),
    [dwell, threshold] = use(5),
    [speed, rate] = use(1),
    [previous, compare] = use<Mission>(),
    [selected, seek] = use<number | null>(null),
    [play, playing] = use(false);
  const [error, fail] = use(""),
    [busy, wait] = use(false),
    [online, connection] = use(true),
    [clock, now] = use(new Date()),
    [notice, notify] = use("");
  const [query, change] = use<Data>({}),
    [hits, results] = use<Frame[]>([]),
    [grid, tiles] = use(false),
    [detail, inspect] = use<number | null>(null),
    [objects, tracks] = use<Data[]>([]),
    [track, selectTrack] = use(""),
    [filter, filterBy] = use<Data>({});
  const [history, messages] = use<Data[]>([]),
    [input, type] = use(""),
    [enhance, ai] = use(false),
    [experiments, bench] = use<Data[]>([]),
    [params, options] = use<Data>({
      scenario: "night",
      fps: 5,
      dwell: 5,
      cooldown: 3,
      stateful: true,
      method: "SQL",
    });
  const [model, pickModel] = use("yolox"),
    [tiled, tile] = use(true);
  const [custom, edit] = use(
      '[{"description":"P3 person enters","location":"Restricted zone","battery":9}]',
    ),
    [fps, sample] = use(1),
    [confidence, prob] = use(0.35),
    [readings, tele] = use("[]");
  const file = useRef<HTMLInputElement>(null),
    screen = useRef<HTMLDivElement>(null);
  const path = "/runs/" + run?.id;
  const frames = run?.frames || [],
    alerts = run?.alerts || [],
    latest = frames.at(-1),
    f = frames[selected ?? -1] || latest;
  const video = run?.scenarioId === "video",
    running = run?.status === "running",
    done = run?.status === "completed";
  const demoName = (key?: string) =>
    settings.demos?.find((d: Data) => d.id === key)?.title;
  const detectorName =
    run?.progress?.model === "visdrone" ? "VisDrone YOLO11n" : "YOLOX Tiny";
  const title = (id: string) =>
    scenarios.find((s) => s.id === id)?.title || "Uploaded video";
  function nav(i: number) {
    go(i);
    menu(false);
    inspect(null);
    notify("");
    window.scrollTo(0, 0);
  }
  async function work(fn: () => Promise<any>) {
    wait(true);
    fail("");
    try {
      await fn();
    } catch (e) {
      fail((e as Error).message);
    } finally {
      wait(false);
    }
  }
  async function open(data: Mission) {
    sessionStorage.setItem("run", data.id);
    set(data);
    choose(data.scenarioId === "video" ? "night" : data.scenarioId);
    threshold(data.dwellSeconds);
    rate(data.speed);
    if (data.custom?.length) edit(JSON.stringify(data.custom));
    seek(null);
    playing(false);
    inspect(null);
    change({});
    selectTrack("");
    filterBy({});
    results([]);
    messages([]);
    tracks([]);
    nav(0);
    list(await api("/runs"));
  }
  async function launch(id = scenario) {
    const data = await api("/runs", {
      scenarioId: id,
      dwellSeconds: dwell,
      policy,
      custom: id === "custom" ? JSON.parse(custom) : [],
      speed,
    });
    compare(
      done &&
        run?.scenarioId === id &&
        JSON.stringify(data.custom) === JSON.stringify(run.custom) &&
        JSON.stringify(run.policy) === JSON.stringify(data.policy)
        ? run
        : undefined,
    );
    await open(data);
  }
  async function boot() {
    const s = await api("/settings");
    config(s);
    pickModel(s.aerialModel ? "visdrone" : "yolox");
    rules(s.policy);
    names(await api("/scenarios"));
    const ms = await api("/runs");
    const rid = sessionStorage.getItem("run");
    if (ms.some((m: Data) => m.id === rid))
      await open(await api("/runs/" + rid));
    else
      await open(await api("/runs", { scenarioId: "night", policy: s.policy }));
  }
  useEffect(() => {
    work(boot);
    const i = setInterval(() => now(new Date()), 1000);
    return () => clearInterval(i);
  }, []);
  useEffect(() => {
    if (!run || !["processing", "running"].includes(run.status)) return;
    let valid = true,
      pending = false;
    async function refresh() {
      if (pending) return;
      pending = true;
      try {
        const data = await api(path);
        if (valid) {
          set((old) => (old?.id === data.id ? data : old));
          connection(true);
        }
      } catch {
        if (valid) connection(false);
      } finally {
        pending = false;
      }
    }
    const es = new EventSource("/api/v1" + path + "/stream");
    es.onmessage = refresh;
    const interval = setInterval(refresh, 3000);
    return () => {
      valid = false;
      es.close();
      clearInterval(interval);
    };
  }, [run?.id, run?.status]);
  useEffect(() => {
    if (!run) return;
    let valid = true;
    const fetchData = async () => {
      if (page === 1 || (done && page === 0)) list(await api("/runs"));
      if (page === 3) tracks(await api(path + "/objects"));
      if (page === 5) messages(await api(path + "/chat"));
      if (page === 6) bench(await api("/experiments"));
      if (page === 0) results(frames.slice(-6).reverse());
      if (page === 2) {
        const p = new URLSearchParams({
          limit: "12",
          order: "desc",
        });
        if (page === 2)
          for (const [k, v] of Object.entries(query)) {
            if (!v) continue;
            if (k === "from" || k === "to") {
              if (frames.length) {
                const start = video
                  ? new Date(0)
                  : new Date(frames[0].capturedAt);
                const date = new Date(
                  start.toISOString().slice(0, 10) + "T" + v + "Z",
                );
                if (date.getTime() < start.getTime() - 43200000)
                  date.setUTCDate(date.getUTCDate() + 1);
                p.set(
                  k,
                  video
                    ? new Date(
                        Date.parse(frames[0].capturedAt) + date.getTime(),
                      ).toISOString()
                    : date.toISOString(),
                );
              }
            } else if (k === "keyword") {
              let phrase = v
                .toLowerCase()
                .replace(
                  /show|find|all|frames?|containing|near|at the|with|the /g,
                  " ",
                )
                .trim();
              for (const z of settings.zones)
                if (phrase.includes(z.toLowerCase())) {
                  p.set("zone", z);
                  phrase = phrase.replace(z.toLowerCase(), "");
                }
              phrase = phrase
                .replace("people", "person")
                .replace(/(truck|car|person)s/g, "$1")
                .trim();
              if (phrase) p.set(k, phrase);
            } else p.set(k, String(v));
          }
        const data = await api(path + "/frames?" + p);
        if (valid) results(data.items);
      }
    };
    fetchData().catch((e) => valid && fail(e.message));
    return () => {
      valid = false;
    };
  }, [page, run?.id, frames.length, query, done]);
  useEffect(() => {
    if (!play) return;
    const t = setInterval(
      () =>
        seek((x) => {
          if ((x ?? 0) >= frames.length - 1) {
            playing(false);
            return null;
          }
          return (x ?? 0) + 1;
        }),
      1000 / (speed * (video ? run?.progress?.sampleFPS || fps : 1)),
    );
    return () => clearInterval(t);
  }, [play, speed, frames.length]);
  const banner = error && (
    <p role="alert">
      {error} <button onClick={() => fail("")}>Dismiss</button>
    </p>
  );
  if (!run)
    return (
      <main>
        {banner || "Connecting to Sentinel…"}
        <button onClick={() => work(boot)}>Retry</button>
      </main>
    );
  const active = alerts.filter((a) => a.status !== "Resolved"),
    events = frames.flatMap((x) => x.events.map((e) => ({ e, t: x.tick })));
  const iconStats = [
    Layers,
    Target,
    Activity,
    ShieldAlert,
    BatteryCharging,
    Clock,
  ];
  const stats = [
    ["Frames", frames.length],
    [
      "Active tracks",
      latest?.objects.filter((o) => o.action !== "exits").length || 0,
    ],
    ["Events", events.length],
    ["Open incidents", active.length],
    ["Battery", latest?.battery != null ? latest.battery + "%" : "—"],
    ["Elapsed", Math.floor(latest?.seconds ?? latest?.tick ?? 0) + "s"],
  ];
  const select = (
    label: string,
    val: any,
    items: any[],
    handle: (x: string) => void,
  ) => (
    <select
      aria-label={label}
      value={val}
      onChange={(e) => handle(e.target.value)}
    >
      {items.map((x) => (
        <option key={x[0]} value={x[0]}>
          {x[1]}
        </option>
      ))}
    </select>
  );
  const scene = (label: string, val: string, on: (x: string) => void) =>
    select(
      label,
      val,
      scenarios
        .filter((s) => label !== "Experiment scenario" || s.id !== "custom")
        .map((s) => [s.id, s.title]),
      on,
    );
  const scenarioBox = scene("Patrol scenario", scenario, choose);
  const dwellBox = select(
    "Dwell threshold",
    dwell,
    [2, 3, 5, 6, 10, 30, 60, 120].map((n) => [n, "Dwell " + n + "s"]),
    (v) => threshold(+v),
  );
  const speedBox = select(
    "Playback speed",
    speed,
    [1, 2, 4, 8].map((n) => [n, n + "×"]),
    (v) => rate(+v),
  );
  const ref = (t: number) => (
    <button className="link" key={t} onClick={() => inspect(t)}>
      #{num(t)} · {fmt(frames[t])}
    </button>
  );
  const alter = (a: Alert, action: string) =>
    work(async () =>
      set(await api(path + "/alerts/" + a.id + "/" + action, {})),
    );
  const incident = (a: Alert, full = false) => (
    <section className="incident" key={a.id}>
      <div className="row">
        <strong>{a.rule}</strong>
        <small className={a.severity}>{a.severity}</small>
        <code className="push">{fmt(frames[a.triggerTick])}</code>
      </div>
      <p>{a.reason}</p>
      {full && (
        <>
          <p>
            {a.category} · {a.trackId} · {a.status} ·{" "}
            {a.endTick === null
              ? "Last observed"
              : "Condition ended at " + fmt(frames[a.endTick])}
          </p>
          <strong>{a.recommendation}</strong>
          <details>
            <summary>Inspect decision trace</summary>
            <p>
              Observed {frames[a.triggerTick].description} in{" "}
              {frames[a.triggerTick].location}. Context starts at{" "}
              {fmt(frames[a.startTick])}. {a.rule} matched at{" "}
              {fmt(frames[a.triggerTick])}. {a.reason} Stored incident #{a.id}{" "}
              in {short(run.id)}.
            </p>
            {frames
              .slice(a.startTick, a.triggerTick + 1)
              .map((x) => ref(x.tick))}
          </details>
        </>
      )}
      <div className="row">
        <button className="link" onClick={() => inspect(a.triggerTick)}>
          Evidence {num(a.triggerTick)} <ChevronRight />
        </button>
        {a.status === "Open" && (
          <button onClick={() => alter(a, "acknowledge")}>Acknowledge</button>
        )}
        {full && a.status !== "Resolved" && (
          <button onClick={() => alter(a, "resolve")}>Resolve</button>
        )}
      </div>
    </section>
  );
  const controls = (
    <div className="row">
      {scenarioBox}
      {dwellBox}
      {speedBox}
      <button
        className="primary"
        disabled={busy}
        onClick={() => work(() => launch())}
      >
        <RotateCcw />
        Replay
      </button>
    </div>
  );
  const question = (q: string) =>
    work(async () => {
      const d = await api(path + "/chat", { question: q, enhance });
      messages((h) => [...h, d]);
      type("");
    });
  const current = frames[detail ?? -1];
  const chosen = objects.find((x) => x.id === track) || objects[0];
  const exp = experiments[0];
  const recap = video
    ? Object.keys(run.visits).length +
      " tracker IDs across " +
      frames.length +
      " analyzed samples. IDs may fragment or switch. " +
      alerts.length +
      " rule alerts."
    : Object.keys(run.visits).length +
      " distinct tracks across " +
      frames.length +
      " frames, with " +
      alerts.length +
      " incidents and " +
      Object.values(run.visits as Record<string, number[]>).reduce(
        (n, x) => n + x.length,
        0,
      ) +
      " observed visits.";
  return (
    <>
      <aside className={mobile ? "show" : ""}>
        <div className="brand">
          <Scan /> SENTINEL <em>AI</em>
        </div>
        <p>Autonomous Drone Intelligence</p>
        {pages.map((p, i) => {
          const Icon = icons[i];
          return (
            <button
              key={p}
              className={page === i ? "active" : ""}
              onClick={() => nav(i)}
            >
              <Icon />
              {p}
              {i === 4 && active.length > 0 && (
                <small className="push">{active.length}</small>
              )}
            </button>
          );
        })}
        <footer>
          <em>● {online ? "Backend connected" : "Reconnecting"}</em>
          <p>
            {video ? detectorName + " · ByteTrack" : "Rule engine · Simulation"}
          </p>
          Sentinel v2.0
        </footer>
      </aside>
      <main>
        <header>
          <button className="hamb" onClick={() => menu(!mobile)}>
            <Menu />
          </button>
          <h1>{pages[page]}</h1>
          <div className="row push">
            {select(
              "Mission",
              run.id,
              missions.map((m) => [
                m.id,
                (demoName(m.demo) || title(m.scenario)) + " · " + short(m.id),
              ]),
              (v) =>
                work(async () => {
                  compare(undefined);
                  await open(await api("/runs/" + v));
                }),
            )}
            <small>{run.status.toUpperCase()}</small>
            <code>{clock.toISOString().slice(11, 19)} UTC</code>
            <button aria-label="Notifications" onClick={() => nav(4)}>
              <Bell />
            </button>
            <button className="primary" onClick={() => nav(1)}>
              <Plus />
              New mission
            </button>
          </div>
        </header>
        {banner}
        {notice && <p>{notice}</p>}
        {!online && <p role="alert">Connection interrupted. Retrying…</p>}
        {page === 0 && (
          <>
            <div className="stats">
              {stats.map(([label, value], i) => {
                const Icon = iconStats[i];
                return (
                  <article key={label}>
                    <Icon />
                    <span>{label}</span>
                    <strong>{value}</strong>
                  </article>
                );
              })}
            </div>
            {previous && done && (
              <article>
                Policy comparison · {previous.dwellSeconds}s →{" "}
                {run.dwellSeconds}s dwell · {previous.alerts.length} →{" "}
                {alerts.length} incidents
              </article>
            )}
            <div className="columns">
              <div>
                <article ref={screen} className="monitor">
                  <div className="bar">
                    <h2>
                      <Drone />
                      {demoName(run.progress?.demo) || title(run.scenarioId)}
                    </h2>
                    <small>{video ? "VIDEO" : "SIMULATION"}</small>
                    {video && f?.simulated && (
                      <small>SIMULATED TELEMETRY</small>
                    )}
                    <button
                      className="push"
                      aria-label="Fullscreen"
                      onClick={() =>
                        document.fullscreenElement
                          ? document.exitFullscreen()
                          : screen.current?.requestFullscreen()
                      }
                    >
                      <Maximize />
                    </button>
                  </div>
                  {f ? (
                    <>
                      <div className="scene">
                        <View f={f} />
                        <code>
                          {video
                            ? "Video +" +
                              f.seconds?.toFixed(2) +
                              "s · source #" +
                              f.sourceFrame
                            : "D01 / " +
                              short(run.id) +
                              " · " +
                              fmt(f) +
                              " UTC"}{" "}
                          · {f.altitudeM ?? "—"} m
                        </code>
                      </div>
                      <div className="row pad">
                        <b>Frame {num(f.tick)}</b>
                        {video && (
                          <button onClick={() => inspect(f.tick)}>
                            Inspect
                          </button>
                        )}
                        {video && f.objects.length > 4
                          ? f.objects.length +
                            " tracked objects · inspect frame for details"
                          : f.description}
                        {selected !== null && (
                          <button onClick={() => seek(null)}>Latest</button>
                        )}
                      </div>
                      <div className="row pad">
                        {!video && !done ? (
                          <button
                            disabled={busy}
                            onClick={() =>
                              work(async () =>
                                set(
                                  await api(path + "/control", {
                                    action: running ? "pause" : "resume",
                                  }),
                                ),
                              )
                            }
                          >
                            {running ? <Pause /> : <Play />}
                            {running ? "Pause" : "Resume"}
                          </button>
                        ) : (
                          <button
                            onClick={() => {
                              if (selected === null) seek(0);
                              playing(!play);
                            }}
                          >
                            {play ? "Pause" : "Play"}
                          </button>
                        )}
                        <input
                          aria-label="Timeline"
                          type="range"
                          min={0}
                          max={run.duration - 1}
                          value={f.tick}
                          onChange={(e) =>
                            seek(Math.min(frames.length - 1, +e.target.value))
                          }
                        />
                        <code>
                          {f.tick + 1}/{run.duration}
                        </code>
                      </div>
                    </>
                  ) : (
                    <p>{run.error || "Processing video…"}</p>
                  )}
                  {video ? (
                    <div className="row pad">
                      {run.error && <p role="alert">{run.error}</p>}
                      {speedBox} {run.progress.sourceFrames} source frames ·{" "}
                      {frames.length} sampled ·{" "}
                      {!f
                        ? "Reading source"
                        : f.simulated
                          ? "SIMULATED telemetry"
                          : "User-provided telemetry"}
                      {run.progress.demo && (
                        <span>
                          SDD · CC BY-NC-SA 3.0 · {detectorName} ·{" "}
                          {run.progress.sampleFPS} FPS
                        </span>
                      )}
                    </div>
                  ) : (
                    controls
                  )}
                </article>
                <article>
                  <h2>
                    <Activity />
                    Event timeline
                  </h2>
                  {events
                    .slice()
                    .reverse()
                    .map(({ e, t }, i) => (
                      <div className="row" key={i}>
                        {ref(t)} {e}
                      </div>
                    ))}
                  {!events.length && <p>Waiting for events</p>}
                </article>
                <article>
                  <h2>Recent observations</h2>
                  {hits.map((x) => (
                    <div className="row" key={x.tick}>
                      {ref(x.tick)} {x.description}
                    </div>
                  ))}
                  <button onClick={() => nav(2)}>
                    Explore frames <ArrowRight />
                  </button>
                </article>
              </div>
              <div>
                {f && (
                  <article>
                    <div className="bar">
                      <h2>
                        <RadioTower />
                        Telemetry
                      </h2>
                      <a
                        className="push"
                        href={
                          path.startsWith("/runs")
                            ? "/api/v1" + path + "/telemetry.csv"
                            : undefined
                        }
                        download
                      >
                        CSV
                      </a>
                      <small>{f.connection}</small>
                    </div>
                    <div className="sensors">
                      {Object.entries({
                        Zone: f.location,
                        "Last sample": video
                          ? "+" + f.seconds?.toFixed(2) + "s"
                          : fmt(f),
                        Speed: f.speed == null ? "—" : f.speed + " m/s",
                        Heading: f.heading == null ? "—" : f.heading + "°",
                        GPS: f.gps || "—",
                        Link: f.connection,
                        Battery: (f.battery ?? "—") + "%",
                        Altitude: (f.altitudeM ?? "—") + " m",
                      }).map(([k, v]) => (
                        <div key={k}>
                          {k}
                          <b>{v}</b>
                          {["Battery", "Altitude"].includes(k) && (
                            <Chart
                              values={frames.map(
                                (x) =>
                                  (k === "Battery" ? x.battery : x.altitudeM) ||
                                  0,
                              )}
                            />
                          )}
                        </div>
                      ))}
                    </div>
                  </article>
                )}
                <article>
                  <h2>
                    <ShieldAlert />
                    Incident queue <small>{active.length}</small>
                  </h2>
                  {active
                    .slice()
                    .reverse()
                    .map((a) => incident(a))}
                  {!active.length && <p>No unresolved incidents.</p>}
                  <button onClick={() => nav(4)}>
                    Incident Center <ChevronRight />
                  </button>
                </article>
                <article>
                  <h2>Mission summary</h2>
                  {video && (
                    <p>
                      Track IDs and classes are estimates. Inspect source frames
                      before acting on any alerts.{" "}
                      {f?.simulated ? "Flight readings are simulated." : ""}
                    </p>
                  )}
                  <p>{recap}</p>
                  {Object.entries(run.counts as Record<string, number>).map(
                    ([k, v]) => (
                      <div key={k} className="row">
                        {k}
                        <progress
                          max={Math.max(
                            1,
                            ...Object.values(
                              run.counts as Record<string, number>,
                            ),
                          )}
                          value={v}
                        />
                        {v}
                      </div>
                    ),
                  )}
                  <p>Objects per frame</p>
                  <Chart values={frames.map((x) => x.objects.length)} />
                  <button onClick={() => nav(5)}>
                    Ask Sentinel <ArrowRight />
                  </button>
                </article>
              </div>
            </div>
          </>
        )}
        {page === 1 && (
          <>
            <article>
              <h2>Start a simulation</h2>
              <p>
                Choose a scenario, gate threshold and playback speed. Replay
                creates a new mission.
              </p>
              {controls}
              {scenario === "custom" && (
                <>
                  <p>
                    One JSON item per second. Use Clear or ID, optional
                    attributes, class and action. Separate multiple observations
                    with |.
                  </p>
                  <textarea
                    value={custom}
                    onChange={(e) => edit(e.target.value)}
                  />
                </>
              )}
            </article>
            <article>
              <h2>Aerial demo missions</h2>
              {!!settings.aerialResults?.length && (
                <details>
                  <summary>
                    Measured results · 2 FPS, four tiles, IoU 0.50
                  </summary>
                  <Table
                    rows={settings.aerialResults.map((d: Data) => ({
                      Clip: d.clip,
                      Detector:
                        d.model === "visdrone" ? "YOLO11n" : "YOLOX Tiny",
                      Samples: d.samples,
                      VehicleF1: d.metrics.vehicle.f1,
                      PersonF1: d.metrics.person.f1,
                      Milliseconds: d.msPerSample,
                    }))}
                  />
                  <p>
                    Saved local run on these three excerpts. Scores are before
                    tracking and exclude decoding. This table does not change
                    with current settings.
                  </p>
                </details>
              )}
              <p>
                Boxes are model estimates. Person localization was unreliable on
                these overhead views. Verify all alerts against the footage.
              </p>
              <p>
                Local noncommercial research ·{" "}
                <a href="https://cvgl.stanford.edu/projects/uav_data/">
                  Stanford Drone Dataset
                </a>{" "}
                · Robicquet et al. (2016) ·{" "}
                <a href="https://creativecommons.org/licenses/by-nc-sa/3.0/">
                  CC BY-NC-SA 3.0
                </a>
                . Trimmed clips with simulated telemetry. Detections run locally
                on selection.
              </p>
              <div className="row">
                {select(
                  "Video model",
                  model,
                  [
                    ["yolox", "General · YOLOX Tiny"],
                    ...(settings.aerialModel
                      ? [["visdrone", "Aerial · YOLO11n"]]
                      : []),
                  ],
                  pickModel,
                )}
                <button onClick={() => tile(!tiled)}>
                  {tiled ? "2 × 2 tiles" : "Whole frame"}
                </button>
                <span>Demo settings · 2 FPS · 0.20 confidence · ByteTrack</span>
              </div>
              <div className="cards">
                {settings.demos?.map((d: Data) => (
                  <button
                    key={d.id}
                    disabled={busy || !settings.video || !d.ready}
                    onClick={() =>
                      work(async () => {
                        compare(undefined);
                        await open(
                          await api("/demos/" + d.id, {
                            model,
                            tiles: tiled ? 2 : 1,
                          }),
                        );
                      })
                    }
                  >
                    {d.ready && settings.video && (
                      <img
                        src={"/api/v1/demos/" + d.id + "/preview"}
                        alt={d.title}
                      />
                    )}
                    <strong>{d.title}</strong>
                    <span>
                      {d.source} ·{" "}
                      {settings.video && d.ready
                        ? "Analyze clip"
                        : "Requires local media and model"}
                    </span>
                  </button>
                ))}
              </div>
            </article>
            <article>
              <h2>
                Analyze your video ·{" "}
                {model === "visdrone" ? "VisDrone YOLO11n" : "YOLOX Tiny"} +
                ByteTrack
              </h2>
              {settings.video ? (
                <>
                  <p>
                    MP4, MOV or AVI · {settings.videoLimit / 1000000} MB maximum
                    · 120 seconds · first 120 samples. Tracking IDs are
                    estimates. No persistent identity inference.
                  </p>
                  <div className="row">
                    <input type="file" accept=".mp4,.mov,.avi" ref={file} />
                    <label>
                      FPS{" "}
                      <input
                        type="number"
                        min="1"
                        max="10"
                        value={fps}
                        onChange={(e) => sample(+e.target.value)}
                      />
                    </label>
                    <label>
                      Confidence{" "}
                      <input
                        type="number"
                        step=".05"
                        min=".15"
                        max=".95"
                        value={confidence}
                        onChange={(e) => prob(+e.target.value)}
                      />
                    </label>
                  </div>
                  <details>
                    <summary>
                      Optional telemetry JSON · otherwise simulated
                    </summary>
                    <p>
                      Ordered readings with seconds, location, altitudeM and
                      battery.
                    </p>
                    <textarea
                      value={readings}
                      onChange={(e) => tele(e.target.value)}
                    />
                  </details>
                  <button
                    disabled={busy}
                    className="primary"
                    onClick={() =>
                      work(async () => {
                        const src = file.current?.files?.[0];
                        if (!src) throw Error("Choose a video first");
                        if (src.size > settings.videoLimit)
                          throw Error(
                            "Video exceeds the " +
                              settings.videoLimit / 1000000 +
                              " MB limit. Choose a smaller clip.",
                          );
                        const b = new FormData();
                        b.append("file", src);
                        b.append("model", model);
                        b.append("tiles", tiled ? "2" : "1");
                        b.append("fps", String(fps));
                        b.append("confidence", String(confidence));
                        b.append("readings", readings);
                        compare(undefined);
                        await open(await api("/video", b));
                      })
                    }
                  >
                    {busy ? "Uploading…" : "Analyze video"}
                  </button>
                </>
              ) : (
                <p>
                  Local model unavailable on this host. Simulation remains
                  enabled.
                </p>
              )}
            </article>
            <article>
              <h2>Mission history</h2>
              <Table
                rows={missions.map((m) => ({
                  Mission:
                    (demoName(m.demo) || title(m.scenario)) +
                    " · " +
                    short(m.id),
                  Created: new Date(m.created * 1000).toLocaleString(),
                  State: m.status,
                  Frames: m.frames,
                  Alerts: m.alerts,
                  Actions: (
                    <div className="row">
                      <button
                        onClick={() =>
                          work(async () => {
                            compare(undefined);
                            await open(await api("/runs/" + m.id));
                          })
                        }
                      >
                        Open
                      </button>
                      <button
                        onClick={() =>
                          work(async () => {
                            if (
                              !confirm("Delete this mission and its evidence?")
                            )
                              return;
                            await api("/runs/" + m.id, undefined, "DELETE");
                            if (m.id === run.id) await boot();
                            else list(await api("/runs"));
                          })
                        }
                      >
                        Delete
                      </button>
                    </div>
                  ),
                }))}
              />
            </article>
          </>
        )}
        {page === 2 && (
          <article>
            <div className="bar">
              <h2>
                Search indexed frames {video ? "· elapsed time" : "· UTC"}
              </h2>
              <button onClick={() => tiles(!grid)}>
                {grid ? "Table" : "Grid"}
              </button>
            </div>
            <div className="row">
              {["keyword", "track", "event", "from", "to"].map((k) => (
                <label key={k}>
                  {k}
                  {k === "to" ? " (exclusive)" : ""}
                  <input
                    type={["from", "to"].includes(k) ? "time" : "text"}
                    step="1"
                    placeholder={k === "keyword" ? "Trucks near main gate" : k}
                    value={query[k] || ""}
                    onChange={(e) =>
                      change({ ...query, offset: 0, [k]: e.target.value })
                    }
                  />
                </label>
              ))}
              {Object.entries({
                object: [
                  "truck",
                  "car",
                  "person",
                  "bus",
                  "bicycle",
                  "motorcycle",
                ],
                zone: [
                  ...settings.zones,
                  "Video view",
                  ...settings.demos.map((d: Data) => d.title),
                ],
                severity: severities,
                order: ["asc", "desc"],
              }).map(([k, values]) => (
                <label key={k}>
                  {k}
                  {select(
                    k,
                    query[k] || "",
                    [["", "All"], ...values.map((v) => [v, v])],
                    (v) => change({ ...query, offset: 0, [k]: v }),
                  )}
                </label>
              ))}
              <button onClick={() => change({})}>Clear</button>
            </div>
            {grid ? (
              <div className="cards">
                {hits.map((x) => (
                  <button key={x.tick} onClick={() => inspect(x.tick)}>
                    <View f={x} />
                    <b>
                      {fmt(x)} · {x.location}
                    </b>
                    {x.description}
                    <small>{x.events.join(" · ")}</small>
                  </button>
                ))}
              </div>
            ) : (
              <Table
                rows={hits.map((x) => ({
                  Time: ref(x.tick),
                  Zone: x.location,
                  Altitude: x.altitudeM,
                  Observation: x.description,
                  Events: x.events.join(", "),
                }))}
              />
            )}
            <div className="row">
              <button
                disabled={!query.offset}
                onClick={() => change({ ...query, offset: query.offset - 12 })}
              >
                Previous
              </button>
              Page {1 + (query.offset || 0) / 12}
              <button
                disabled={hits.length < 12}
                onClick={() =>
                  change({ ...query, offset: (query.offset || 0) + 12 })
                }
              >
                Next
              </button>
            </div>
          </article>
        )}
        {page === 3 && (
          <>
            <article>
              <h2>Track history · {objects.length} distinct IDs</h2>
              <Table
                rows={objects.map((o) => ({
                  ID: <button onClick={() => selectTrack(o.id)}>{o.id}</button>,
                  Class: o.kind,
                  First: fmt(frames[o.frames[0]]),
                  Last: fmt(frames[o.frames.at(-1)]),
                  Duration: o.seconds.toFixed(1) + "s",
                  LastZone: frames[o.frames.at(-1)]?.location,
                  Entries: o.entries.length,
                  Exits: o.exits.length,
                  Evidence: o.frames.length,
                }))}
              />
            </article>
            {chosen && (
              <article>
                <h2>
                  {chosen.id} · {chosen.kind}
                </h2>
                <p>
                  {chosen.zones.join(" → ")} · {chosen.gaps} observation gaps ·{" "}
                  {video
                    ? "Estimated association. Identity uncertain."
                    : "Synthetic tracking ID. No real identity claim."}
                </p>
                {chosen.frames.map((t: number) => ref(t))}
                <p>
                  {chosen.confidence
                    .map((c: number) => Math.round(c * 100) + "%")
                    .join(" · ")}
                </p>
                {alerts
                  .filter((a) => a.trackId === chosen.id)
                  .map((a) => incident(a, true))}
              </article>
            )}
          </>
        )}
        {page === 4 && (
          <article>
            <div className="bar">
              <h2>
                {alerts.length} incidents · {active.length} unresolved
              </h2>
            </div>
            <div className="row">
              <input
                placeholder="Search incidents"
                value={filter.search || ""}
                onChange={(e) =>
                  filterBy({ ...filter, search: e.target.value })
                }
              />
              {Object.entries({
                severity: severities,
                status: ["Open", "Acknowledged", "Resolved"],
              }).map(([k, v]) =>
                select(
                  k,
                  filter[k] || "",
                  [["", "All " + k], ...v.map((x) => [x, x])],
                  (x) => filterBy({ ...filter, [k]: x }),
                ),
              )}
            </div>
            {alerts
              .filter(
                (a) =>
                  (!filter.severity || a.severity === filter.severity) &&
                  (!filter.status || a.status === filter.status) &&
                  (a.rule + a.reason)
                    .toLowerCase()
                    .includes((filter.search || "").toLowerCase()),
              )
              .map((a) => incident(a, true))}
            {!alerts.length && <p>No incidents recorded yet.</p>}
          </article>
        )}
        {page === 5 && (
          <div className="columns">
            <article>
              <div className="bar">
                <h2>
                  <MessageSquareText />
                  Sentinel Analyst
                </h2>
                <button
                  className="push"
                  onClick={() =>
                    work(async () =>
                      messages(await api(path + "/chat", undefined, "DELETE")),
                    )
                  }
                >
                  Clear conversation
                </button>
              </div>
              <p>
                Mission-specific retrieval ·{" "}
                {enhance ? "Optional Gemini draft" : "Local rules"}
              </p>
              {history.map((m, i) => (
                <section className="incident" key={i}>
                  <strong>{m.question}</strong>
                  <p>{m.text}</p>
                  {m.draft && <p>Model draft · {m.draft}</p>}
                  {m.refs.map(ref)}
                </section>
              ))}
              <form
                className="row"
                onSubmit={(e) => {
                  e.preventDefault();
                  if (input.trim()) question(input);
                }}
              >
                <input
                  required
                  placeholder="Ask about this patrol"
                  value={input}
                  onChange={(e) => type(e.target.value)}
                />
                <button disabled={busy} className="primary">
                  Ask
                </button>
              </form>
              {settings.gemini && (
                <label>
                  <input
                    type="checkbox"
                    checked={enhance}
                    onChange={(e) => ai(e.target.checked)}
                  />
                  Send factual recap to Gemini for a draft
                </label>
              )}
              {questions.map((q) => (
                <button key={q} className="suggest" onClick={() => question(q)}>
                  {q}
                </button>
              ))}
            </article>
            <article>
              <h2>Evidence context</h2>
              <a
                href={"/api/v1" + path + "/report"}
                download="incident-report.json"
              >
                Download incident report
              </a>
              <p>{recap}</p>
              {alerts.map((a) => incident(a))}
            </article>
          </div>
        )}
        {page === 6 && (
          <>
            <article>
              <h2>
                <FlaskConical />
                Run a comparison
              </h2>
              <p>
                Compare frame flags with tracked visits, episode thresholds,
                event sampling and text retrieval. No camera accuracy is
                inferred.
              </p>
              <div className="row">
                {scene("Experiment scenario", params.scenario, (v) =>
                  options({ ...params, scenario: v }),
                )}
                {["dwell", "cooldown"].map((k) => (
                  <label key={k}>
                    {k} (s)
                    <input
                      type="number"
                      value={params[k]}
                      onChange={(e) =>
                        options({ ...params, [k]: +e.target.value })
                      }
                    />
                  </label>
                ))}
                {select(
                  "Sampling",
                  params.fps,
                  [1, 5, 10].map((v) => [v, v + " FPS"]),
                  (v) => options({ ...params, fps: +v }),
                )}
                {select(
                  "Search",
                  params.method,
                  ["SQL", "Scan", "FTS5"].map((v) => [v, v]),
                  (v) => options({ ...params, method: v }),
                )}
                {select(
                  "Mode",
                  String(params.stateful),
                  [
                    ["true", "Stateful"],
                    ["false", "Frame only"],
                  ],
                  (v) => options({ ...params, stateful: v === "true" }),
                )}
                <button
                  className="primary"
                  disabled={busy || params.scenario === "custom"}
                  onClick={() =>
                    work(async () => {
                      const result = await api("/experiments", params);
                      bench([result, ...experiments.slice(0, 9)]);
                    })
                  }
                >
                  Run experiment
                </button>
              </div>
            </article>
            {!exp ? (
              <article>
                No measurements yet. Run an experiment to populate this lab.
              </article>
            ) : (
              <>
                <article>
                  <div className="bar">
                    <h2>
                      {title(exp.config.scenario)} ·{" "}
                      {exp.config.stateful ? "Stateful" : "Frame only"}
                    </h2>
                    <a
                      download="experiment.json"
                      href={
                        "data:application/json;charset=utf-8," +
                        encodeURIComponent(JSON.stringify(exp, null, 2))
                      }
                    >
                      Export JSON
                    </a>
                  </div>
                  <p>
                    {exp.observations} observations → {exp.visits} visits ·
                    expected {exp.expected} · {exp.alerts} rule alerts ·{" "}
                    {exp.latencyMs} ms reducer time · {exp.framesPerSec}{" "}
                    frames/s excluding storage
                  </p>
                  <Table
                    rows={experiments.map((e) => ({
                      Scenario: e.config.scenario,
                      Mode: e.config.stateful ? "Stateful" : "Frame",
                      Count: e.config.stateful ? e.visits : e.observations,
                      Expected: e.expected,
                      Error: Math.abs(
                        (e.config.stateful ? e.visits : e.observations) -
                          e.expected,
                      ),
                      FPS: e.config.fps,
                      Missed: e.sampling.find(
                        (x: Data) => x.fps === e.config.fps,
                      ).missed,
                      Search: e.config.method,
                      MedianMs: e.search.find(
                        (x: Data) =>
                          x.rows === 10000 && x.method === e.config.method,
                      ).ms,
                    }))}
                  />
                </article>
                <article>
                  <h2>Threshold sensitivity & deduplication</h2>
                  <p>
                    Five scripted stays · positive label from 60 seconds. Flags
                    count qualifying frames. Episodes count a continuous stay
                    once.
                  </p>
                  {exp.thresholds.map((r: Data) => (
                    <div key={r.seconds} className="row">
                      {r.seconds}s <progress max={5} value={r.tp} />
                      {r.tp} true positives
                    </div>
                  ))}
                  <Table rows={exp.thresholds} />
                </article>
                <article>
                  <h2>Sampling · four synthetic intervals</h2>
                  <Table rows={exp.sampling} />
                  <p>
                    Short events between samples can be missed. This measures
                    interval coverage only.
                  </p>
                </article>
                <article>
                  <h2>Search and scaling · 15 queries per method</h2>
                  <Table rows={exp.search} />
                  <p>
                    In-memory SQLite. Each batch writes both indexes. Exact
                    means every expected truck row was returned.
                  </p>
                </article>
              </>
            )}
          </>
        )}
        {page === 7 && (
          <>
            <article>
              <h2>Processing services</h2>
              <p>
                Backend {online ? "online" : "reconnecting"} ·{" "}
                {settings.database} · SSE updates · Gemini{" "}
                {settings.gemini ? "configured" : "off"} · semantic retrieval
                off
              </p>
              <p>
                Simulation enabled ·{" "}
                {settings.video
                  ? "YOLOX Tiny + ByteTrack available locally"
                  : "Video worker disabled"}{" "}
                · {fps} FPS sampling · confidence {confidence}
              </p>
              <p>Property zones · {settings.zones.join(" / ")}</p>
            </article>
            <article>
              <h2>Rules for new missions</h2>
              <p>
                Prototype thresholds. Named access and re-entry scenarios also
                activate their specific rules.
              </p>
              <div className="row">
                {Object.entries(policy).map(([k, v]) => (
                  <label key={k}>
                    {k}{" "}
                    {["low", "critical"].includes(k)
                      ? "%"
                      : k === "ceiling"
                        ? "m"
                        : ["timeout", "cooldown"].includes(k)
                          ? "s"
                          : ""}
                    {typeof v === "boolean" ? (
                      <input
                        type="checkbox"
                        checked={v}
                        onChange={(e) =>
                          rules({ ...policy, [k]: e.target.checked })
                        }
                      />
                    ) : (
                      <input
                        type="number"
                        value={v}
                        onChange={(e) =>
                          rules({ ...policy, [k]: +e.target.value })
                        }
                      />
                    )}
                  </label>
                ))}
              </div>
              <button
                className="primary"
                onClick={() =>
                  work(async () => {
                    rules(await api("/settings", policy, "PUT"));
                    notify("Saved for subsequent missions.");
                  })
                }
              >
                Save settings
              </button>
            </article>
          </>
        )}
        {current && (
          <div className="shade" onClick={() => inspect(null)}>
            <article role="dialog" onClick={(e) => e.stopPropagation()}>
              <div className="bar">
                <h2>
                  Frame {num(current.tick)} ·{" "}
                  {current.image
                    ? "+" + current.seconds?.toFixed(2) + " s"
                    : fmt(current) + " UTC"}
                </h2>
                <button className="push" onClick={() => inspect(null)}>
                  <X />
                  Close
                </button>
              </div>
              <View f={current} />
              <p>
                {current.description} · {current.location} ·{" "}
                {current.altitudeM ?? "—"} m · {current.battery ?? "—"}% ·{" "}
                {current.connection}
              </p>
              {current.objects.map((o) => (
                <button
                  key={o.trackId}
                  onClick={() => {
                    selectTrack(o.trackId);
                    nav(3);
                  }}
                >
                  {o.trackId} · {o.kind}{" "}
                  {o.confidence && Math.round(o.confidence * 100) + "%"}
                </button>
              ))}
              <p>{current.events.join(" / ")}</p>
              {alerts
                .filter(
                  (a) =>
                    a.startTick <= current.tick &&
                    a.triggerTick >= current.tick,
                )
                .map((a) => (
                  <p key={a.id}>
                    {a.rule} · {a.reason} {a.recommendation}
                  </p>
                ))}
              <div className="row">
                <button
                  disabled={!current.tick}
                  onClick={() => inspect(current.tick - 1)}
                >
                  Previous
                </button>
                <button
                  disabled={current === latest}
                  onClick={() => inspect(current.tick + 1)}
                >
                  Next
                </button>
              </div>
            </article>
          </div>
        )}
      </main>
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
