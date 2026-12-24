"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { Credit, GridData } from "./types";

const T = 128; // atlas tile size
const COLS = 16; // atlas columns
const MAX = 220;
const DETAIL = 20; // below this tile size, draw the pre-rendered overview

type Cell = { r: number; c: number };
type View = { x: number; y: number; z: number }; // x,y = grid pixels scrolled off the top-left

const load = (src: string) =>
  new Promise<HTMLImageElement>((ok, no) => {
    const i = new Image();
    i.onload = () => ok(i);
    i.onerror = no;
    i.src = src;
  });

function CreditLine({ of, label }: { of: Credit; label?: string }) {
  return (
    <p className="credit">
      {label && <b>{label}: </b>}
      Photo by {of.artist},{" "}
      {of.licenseUrl ? (
        <a href={of.licenseUrl} target="_blank" rel="noreferrer">{of.license}</a>
      ) : (
        of.license
      )}
      . <a href={of.source} target="_blank" rel="noreferrer">Original</a>
    </p>
  );
}

export default function Grid({ data }: { data: GridData }) {
  const { breeds, mixes, start } = data;
  const N = breeds.length;
  const byPair = useMemo(() => {
    const m = new Map<number, number>();
    mixes.forEach((x, i) => {
      m.set(x.a * N + x.b, i);
      m.set(x.b * N + x.a, i);
    });
    return m;
  }, [mixes, N]);

  const canvas = useRef<HTMLCanvasElement>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const view = useRef<View>({ x: 0, y: 0, z: 84 });
  const hover = useRef<Cell | null>(null);
  const art = useRef<{ breeds: HTMLImageElement; mixes: HTMLImageElement; overview: HTMLImageElement; halves: HTMLImageElement; mirrored: HTMLCanvasElement } | null>(null);
  const frame = useRef(0);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [open, setOpen] = useState<Cell | null>(null);
  const [first, setFirst] = useState("");
  const [second, setSecond] = useState("");

  const box = () => {
    const el = canvas.current!;
    const w = el.clientWidth, h = el.clientHeight, small = w < 640;
    return { w, h, left: small ? 92 : 206, top: small ? 92 : 150 };
  };
  const minZoom = useCallback(() => {
    const b = box();
    return Math.max(2, Math.min(b.w - b.left, b.h - b.top) / N);
  }, [N]);
  const clamp = useCallback(() => {
    const v = view.current, b = box();
    v.z = Math.min(MAX, Math.max(minZoom(), v.z));
    // when the whole grid fits, centre it; otherwise keep its edges against the viewport
    const hold = (at: number, room: number) => (room >= 0 ? -room / 2 : Math.max(0, Math.min(-room, at)));
    v.x = hold(v.x, b.w - b.left - N * v.z);
    v.y = hold(v.y, b.h - b.top - N * v.z);
  }, [N, minZoom]);

  const draw = useCallback(() => {
    const el = canvas.current, a = art.current;
    if (!el || !a) return;
    const { w, h, left, top } = box();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (el.width !== Math.round(w * dpr) || el.height !== Math.round(h * dpr)) {
      el.width = Math.round(w * dpr);
      el.height = Math.round(h * dpr);
    }
    const g = el.getContext("2d")!;
    const { x, y, z } = view.current;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.fillStyle = "#16211c";
    g.fillRect(0, 0, w, h);
    const c0 = Math.max(0, Math.floor(x / z)), c1 = Math.min(N, Math.ceil((x + w - left) / z));
    const r0 = Math.max(0, Math.floor(y / z)), r1 = Math.min(N, Math.ceil((y + h - top) / z));

    g.save();
    g.beginPath();
    g.rect(left, top, w - left, h - top);
    g.clip();
    if (z < DETAIL) {
      g.imageSmoothingQuality = "high";
      g.drawImage(a.overview, left - x, top - y, N * z, N * z);
    } else {
      // snap edges to device pixels so neighbouring tiles never show seams
      const px = (n: number) => Math.round(n * dpr) / dpr;
      // part: 0..1 span of the cell's width this image fills
      const put = (img: CanvasImageSource, i: number, c: number, r: number, from = 0, to = 1) => {
        const sw = T * (to - from);
        const X = px(left + (c + from) * z - x), Y = px(top + r * z - y);
        g.drawImage(img, (i % COLS) * sw, Math.floor(i / COLS) * T, sw, T, X, Y, px(left + (c + to) * z - x) - X, px(top + (r + 1) * z - y) - Y);
      };
      for (let r = r0; r < r1; r++)
        for (let c = c0; c < c1; c++) {
          const m = byPair.get(r * N + c);
          if (m !== undefined) put(a.mixes, m, c, r);
          else if (r === c) put(a.breeds, c, c, r);
          else {
            put(a.halves, r, c, r, 0, 0.5);
            put(a.mirrored, c, c, r, 0.5, 1);
          }
        }
    }
    const hv = hover.current;
    if (hv) {
      g.strokeStyle = "#dcec52";
      g.lineWidth = 3;
      g.strokeRect(left + hv.c * z - x + 1.5, top + hv.r * z - y + 1.5, Math.max(4, z - 3), Math.max(4, z - 3));
    }
    g.restore();

    // breed names along both edges
    const fs = w < 640 ? 11 : 13;
    const family = getComputedStyle(el).fontFamily;
    g.textBaseline = "middle";
    const fit = (s: string, max: number) => {
      if (g.measureText(s).width <= max) return s;
      while (s.length > 1 && g.measureText(s + "…").width > max) s = s.slice(0, -1);
      return s.trimEnd() + "…";
    };
    const label = (i: number, side: "row" | "col", on: boolean) => {
      g.font = `${on ? 700 : 500} ${fs}px ${family}`;
      g.fillStyle = on ? "#dcec52" : "#e9efe9";
      if (side === "row") {
        g.textAlign = "right";
        g.fillText(fit(breeds[i].name, left - 18), left - 9, top + (i + 0.5) * z - y);
      } else {
        g.save();
        g.translate(left + (i + 0.5) * z - x, top - 9);
        g.rotate(-Math.PI / 2);
        g.textAlign = "left";
        g.fillText(fit(breeds[i].name, top - 18), 0, 0);
        g.restore();
      }
    };
    const every = z >= fs + 4;
    g.save();
    g.beginPath();
    g.rect(0, top, left, h - top);
    g.clip();
    if (every) for (let r = r0; r < r1; r++) label(r, "row", hv?.r === r);
    else if (hv) label(hv.r, "row", true);
    g.restore();
    g.save();
    g.beginPath();
    g.rect(left, 0, w - left, top);
    g.clip();
    if (every) for (let c = c0; c < c1; c++) label(c, "col", hv?.c === c);
    else if (hv) label(hv.c, "col", true);
    g.restore();
  }, [N, breeds, byPair]);

  const redraw = useCallback(() => {
    cancelAnimationFrame(frame.current);
    frame.current = requestAnimationFrame(draw);
  }, [draw]);

  const zoomAt = useCallback((factor: number, px?: number, py?: number) => {
    const v = view.current, b = box();
    const ax = Math.max(0, (px ?? b.left + (b.w - b.left) / 2) - b.left);
    const ay = Math.max(0, (py ?? b.top + (b.h - b.top) / 2) - b.top);
    const z = Math.min(MAX, Math.max(minZoom(), v.z * factor));
    v.x = ((v.x + ax) / v.z) * z - ax;
    v.y = ((v.y + ay) / v.z) * z - ay;
    v.z = z;
    clamp();
    redraw();
  }, [clamp, minZoom, redraw]);

  const center = useCallback((row: number, col: number, z: number) => {
    const b = box();
    view.current = { z, x: col * z - (b.w - b.left) / 2, y: row * z - (b.h - b.top) / 2 };
    clamp();
    redraw();
  }, [clamp, redraw]);

  const show = useCallback((cell: Cell, move = false) => {
    if (move) {
      hover.current = cell;
      center(cell.r + 0.5, cell.c + 0.5, Math.max(view.current.z, 96));
    }
    setOpen(cell);
    history.replaceState(null, "", `#${breeds[cell.r].slug}+${breeds[cell.c].slug}`);
  }, [breeds, center]);

  useEffect(() => {
    let live = true;
    Promise.all([load("/breeds.webp"), load("/mixes.webp"), load("/overview.webp"), load("/halves.webp"), document.fonts.ready])
      .then(([b, m, overview, halves]) => {
        if (!live) return;
        // the same half-tiles flipped, so the second parent faces the other way
        const mirrored = document.createElement("canvas");
        mirrored.width = halves.width;
        mirrored.height = halves.height;
        const g = mirrored.getContext("2d")!;
        const w = T / 2;
        for (let i = 0; i < N; i++) {
          const X = (i % COLS) * w, Y = Math.floor(i / COLS) * T;
          g.setTransform(-1, 0, 0, 1, X + w, 0);
          g.drawImage(halves, X, Y, w, T, 0, Y, w, T);
        }
        art.current = { breeds: b, mixes: m, overview, halves, mirrored };
        setStatus("ready");
        center(start.row, start.col, box().w < 640 ? 72 : 96);
        const [p, q] = decodeURIComponent(location.hash.slice(1)).split("+");
        const r = breeds.findIndex((x) => x.slug === p), c = breeds.findIndex((x) => x.slug === q);
        if (r >= 0 && c >= 0) show({ r, c }, true);
      })
      .catch(() => live && setStatus("error"));
    return () => { live = false; };
  }, [N, breeds, center, show, start]);

  useEffect(() => {
    const el = canvas.current!;
    const points = new Map<number, { x: number; y: number }>();
    let moved = 0;
    const at = (e: PointerEvent | WheelEvent) => {
      const b = el.getBoundingClientRect();
      return { x: e.clientX - b.left, y: e.clientY - b.top };
    };
    const cellAt = (p: { x: number; y: number }): Cell | null => {
      const b = box(), v = view.current;
      if (p.x < b.left || p.y < b.top) return null;
      const c = Math.floor((p.x - b.left + v.x) / v.z), r = Math.floor((p.y - b.top + v.y) / v.z);
      return r >= 0 && c >= 0 && r < N && c < N ? { r, c } : null;
    };
    const down = (e: PointerEvent) => {
      if (!points.size) moved = 0;
      points.set(e.pointerId, at(e));
      el.setPointerCapture(e.pointerId);
    };
    const move = (e: PointerEvent) => {
      const p = at(e), old = points.get(e.pointerId);
      if (old) {
        moved += Math.abs(p.x - old.x) + Math.abs(p.y - old.y);
        const other = [...points].find(([id]) => id !== e.pointerId)?.[1];
        view.current.x -= (p.x - old.x) / points.size;
        view.current.y -= (p.y - old.y) / points.size;
        points.set(e.pointerId, p);
        if (other) {
          const d = (q: { x: number; y: number }) => Math.max(1, Math.hypot(q.x - other.x, q.y - other.y));
          zoomAt(d(p) / d(old), (p.x + other.x) / 2, (p.y + other.y) / 2);
        }
        clamp();
      }
      hover.current = cellAt(p);
      redraw();
    };
    const up = (e: PointerEvent) => {
      const had = points.delete(e.pointerId);
      if (had && e.type === "pointerup" && moved < 8 && !points.size) {
        const cell = cellAt(at(e));
        if (cell) show(cell);
      }
    };
    const leave = () => { hover.current = null; redraw(); };
    const wheel = (e: WheelEvent) => {
      e.preventDefault();
      if (e.ctrlKey || e.metaKey) {
        const p = at(e);
        zoomAt(Math.exp(-Math.max(-60, Math.min(60, e.deltaY)) * 0.01), p.x, p.y);
      } else {
        const k = e.deltaMode === 1 ? 30 : 1;
        view.current.x += (e.shiftKey && !e.deltaX ? e.deltaY : e.deltaX) * k;
        view.current.y += (e.shiftKey && !e.deltaX ? 0 : e.deltaY) * k;
        clamp();
        redraw();
      }
    };
    const key = (e: KeyboardEvent) => {
      const s = 120, v = view.current;
      if (e.key === "ArrowLeft") v.x -= s;
      else if (e.key === "ArrowRight") v.x += s;
      else if (e.key === "ArrowUp") v.y -= s;
      else if (e.key === "ArrowDown") v.y += s;
      else if (e.key === "+" || e.key === "=") return zoomAt(1.4);
      else if (e.key === "-") return zoomAt(1 / 1.4);
      else return;
      e.preventDefault();
      clamp();
      redraw();
    };
    const size = new ResizeObserver(() => { clamp(); redraw(); });
    size.observe(el);
    el.addEventListener("pointerdown", down);
    el.addEventListener("pointermove", move);
    el.addEventListener("pointerup", up);
    el.addEventListener("pointercancel", up);
    el.addEventListener("pointerleave", leave);
    el.addEventListener("wheel", wheel, { passive: false });
    el.addEventListener("keydown", key);
    return () => {
      size.disconnect();
      el.removeEventListener("pointerdown", down);
      el.removeEventListener("pointermove", move);
      el.removeEventListener("pointerup", up);
      el.removeEventListener("pointercancel", up);
      el.removeEventListener("pointerleave", leave);
      el.removeEventListener("wheel", wheel);
      el.removeEventListener("keydown", key);
    };
  }, [N, clamp, redraw, show, zoomAt]);

  useEffect(() => {
    if (open && !dialog.current?.open) dialog.current?.showModal();
  }, [open]);

  const pick = (x: string, y: string) => {
    if (x !== "" && y !== "") show({ r: +x, c: +y }, true);
  };
  const surprise = () => {
    const m = mixes[Math.floor(Math.random() * mixes.length)];
    show({ r: m.a, c: m.b }, true);
  };

  const A = open && breeds[open.r], B = open && breeds[open.c];
  const pure = open && open.r === open.c;
  const mix = open && !pure ? mixes[byPair.get(open.r * N + open.c) ?? -1] : undefined;
  const options = breeds.map((b, i) => <option key={b.slug} value={i}>{b.name}</option>);

  return (
    <main>
      <header>
        <h1>Dog Mix Grid</h1>
        <div className="pick">
          <select aria-label="First breed" value={first} onChange={(e) => { setFirst(e.target.value); pick(e.target.value, second); }}>
            <option value="" disabled>Breed 1</option>
            {options}
          </select>
          <span aria-hidden>×</span>
          <select aria-label="Second breed" value={second} onChange={(e) => { setSecond(e.target.value); pick(first, e.target.value); }}>
            <option value="" disabled>Breed 2</option>
            {options}
          </select>
          <button onClick={surprise}>Surprise me</button>
        </div>
      </header>
      <div className="stage">
        <canvas ref={canvas} tabIndex={0} role="application" aria-label={`Grid of ${N} dog breeds crossed with each other. Drag or use arrow keys to move, plus and minus to zoom. Use the breed menus to open a specific mix.`} />
        {status !== "ready" && (
          <p className="status" role="status">{status === "loading" ? "Fetching the dogs…" : "The photos didn’t load. Refresh the page to try again."}</p>
        )}
        <div className="zoom">
          <button onClick={() => zoomAt(1.6)} aria-label="Zoom in">+</button>
          <button onClick={() => zoomAt(1 / 1.6)} aria-label="Zoom out">−</button>
          <button onClick={() => zoomAt(0.001)} className="all">See all</button>
        </div>
      </div>
      <dialog
        ref={dialog}
        aria-labelledby="mix-title"
        onClose={() => { setOpen(null); history.replaceState(null, "", location.pathname); }}
        onClick={(e) => { if (e.target === e.currentTarget) e.currentTarget.close(); }}
      >
        {A && B && (
          <article>
            {mix ? (
              <img className="photo" src={`/photos/${mix.img}.webp`} alt={`${A.name} and ${B.name} mix`} />
            ) : pure ? (
              <img className="photo" src={`/photos/${A.slug}.webp`} alt={A.name} />
            ) : (
              <div className="parents">
                <img src={`/photos/${A.slug}.webp`} alt={A.name} style={{ objectPosition: `${A.side} center` }} />
                <img src={`/photos/${B.slug}.webp`} alt={B.name} style={{ objectPosition: `${B.side} center` }} />
              </div>
            )}
            <div className="body">
              <h2 id="mix-title">{pure ? A.name : <>{A.name} <i>×</i> {B.name}</>}</h2>
              {!pure && !mix && <p>These are the two parent breeds. We haven’t found a photo of this mix yet.</p>}
              {mix && <p>Identified as this mix by the photo’s source.</p>}
              {pure && <p>{A.group} group</p>}
              {mix ? <CreditLine of={mix} /> : pure ? <CreditLine of={A} /> : (
                <><CreditLine of={A} label={A.name} /><CreditLine of={B} label={B.name} /></>
              )}
              <p className="credit">Photos are resized, cropped and sometimes flipped in the grid.</p>
            </div>
            <button className="close" onClick={() => dialog.current?.close()}>Close</button>
          </article>
        )}
      </dialog>
    </main>
  );
}
