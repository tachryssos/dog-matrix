"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { Credit, GridData } from "./types";

const T = 160; // atlas tile size
const COLS = 16; // atlas columns
const MAX = 220;

// Row or column -1 is the frozen breed header, like row 1 / column A in a spreadsheet.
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
  const { breeds, photos, cells } = data;
  const N = breeds.length;
  const byCell = useMemo(() => new Map(cells.map(([r, c, i]) => [r * N + c, i])), [cells, N]);

  const canvas = useRef<HTMLCanvasElement>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const view = useRef<View>({ x: 0, y: 0, z: 120 });
  const hover = useRef<Cell | null>(null);
  const art = useRef<{ breeds: HTMLImageElement; mixes: HTMLImageElement } | null>(null);
  const frame = useRef(0);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [open, setOpen] = useState<Cell | null>(null);

  // left/top: space for breed names; w/h: what's left for the matrix. All other coordinates are relative to the matrix area.
  const box = () => {
    const el = canvas.current!, small = el.clientWidth < 640;
    const left = small ? 92 : 206, top = small ? 92 : 150;
    return { left, top, small, w: el.clientWidth - left, h: el.clientHeight - top };
  };
  const minZoom = useCallback(() => {
    const b = box();
    return Math.max(2, Math.min(b.w, b.h) / (N + 1));
  }, [N]);
  const clamp = useCallback(() => {
    const v = view.current, b = box();
    v.z = Math.min(MAX, Math.max(minZoom(), v.z));
    // when the whole matrix fits, centre it; otherwise stop at its edges
    const hold = (at: number, room: number) => (room >= 0 ? -room / 2 : Math.max(0, Math.min(-room, at)));
    v.x = hold(v.x, b.w - (N + 1) * v.z);
    v.y = hold(v.y, b.h - (N + 1) * v.z);
  }, [N, minZoom]);

  const draw = useCallback(() => {
    const el = canvas.current, a = art.current;
    if (!el || !a) return;
    const { w, h, left, top, small } = box();
    const W = w + left, H = h + top;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (el.width !== Math.round(W * dpr) || el.height !== Math.round(H * dpr)) {
      el.width = Math.round(W * dpr);
      el.height = Math.round(H * dpr);
    }
    const g = el.getContext("2d")!;
    const { x, y, z } = view.current;
    // the header sits at the window edge once scrolled, or beside the matrix when it's centred
    const hx = Math.max(0, -x), hy = Math.max(0, -y);
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.imageSmoothingQuality = "high";
    g.fillStyle = "#0d0e10";
    g.fillRect(0, 0, W, H);
    g.save();
    g.translate(left, top);
    g.beginPath();
    g.rect(0, 0, w, h);
    g.clip();
    // snap edges to device pixels so neighbouring tiles never show seams
    const px = (n: number) => Math.round(n * dpr) / dpr;
    const put = (img: CanvasImageSource, i: number, X: number, Y: number) => {
      const l = px(X), t = px(Y);
      g.drawImage(img, (i % COLS) * T, Math.floor(i / COLS) * T, T, T, l, t, px(X + z) - l, px(Y + z) - t);
    };
    const c0 = Math.max(0, Math.floor(x / z)), c1 = Math.min(N, Math.ceil((x + w) / z));
    const r0 = Math.max(0, Math.floor(y / z)), r1 = Math.min(N, Math.ceil((y + h) / z));
    const gap = z >= 12 ? 1 : 0;
    g.fillStyle = "#17191c";
    if (!gap) g.fillRect(hx + z, hy + z, N * z, N * z);
    for (let r = r0; r < r1; r++)
      for (let c = c0; c < c1; c++) {
        const X = (c + 1) * z - x, Y = (r + 1) * z - y, m = byCell.get(r * N + c);
        if (r === c) put(a.breeds, r, X, Y); // a breed crossed with itself is just that breed
        else if (m !== undefined) put(a.mixes, m, X, Y);
        else if (gap) g.fillRect(px(X) + gap, px(Y) + gap, z - gap, z - gap);
      }
    const hv = hover.current;
    const ring = (X: number, Y: number) => {
      g.strokeStyle = "#fff";
      g.lineWidth = Math.min(3, z / 6);
      g.strokeRect(X + g.lineWidth / 2, Y + g.lineWidth / 2, z - g.lineWidth, z - g.lineWidth);
    };
    if (hv && hv.r >= 0 && hv.c >= 0) ring((hv.c + 1) * z - x, (hv.r + 1) * z - y);

    // frozen breed photos; the pair under the pointer is outlined so you can trace a mix to its parents
    const edge = z >= 12 ? 4 : 1;
    g.fillStyle = "#0d0e10";
    g.fillRect(0, hy, w, z + edge);
    g.fillRect(hx, 0, z + edge, h);
    for (let c = c0; c < c1; c++) put(a.breeds, c, (c + 1) * z - x, hy);
    if (hv && hv.c >= 0) ring((hv.c + 1) * z - x, hy);
    g.fillStyle = "#0d0e10";
    g.fillRect(hx, hy + z, z + edge, h);
    for (let r = r0; r < r1; r++) if ((r + 2) * z - y > hy + z) put(a.breeds, r, hx, (r + 1) * z - y);
    if (hv && hv.r >= 0) ring(hx, (hv.r + 1) * z - y);
    g.fillStyle = "#0d0e10";
    g.fillRect(hx, hy, z + edge, z + edge);
    g.restore();

    // breed names in their own space along both edges; when tiles are too small, only the ones pointed at
    const fs = small ? 11 : 13, family = getComputedStyle(el).fontFamily, every = z >= fs + 4;
    g.textBaseline = "middle";
    const name = (i: number, max: number, on: boolean) => {
      g.font = `${on ? 700 : 500} ${fs}px ${family}`;
      g.fillStyle = on ? "#fff" : "#d5d8dc";
      let s = breeds[i].name;
      if (g.measureText(s).width <= max) return s;
      while (s.length > 1 && g.measureText(s + "…").width > max) s = s.slice(0, -1);
      return s.trimEnd() + "…";
    };
    g.save();
    g.beginPath();
    g.rect(0, top + hy + z, left + hx, h);
    g.clip();
    g.textAlign = "right";
    for (let r = r0; r < r1; r++) {
      const on = hv?.r === r;
      if (every || on) g.fillText(name(r, left - 18, on), left + hx - 9, top + (r + 1.5) * z - y);
    }
    g.restore();
    g.save();
    g.beginPath();
    g.rect(left + hx + z, 0, w, top + hy);
    g.clip();
    g.textAlign = "left";
    for (let c = c0; c < c1; c++) {
      const on = hv?.c === c;
      if (!every && !on) continue;
      g.save();
      g.translate(left + (c + 1.5) * z - x, top + hy - 9);
      g.rotate(-Math.PI / 2);
      g.fillText(name(c, top - 18, on), 0, 0);
      g.restore();
    }
    g.restore();
  }, [N, breeds, byCell]);

  const redraw = useCallback(() => {
    cancelAnimationFrame(frame.current);
    frame.current = requestAnimationFrame(draw);
  }, [draw]);

  const zoomAt = useCallback((factor: number, px?: number, py?: number) => {
    const v = view.current, b = box();
    const ax = px ?? b.w / 2, ay = py ?? b.h / 2;
    const z = Math.min(MAX, Math.max(minZoom(), v.z * factor));
    v.x = ((v.x + ax) / v.z) * z - ax;
    v.y = ((v.y + ay) / v.z) * z - ay;
    v.z = z;
    clamp();
    redraw();
  }, [clamp, minZoom, redraw]);

  const show = useCallback((cell: Cell) => {
    setOpen(cell);
    const names = [cell.r, cell.c].filter((i) => i >= 0).map((i) => breeds[i].slug);
    history.replaceState(null, "", `#${names.join("+")}`);
  }, [breeds]);

  useEffect(() => {
    let live = true;
    Promise.all([load("/breeds.webp"), load("/mixes.webp"), document.fonts.ready])
      .then(([b, m]) => {
        if (!live) return;
        art.current = { breeds: b, mixes: m };
        setStatus("ready");
        if (box().small) view.current.z = 72;
        clamp();
        redraw();
        const at = decodeURIComponent(location.hash.slice(1)).split("+").map((s) => breeds.findIndex((x) => x.slug === s));
        if (at.every((i) => i >= 0)) {
          const [r, c = -1] = at, v = view.current;
          v.x = (c + 1.5) * v.z - box().w / 2;
          v.y = (r + 1.5) * v.z - box().h / 2;
          clamp();
          redraw();
          show({ r, c });
        }
      })
      .catch(() => live && setStatus("error"));
    return () => { live = false; };
  }, [breeds, clamp, redraw, show]);

  useEffect(() => {
    const el = canvas.current!;
    const points = new Map<number, { x: number; y: number }>();
    let moved = 0;
    const at = (e: MouseEvent) => {
      const b = el.getBoundingClientRect();
      const { left, top } = box();
      return { x: e.clientX - b.left - left, y: e.clientY - b.top - top };
    };
    const cellAt = (p: { x: number; y: number }): Cell | null => {
      const { x, y, z } = view.current;
      const hx = Math.max(0, -x), hy = Math.max(0, -y);
      const c = p.x < hx + z ? -1 : Math.floor((p.x + x) / z) - 1;
      const r = p.y < hy + z ? -1 : Math.floor((p.y + y) / z) - 1;
      if (p.x < hx || p.y < hy || r >= N || c >= N || (r < 0 && c < 0)) return null;
      return { r, c };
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
    const up = (e: PointerEvent) => { points.delete(e.pointerId); };
    // open on click, not pointerup: a tap's trailing click would land on the new dialog's backdrop and close it
    const click = (e: MouseEvent) => {
      const cell = moved < 8 && cellAt(at(e));
      if (cell) show(cell);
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
    el.addEventListener("click", click);
    el.addEventListener("pointerleave", leave);
    el.addEventListener("wheel", wheel, { passive: false });
    el.addEventListener("keydown", key);
    return () => {
      size.disconnect();
      el.removeEventListener("pointerdown", down);
      el.removeEventListener("pointermove", move);
      el.removeEventListener("pointerup", up);
      el.removeEventListener("pointercancel", up);
      el.removeEventListener("click", click);
      el.removeEventListener("pointerleave", leave);
      el.removeEventListener("wheel", wheel);
      el.removeEventListener("keydown", key);
    };
  }, [N, clamp, redraw, show, zoomAt]);

  useEffect(() => {
    if (open && !dialog.current?.open) dialog.current?.showModal();
  }, [open]);

  const A = open && breeds[open.r >= 0 ? open.r : open.c];
  const B = open && breeds[open.c >= 0 ? open.c : open.r];
  const pure = open && A === B;
  const mix = open && !pure ? photos[byCell.get(open.r * N + open.c) ?? -1] : undefined;

  return (
    <main>
      <canvas ref={canvas} tabIndex={0} role="application" aria-label={`Matrix of ${N} dog breeds. Breeds run along the top and left; each square inside is the mix of the two. Drag or use arrow keys to move, plus and minus to zoom.`} />
      {status !== "ready" && (
        <p className="status" role="status">{status === "loading" ? "Fetching the dogs…" : "The photos didn’t load. Refresh the page to try again."}</p>
      )}
      <div className="zoom">
        <button onClick={() => zoomAt(1 / 1.6)} aria-label="Zoom out">−</button>
        <button onClick={() => zoomAt(1.6)} aria-label="Zoom in">+</button>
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
              {mix && (
                <p>
                  {mix.note?.guess ? "Best guess by the photo’s source, not confirmed." : "Identified as this mix by the photo’s source."}
                  {!!mix.note?.also.length && ` Also part ${mix.note.also.join(" and ")}.`}
                </p>
              )}
              {mix ? <CreditLine of={mix} /> : pure ? <CreditLine of={A} /> : (
                <><CreditLine of={A} label={A.name} /><CreditLine of={B} label={B.name} /></>
              )}
              <p className="credit">Photos are resized and cropped in the matrix. Made using <a href="https://openverse.org" target="_blank" rel="noreferrer">Openverse</a>, which has not endorsed or certified this site.</p>
            </div>
            <button className="close" onClick={() => dialog.current?.close()}>Close</button>
          </article>
        )}
      </dialog>
    </main>
  );
}
